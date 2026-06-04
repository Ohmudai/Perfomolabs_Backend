import logging
from django.apps import apps
from django.db.models import ForeignKey

logger = logging.getLogger(__name__)

class TenantBackupService:

    @staticmethod
    def get_tenant_models():
        tenant_models = []
        all_models = apps.get_models()

        for model in all_models:
            if model._meta.app_label in ['admin', 'auth', 'contenttypes', 'sessions']:
                continue

            for field in model._meta.fields:
                if isinstance(field, ForeignKey):
                    if field.remote_field.model.__name__ == 'Tenant':
                        tenant_models.append((model, field.name))
                        break

        return tenant_models

    @staticmethod
    def format_value(value):
        if value is None:
            return "NULL"
        if isinstance(value, (int, float)):
            return str(value)
        if isinstance(value, bool):
            return "1" if value else "0"
        
        escaped = str(value).replace("'", "''")
        return f"'{escaped}'"

    @staticmethod
    def generate_backup(tenant_id):
        output = []
        models_with_tenant = TenantBackupService.get_tenant_models()
        
        logger.info(f"STARTING DYNAMIC BACKUP FOR TENANT ID: {tenant_id}")
        logger.info(f"Found {len(models_with_tenant)} models linked to a Tenant relationship.")

        for model, tenant_field_name in models_with_tenant:
            table = model._meta.db_table
            fields = [f.attname for f in model._meta.fields]

            try:
                lookup = {tenant_field_name: tenant_id}
                queryset = model.objects.filter(**lookup)
                record_count = queryset.count()
                
                logger.info(f"Model: {model.__name__} (Table: {table}) -> Found {record_count} rows.")

                if record_count == 0:
                    continue

                for row in queryset.iterator():    
                    columns = ", ".join(f"`{f}`" for f in fields)

                    values_list = []
                    for f in fields:
                        raw_val = getattr(row, f)
                        
                        if hasattr(raw_val, 'pk'):
                            raw_val = raw_val.pk
                            
                        values_list.append(TenantBackupService.format_value(raw_val))

                    values = ", ".join(values_list)
                    output.append(f"INSERT INTO `{table}` ({columns}) VALUES ({values});")

            except Exception as e:
                logger.error(f"Error extracting data from model {model.__name__}: {str(e)}")

        final_sql = "\n".join(output)
        logger.info(f"BACKUP COMPLETE: Generated {len(output)} SQL rows")
        return final_sql
