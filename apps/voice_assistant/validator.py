from __future__ import annotations

from dataclasses import dataclass, field
import re
from typing import Any

from django.core.validators import validate_email
from django.db import connections
from django.db.models import Q
from django.core.exceptions import ValidationError as DjangoValidationError

from core.models.user.user_role_master import UserRoleMaster
from core.models.user.user_status_master import UserStatusMaster
from core.models.user.users import User


_IDENTIFIER_RE = re.compile(r"^[A-Za-z0-9_]+$")


@dataclass
class ValidationResult:
    is_valid: bool
    errors: list[dict[str, str]] = field(default_factory=list)
    context: dict[str, Any] = field(default_factory=dict)


class _SchemaInspector:
    def __init__(self, alias: str = "default") -> None:
        self.alias = alias

    def table_exists(self, table_name: str) -> bool:
        self._assert_identifier(table_name)
        with connections[self.alias].cursor() as cursor:
            cursor.execute(
                """
                SELECT 1
                FROM information_schema.tables
                WHERE table_schema = DATABASE()
                  AND table_name = %s
                LIMIT 1
                """,
                [table_name],
            )
            return cursor.fetchone() is not None

    def get_columns(self, table_name: str) -> set[str]:
        self._assert_identifier(table_name)
        with connections[self.alias].cursor() as cursor:
            cursor.execute(
                """
                SELECT column_name
                FROM information_schema.columns
                WHERE table_schema = DATABASE()
                  AND table_name = %s
                """,
                [table_name],
            )
            return {row[0] for row in cursor.fetchall()}

    def find_table(self, candidates: tuple[str, ...]) -> str | None:
        for table in candidates:
            if self.table_exists(table):
                return table
        return None

    def find_column(self, table_name: str, candidates: tuple[str, ...]) -> str | None:
        columns = self.get_columns(table_name)
        for column in candidates:
            if column in columns:
                return column
        return None

    def value_exists(self, table_name: str, column_name: str, value: Any) -> bool:
        self._assert_identifier(table_name)
        self._assert_identifier(column_name)
        query = f"SELECT 1 FROM `{table_name}` WHERE `{column_name}` = %s LIMIT 1"
        with connections[self.alias].cursor() as cursor:
            cursor.execute(query, [value])
            return cursor.fetchone() is not None

    def fetch_columns_by_value(
        self,
        table_name: str,
        lookup_column: str,
        lookup_value: Any,
        select_columns: tuple[str, ...],
    ) -> dict[str, Any]:
        self._assert_identifier(table_name)
        self._assert_identifier(lookup_column)
        for col in select_columns:
            self._assert_identifier(col)
        cols_sql = ", ".join(f"`{col}`" for col in select_columns)
        query = f"SELECT {cols_sql} FROM `{table_name}` WHERE `{lookup_column}` = %s LIMIT 1"
        with connections[self.alias].cursor() as cursor:
            cursor.execute(query, [lookup_value])
            row = cursor.fetchone()
            if not row:
                return {}
            return dict(zip(select_columns, row))

    @staticmethod
    def _assert_identifier(name: str) -> None:
        if not _IDENTIFIER_RE.fullmatch(name or ""):
            raise ValueError(f"Unsafe SQL identifier: {name}")


