from core.models.admin.admin_audit_log import AdminAuditLog


class AuditLogService:
    """
    Handles audit logging for authentication events.
    """

    @staticmethod
    def log_login_attempt(
        *,
        user_type,
        user_id,
        identifier,
        request,
        success,
        failure_reason=None
    ):
        try:
            AdminAuditLog.objects.create(
                admin_user_id=user_id or 0,
                entity_type=user_type,           
                entity_id=user_id,
                action="LOGIN_SUCCESS" if success else "LOGIN_FAILED",
                ip_address=AuditLogService.get_client_ip(request),
                user_agent=request.META.get("HTTP_USER_AGENT"),
                request_url=request.path,
                request_method=request.method,
                status_code=200 if success else 401,
                error_message=None if success else failure_reason,
                request_params={
                    "identifier": identifier
                }
            )
        except Exception:
            # Audit logging must NEVER break authentication
            pass

    @staticmethod
    def get_client_ip(request):
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            return x_forwarded_for.split(",")[0]
        return request.META.get("REMOTE_ADDR")
    
    @staticmethod
    def log_session_event(
        *,
        user_id,
        event_type,
        request=None,
        status="SUCCESS",
        remarks=None
    ):
        try:
            AdminAuditLog.objects.create(
                admin_user_id=user_id or 0,
                entity_type="SESSION",
                entity_id=user_id,
                action=event_type,
                ip_address=AuditLogService.get_client_ip(request) if request else None,
                user_agent=request.META.get("HTTP_USER_AGENT") if request else None,
                request_url=request.path if request else None,
                request_method=request.method if request else None,
                status_code=200 if status == "SUCCESS" else 400,
                error_message=remarks
            )
        except Exception:
            pass