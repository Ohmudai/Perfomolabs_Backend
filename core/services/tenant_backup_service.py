import json
from django.apps import apps

class TenantBackupService:

    @staticmethod
    def get_tenant_models():
        tenant_models = []
        all_models = apps.get_models()

        for model in all_models:
            fields = [f.name for f in model._meta.fields]

            if 'tenant' in fields:
                tenant_models.append(model)
            

        return tenant_models

    @staticmethod
    def fetch_model_data(model, tenant_id):

        try:
            fields = [f.name for f in model._meta.fields]

            if 'tenant_id' in fields:
                return list(model.objects.filter(tenant_id=tenant_id).values())

            elif 'tenant' in fields:
                return list(model.objects.filter(tenant=tenant_id).values())

            return []

        except Exception:
            return []

    @staticmethod
    def format_value(value):
        if value is None:
            return "NULL"
        if isinstance(value, (int, float)):
            return str(value)
        if isinstance(value, bool):
            return "1" if value else "0"
        value = str(value).replace("'", "''")
        return f"'{value}'"

    @staticmethod
    def generate_backup(tenant_id):

        output = []

        models = TenantBackupService.get_tenant_models()
        print(f"Found {len(models)} tenant models")

        for model in models:

            print(f"Checking model: {model.__name__}")

            table = model._meta.db_table
            fields = [f.attname for f in model._meta.fields]

            try:
                queryset = TenantBackupService.fetch_model_data(model, tenant_id)

                print(f"{model.__name__}: {queryset.count()} records")

                for row in queryset.iterator():   # 🔥 IMPORTANT FIX

                    columns = ", ".join(f"`{f}`" for f in fields)

                    values = ", ".join(
                        TenantBackupService.format_value(getattr(row, f))
                        for f in fields
                    )

                    output.append(
                        f"INSERT INTO `{table}` ({columns}) VALUES ({values});"
                    )

            except Exception as e:
                print(f"Skipped {model.__name__}: {e}")

        print(f"Generated {len(output)} INSERT statements")

        return "\n".join(output)