class VoiceCommandValidator:
    _gr_tables = ("goods_receipt", "goods_receipts", "gr_entries", "gr_master", "grn_entries", "grn_master")
    _gr_columns = ("gr_number", "gr_no", "grn_no", "receipt_no", "doc_no", "number")

    _bin_tables = ("bin_master", "warehouse_bin", "warehouse_bins", "storage_bin", "storage_bins")
    _bin_columns = ("bin_code", "bin_no", "bin_name", "bin", "location_bin")

    _putaway_tables = ("putaway_transactions", "inventory_putaway", "warehouse_putaway")
    _putaway_gr_columns = ("gr_number", "gr_no", "grn_no", "receipt_no")
    _putaway_bin_columns = ("bin_code", "bin_no", "bin_name", "bin")

    _inventory_tables = ("inventory_items", "inventory_item", "item_inventory", "stock_items", "item_master")
    _inventory_item_columns = ("item_code", "item_no", "material_code", "sku", "code", "item_id")
    _inventory_qty_columns = ("quantity", "qty", "stock_qty", "on_hand_qty", "available_qty")

    _shared_relation_columns = ("warehouse_id", "location_id", "plant_id", "factory_id")

    def __init__(self, alias: str = "default") -> None:
        self.inspector = _SchemaInspector(alias=alias)

    def validate(self, intent: str, entities: dict[str, Any]) -> ValidationResult:
        if intent == "putaway":
            return self._validate_putaway(entities)
        if intent == "create_user":
            return self._validate_create_user(entities)
        if intent == "update_inventory":
            return self._validate_update_inventory(entities)
        return ValidationResult(
            is_valid=False,
            errors=[self._error("intent", "unsupported_intent", f"Intent '{intent}' is not supported.")],
        )

    def _validate_putaway(self, entities: dict[str, Any]) -> ValidationResult:
        errors: list[dict[str, str]] = []
        context: dict[str, Any] = {}

        gr_number = str(entities.get("gr_number") or "").strip()
        bin_code = str(entities.get("bin") or "").strip().upper()
        if not gr_number:
            errors.append(self._error("gr_number", "missing_field", "GR number is required."))
        if not bin_code:
            errors.append(self._error("bin", "missing_field", "Bin is required."))
        if errors:
            return ValidationResult(is_valid=False, errors=errors, context=context)

        gr_table = self.inspector.find_table(self._gr_tables)
        bin_table = self.inspector.find_table(self._bin_tables)
        putaway_table = self.inspector.find_table(self._putaway_tables)

        if not gr_table:
            errors.append(self._error("gr_table", "workflow_unavailable", "GR table not found in database."))
        if not bin_table:
            errors.append(self._error("bin_table", "workflow_unavailable", "Bin table not found in database."))
        if not putaway_table:
            errors.append(self._error("putaway_table", "workflow_unavailable", "Putaway transaction table not found in database."))
        if errors:
            return ValidationResult(is_valid=False, errors=errors, context=context)

        gr_column = self.inspector.find_column(gr_table, self._gr_columns)
        bin_column = self.inspector.find_column(bin_table, self._bin_columns)
        tx_gr_column = self.inspector.find_column(putaway_table, self._putaway_gr_columns)
        tx_bin_column = self.inspector.find_column(putaway_table, self._putaway_bin_columns)

        if not gr_column:
            errors.append(self._error("gr_column", "schema_error", f"No GR identifier column found in table '{gr_table}'."))
        if not bin_column:
            errors.append(self._error("bin_column", "schema_error", f"No bin identifier column found in table '{bin_table}'."))
        if not tx_gr_column:
            errors.append(self._error("putaway_gr_column", "schema_error", f"No GR column found in putaway table '{putaway_table}'."))
        if not tx_bin_column:
            errors.append(self._error("putaway_bin_column", "schema_error", f"No bin column found in putaway table '{putaway_table}'."))
        if errors:
            return ValidationResult(is_valid=False, errors=errors, context=context)

        if not self.inspector.value_exists(gr_table, gr_column, gr_number):
            errors.append(self._error("gr_number", "not_found", f"GR '{gr_number}' does not exist."))
        if not self.inspector.value_exists(bin_table, bin_column, bin_code):
            errors.append(self._error("bin", "not_found", f"Bin '{bin_code}' does not exist."))

        gr_cols = self.inspector.get_columns(gr_table)
        bin_cols = self.inspector.get_columns(bin_table)
        common_scope_columns = tuple(col for col in self._shared_relation_columns if col in gr_cols and col in bin_cols)
        if common_scope_columns:
            gr_scope = self.inspector.fetch_columns_by_value(gr_table, gr_column, gr_number, common_scope_columns)
            bin_scope = self.inspector.fetch_columns_by_value(bin_table, bin_column, bin_code, common_scope_columns)
            for col in common_scope_columns:
                if gr_scope.get(col) is not None and bin_scope.get(col) is not None and gr_scope[col] != bin_scope[col]:
                    errors.append(
                        self._error(
                            "relation",
                            "relation_mismatch",
                            f"GR '{gr_number}' and bin '{bin_code}' do not belong to the same {col}.",
                        )
                    )

        context.update(
            {
                "gr_number": gr_number,
                "bin": bin_code,
                "gr_table": gr_table,
                "gr_column": gr_column,
                "bin_table": bin_table,
                "bin_column": bin_column,
                "putaway_table": putaway_table,
                "putaway_gr_column": tx_gr_column,
                "putaway_bin_column": tx_bin_column,
                "putaway_columns": list(self.inspector.get_columns(putaway_table)),
            }
        )
        return ValidationResult(is_valid=not errors, errors=errors, context=context)

    def _validate_create_user(self, entities: dict[str, Any]) -> ValidationResult:
        errors: list[dict[str, str]] = []
        context: dict[str, Any] = {}

        user_name = str(entities.get("user_name") or "").strip()
        role = str(entities.get("role") or "").strip()
        email = str(entities.get("email") or "").strip().lower()
        password = str(entities.get("password") or "")

        if not user_name:
            errors.append(self._error("user_name", "missing_field", "User name is required."))
        if not role:
            errors.append(self._error("role", "missing_field", "Role is required."))
        if not email:
            errors.append(self._error("email", "missing_field", "Email is required."))
        if not password:
            errors.append(self._error("password", "missing_field", "Password is required."))
        if errors:
            return ValidationResult(is_valid=False, errors=errors, context=context)

        try:
            validate_email(email)
        except DjangoValidationError:
            errors.append(self._error("email", "invalid_format", f"Email '{email}' is invalid."))

        if len(password) < 8:
            errors.append(self._error("password", "weak_password", "Password must be at least 8 characters."))

        role_obj = UserRoleMaster.objects.filter(Q(role_code__iexact=role) | Q(role_name__iexact=role)).first()
        if not role_obj:
            errors.append(self._error("role", "not_found", f"Role '{role}' does not exist."))

        active_status = UserStatusMaster.objects.filter(status_code__iexact="ACTIVE").first()
        if not active_status:
            errors.append(self._error("status", "not_found", "ACTIVE status is not configured."))

        normalized_username = self._normalize_username(user_name)
        if User.objects.filter(username__iexact=normalized_username).exists():
            errors.append(self._error("username", "duplicate", f"Username '{normalized_username}' already exists."))
        if User.objects.filter(email__iexact=email).exists():
            errors.append(self._error("email", "duplicate", f"Email '{email}' already exists."))

        context.update(
            {
                "user_name": user_name,
                "username": normalized_username,
                "email": email,
                "password": password,
                "role_id": role_obj.role_id if role_obj else None,
                "status_id": active_status.status_id if active_status else None,
            }
        )
        return ValidationResult(is_valid=not errors, errors=errors, context=context)

    def _validate_update_inventory(self, entities: dict[str, Any]) -> ValidationResult:
        errors: list[dict[str, str]] = []
        context: dict[str, Any] = {}

        item_code = str(entities.get("item_code") or "").strip().upper()
        quantity = entities.get("quantity")

        if not item_code:
            errors.append(self._error("item_code", "missing_field", "Item code is required."))
        if quantity is None:
            errors.append(self._error("quantity", "missing_field", "Quantity is required."))
        if errors:
            return ValidationResult(is_valid=False, errors=errors, context=context)

        try:
            quantity_value = float(quantity)
            if quantity_value < 0:
                errors.append(self._error("quantity", "invalid_value", "Quantity must be >= 0."))
        except (TypeError, ValueError):
            errors.append(self._error("quantity", "invalid_value", "Quantity must be numeric."))
            quantity_value = 0.0

        inventory_table = self.inspector.find_table(self._inventory_tables)
        if not inventory_table:
            errors.append(self._error("inventory_table", "workflow_unavailable", "Inventory table not found in database."))
            return ValidationResult(is_valid=False, errors=errors, context=context)

        item_column = self.inspector.find_column(inventory_table, self._inventory_item_columns)
        qty_column = self.inspector.find_column(inventory_table, self._inventory_qty_columns)
        if not item_column:
            errors.append(self._error("item_column", "schema_error", f"No item identifier column in '{inventory_table}'."))
        if not qty_column:
            errors.append(self._error("quantity_column", "schema_error", f"No quantity column in '{inventory_table}'."))
        if errors:
            return ValidationResult(is_valid=False, errors=errors, context=context)

        if not self.inspector.value_exists(inventory_table, item_column, item_code):
            errors.append(self._error("item_code", "not_found", f"Item '{item_code}' does not exist."))

        context.update(
            {
                "inventory_table": inventory_table,
                "item_column": item_column,
                "quantity_column": qty_column,
                "item_code": item_code,
                "quantity": quantity_value,
            }
        )
        return ValidationResult(is_valid=not errors, errors=errors, context=context)

    @staticmethod
    def _error(field: str, code: str, message: str) -> dict[str, str]:
        return {"field": field, "code": code, "message": message}

    @staticmethod
    def _normalize_username(name: str) -> str:
        return re.sub(r"[^a-z0-9_]", "", re.sub(r"\s+", "_", name.strip().lower()))
