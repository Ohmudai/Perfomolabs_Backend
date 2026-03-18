from __future__ import annotations

from dataclasses import dataclass, field
import logging
import re
from typing import Any

import bcrypt
from django.db import connections, transaction
from django.utils import timezone

from apps.voice_assistant.intent_mapper import get_intent_spec, is_mutating_intent
from apps.voice_assistant.validator import VoiceCommandValidator
from core.models.admin.admin_audit_log import AdminAuditLog
from core.models.user.users import User


logger = logging.getLogger("request_logger")
_IDENTIFIER_RE = re.compile(r"^[A-Za-z0-9_]+$")


@dataclass
class ExecutionResult:
    status: str
    intent: str
    message: str
    data: dict[str, Any] = field(default_factory=dict)
    errors: list[dict[str, str]] = field(default_factory=list)


class VoiceTransactionService:
    def __init__(self, validator: VoiceCommandValidator | None = None, alias: str = "default") -> None:
        self.validator = validator or VoiceCommandValidator(alias=alias)
        self.alias = alias

    def execute(
        self,
        *,
        intent: str,
        entities: dict[str, Any],
        attributes: dict[str, Any] | None = None,
        confirm: bool,
        idempotent: bool,
        request: Any | None = None,
    ) -> ExecutionResult:
        spec = get_intent_spec(intent)
        if not spec:
            result = ExecutionResult(
                status="error",
                intent=intent,
                message=f"Unsupported intent: {intent}",
                errors=[{"field": "intent", "code": "unsupported_intent", "message": f"Intent '{intent}' is not supported."}],
            )
            self._audit(request=request, action="voice_rejected", payload={"intent": intent, "entities": entities}, status_code=400, error=result.message)
            return result

        validation = self.validator.validate(intent=intent, entities=entities)
        if not validation.is_valid:
            message = validation.errors[0]["message"] if validation.errors else "Validation failed."
            result = ExecutionResult(
                status="error",
                intent=intent,
                message=f"Validation failed: {message}",
                errors=validation.errors,
            )
            self._audit(
                request=request,
                action="voice_validation_failed",
                payload={"intent": intent, "entities": entities, "attributes": attributes or {}},
                status_code=422,
                error=result.message,
            )
            return result

        if is_mutating_intent(intent) and not confirm:
            result = ExecutionResult(
                status="needs_confirmation",
                intent=intent,
                message="Validation passed. Set 'confirm=true' to execute this transaction.",
                data={"validated_entities": validation.context},
            )
            self._audit(
                request=request,
                action="voice_confirmation_pending",
                payload={"intent": intent, "entities": entities},
                status_code=200,
                result=result.data,
            )
            return result

        try:
            with transaction.atomic(using=self.alias):
                if intent == "create_user":
                    data = self._execute_create_user(validation.context, idempotent=idempotent)
                elif intent == "update_inventory":
                    data = self._execute_update_inventory(validation.context)
                elif intent == "putaway":
                    data = self._execute_putaway(validation.context, idempotent=idempotent)
                else:
                    raise ValueError(f"No handler registered for intent '{intent}'.")
        except Exception as exc:
            result = ExecutionResult(
                status="error",
                intent=intent,
                message=f"Execution failed: {exc}",
                errors=[{"field": "transaction", "code": "execution_failed", "message": str(exc)}],
            )
            self._audit(
                request=request,
                action="voice_execution_failed",
                payload={"intent": intent, "entities": entities},
                status_code=500,
                error=result.message,
            )
            return result

        result = ExecutionResult(
            status="success",
            intent=intent,
            message=f"Transaction executed successfully for intent '{intent}'.",
            data=data,
        )
        self._audit(
            request=request,
            action="voice_execution_success",
            payload={"intent": intent, "entities": entities},
            status_code=200,
            result=data,
        )
        return result

    def _execute_create_user(self, context: dict[str, Any], *, idempotent: bool) -> dict[str, Any]:
        email = context["email"]
        username = context["username"]
        full_name = context["user_name"]
        password = context["password"]
        role_id = context["role_id"]
        status_id = context["status_id"]

        existing = User.objects.filter(email__iexact=email).first()
        if existing:
            if idempotent:
                return {
                    "operation": "no_op",
                    "reason": "user_already_exists",
                    "user_id": existing.user_id,
                    "username": existing.username,
                    "email": existing.email,
                }
            raise ValueError(f"User with email '{email}' already exists.")

        password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        user = User.objects.create(
            username=username,
            email=email,
            password_hash=password_hash,
            full_name=full_name,
            role_id=role_id,
            status_id=status_id,
            is_active=True,
            failed_login_attempts=0,
            locked_until=None,
            created_at=timezone.now(),
        )

        return {
            "operation": "create_user",
            "user_id": user.user_id,
            "username": user.username,
            "email": user.email,
            "role_id": user.role_id,
            "status_id": user.status_id,
        }

    def _execute_update_inventory(self, context: dict[str, Any]) -> dict[str, Any]:
        table = context["inventory_table"]
        item_column = context["item_column"]
        quantity_column = context["quantity_column"]
        item_code = context["item_code"]
        quantity = context["quantity"]

        self._assert_identifier(table)
        self._assert_identifier(item_column)
        self._assert_identifier(quantity_column)

        query = (
            f"UPDATE `{table}` "
            f"SET `{quantity_column}` = %s "
            f"WHERE `{item_column}` = %s"
        )
        with connections[self.alias].cursor() as cursor:
            cursor.execute(query, [quantity, item_code])
            affected = cursor.rowcount

        if affected == 0:
            raise ValueError(f"No inventory record updated for item '{item_code}'.")

        return {
            "operation": "update_inventory",
            "table": table,
            "item_code": item_code,
            "quantity": quantity,
            "rows_affected": affected,
        }

    def _execute_putaway(self, context: dict[str, Any], *, idempotent: bool) -> dict[str, Any]:
        table = context["putaway_table"]
        tx_gr_column = context["putaway_gr_column"]
        tx_bin_column = context["putaway_bin_column"]
        gr_number = context["gr_number"]
        bin_code = context["bin"]
        table_columns = set(context.get("putaway_columns", []))

        self._assert_identifier(table)
        self._assert_identifier(tx_gr_column)
        self._assert_identifier(tx_bin_column)

        with connections[self.alias].cursor() as cursor:
            if idempotent:
                exists_query = (
                    f"SELECT 1 FROM `{table}` "
                    f"WHERE `{tx_gr_column}` = %s AND `{tx_bin_column}` = %s LIMIT 1"
                )
                cursor.execute(exists_query, [gr_number, bin_code])
                if cursor.fetchone():
                    return {
                        "operation": "no_op",
                        "reason": "putaway_already_recorded",
                        "gr_number": gr_number,
                        "bin": bin_code,
                    }

            fields = [tx_gr_column, tx_bin_column]
            values: list[Any] = [gr_number, bin_code]
            if "transaction_status" in table_columns:
                fields.append("transaction_status")
                values.append("COMPLETED")
            elif "status" in table_columns:
                fields.append("status")
                values.append("COMPLETED")
            if "source" in table_columns:
                fields.append("source")
                values.append("voice_assistant")

            fields_sql = ", ".join(f"`{f}`" for f in fields)
            placeholders = ", ".join(["%s"] * len(fields))
            insert_query = f"INSERT INTO `{table}` ({fields_sql}) VALUES ({placeholders})"
            cursor.execute(insert_query, values)
            row_id = cursor.lastrowid

        return {
            "operation": "putaway",
            "table": table,
            "row_id": row_id,
            "gr_number": gr_number,
            "bin": bin_code,
        }

    def _audit(
        self,
        *,
        request: Any | None,
        action: str,
        payload: dict[str, Any],
        status_code: int,
        result: dict[str, Any] | None = None,
        error: str | None = None,
    ) -> None:
        logger.info(
            "voice_audit action=%s status_code=%s payload=%s error=%s",
            action,
            status_code,
            self._sanitize(payload),
            error,
        )
        try:
            ip_address = None
            user_agent = None
            request_url = None
            request_method = None
            admin_user_id = 0
            if request is not None:
                ip_address = request.META.get("HTTP_X_FORWARDED_FOR", "").split(",")[0].strip() or request.META.get("REMOTE_ADDR")
                user_agent = request.META.get("HTTP_USER_AGENT")
                request_url = getattr(request, "path", None)
                request_method = getattr(request, "method", None)
                user_obj = getattr(request, "user", None)
                if getattr(user_obj, "is_authenticated", False):
                    admin_user_id = int(getattr(user_obj, "user_id", 0) or 0)

            AdminAuditLog.objects.create(
                admin_user_id=admin_user_id,
                entity_type="voice_assistant",
                action=action[:50],
                ip_address=ip_address,
                user_agent=user_agent,
                request_url=request_url,
                request_method=request_method,
                request_params=self._sanitize(payload),
                status_code=status_code,
                error_message=error,
                new_values=self._sanitize(result) if result else None,
            )
        except Exception as exc:
            logger.warning("voice_audit_db_write_failed error=%s", exc)

    @staticmethod
    def _assert_identifier(identifier: str) -> None:
        if not _IDENTIFIER_RE.fullmatch(identifier or ""):
            raise ValueError(f"Unsafe SQL identifier: {identifier}")

    @classmethod
    def _sanitize(cls, value: Any) -> Any:
        sensitive_keys = {"password", "password_hash", "token", "refresh_token", "audio_base64"}
        if isinstance(value, dict):
            clean: dict[str, Any] = {}
            for k, v in value.items():
                if str(k).lower() in sensitive_keys:
                    clean[k] = "***REDACTED***"
                else:
                    clean[k] = cls._sanitize(v)
            return clean
        if isinstance(value, list):
            return [cls._sanitize(v) for v in value]
        return value
