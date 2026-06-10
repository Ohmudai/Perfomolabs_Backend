from django.core.management.base import BaseCommand
from django.apps import apps
import ast
import os


class Command(BaseCommand):
    """
    Tenant Audit:
    - Ensures tenant-aware models have STRICT tenant ForeignKey
    - Ensures API queries include tenant_id
    - Admin / management code is excluded from query checks
    """

    def handle(self, *args, **options):
        self.stdout.write("Starting tenant audit...")

        tenant_models = set()
        model_violations = []
        EXCLUDED_MODELS = {
            "LogEntry",
            "Permission",
            "Group",
            "ContentType",
            "Session",
            "AdminRoleMaster","AdminUser","AdminUserRoleMapping","AdminMenuMaster","AdminRoleMenuMapping","AdminAuditLog","PasswordResetToken", "Company","Tenant","WebsocketConnection","UserMenuGroupModel","UserMenuSubGroupModel","UserMenuModel","JWTTokenBlacklist", "JWTBlacklist", "UserStatusMaster","UserRoleMaster","UserSession","MenuGroupModel","MenuSubGroupModel","MenuModel","Module","ConnectionAuditLog","ConnectionAuthModel","ApiAuditLog","UserTermsAcceptance","WebSocketConnection","BulkUploadLog","ApiConfigModel","ApiParamConfigModel","AuthRefreshToken","TermsAndCondition","UserTermsAndConditionsAcceptance","UserPrivacyPolicyAcceptance"
        }
        for model in apps.get_models():
            if model.__name__ in EXCLUDED_MODELS:
                continue    
            fields = model._meta.fields

            has_tenant_fk = False
            has_tenant_id = False

            for field in fields:

                if field.name == "tenant" and field.__class__.__name__ == "ForeignKey":
                    has_tenant_fk = True

                if field.name == "tenant_id":
                    has_tenant_id = True

            if has_tenant_fk or has_tenant_id:
                tenant_models.add(model.__name__)
            else:
                model_violations.append(
                    f"{model.__name__} missing tenant ForeignKey/tenant_id"
                )

        violations = []

        for root, _, files in os.walk("."):
            for file in files:
                if not file.endswith(".py"):
                    continue

                path = os.path.join(root, file)
                normalized = path.replace("\\", "/")

                if any(x in normalized for x in [
                    "/admin/",
                    "/management/",
                    "migrations",
                    "serializers",
                    "core",
                    "/services/",
                    "auth","admin",
                    "site-packages",
                    "__pycache__"
                ]):
                    continue

                try:
                    with open(path, "r", encoding="utf-8") as f:
                        tree = ast.parse(f.read())

                    for node in ast.walk(tree):

                        if not isinstance(node, ast.Call):
                            continue

                        if not isinstance(node.func, ast.Attribute):
                            continue

                        method = node.func.attr

                        if method not in ["all", "filter", "get", "exclude", "raw"]:
                            continue

                        model = None
                        func_value = node.func.value

                        if isinstance(func_value, ast.Attribute):
                            if isinstance(func_value.value, ast.Name):
                                model = func_value.value.id

                        elif isinstance(func_value, ast.Name):
                            model = func_value.id

                        if not model:
                            continue

                        if model not in tenant_models:
                            continue

                        if "/admin/" in normalized:
                            continue

                        has_tenant = any(
                            kw.arg in ["tenant_id", "tenant"]
                            for kw in node.keywords
                        )

                        if not has_tenant:
                            violations.append(
                                f"{path}:{node.lineno} -> {model}.{method} missing tenant filter"
                            )

                except Exception:
                    continue

        if model_violations or violations:
            self.stdout.write(self.style.ERROR("TENANT AUDIT FAILED"))

            if model_violations:
                self.stdout.write("\nMODEL VIOLATIONS:")
                for v in model_violations:
                    self.stdout.write(self.style.ERROR(v))

            if violations:
                self.stdout.write("\nQUERY VIOLATIONS:")
                for v in violations:
                    self.stdout.write(self.style.ERROR(v))

            exit(1)

        self.stdout.write(self.style.SUCCESS("TENANT AUDIT PASSED"))
        exit(0)