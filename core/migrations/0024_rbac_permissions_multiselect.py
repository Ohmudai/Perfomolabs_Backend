import json
from django.db import migrations, models


def migrate_permission_to_json(apps, schema_editor):
    """
    Convert existing CharField maintenance_permission values to JSON lists.
      'Edit'  -> ['View', 'Create', 'Edit']
      'View'  -> ['View']
      None    -> ['View']
    """
    User = apps.get_model('core', 'User')
    db_alias = schema_editor.connection.alias

    for user in User.objects.using(db_alias).all():
        old_perm = user.maintenance_permission
        if old_perm == 'Edit':
            user.maintenance_permission_json = ['View', 'Create', 'Edit']
        else:
            user.maintenance_permission_json = ['View']
        user.save(update_fields=['maintenance_permission_json'])


def reverse_migrate_permission(apps, schema_editor):
    """Reverse: collapse JSON list back to a single CharField value."""
    User = apps.get_model('core', 'User')
    db_alias = schema_editor.connection.alias

    for user in User.objects.using(db_alias).all():
        perms = user.maintenance_permission_json or []
        if 'Edit' in perms:
            user.maintenance_permission = 'Edit'
        else:
            user.maintenance_permission = 'View'
        user.save(update_fields=['maintenance_permission'])


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0023_add_staff_user_role_choice'),
    ]

    operations = [
        # 1. Add 'New User' choice and change default for maintenance_role
        migrations.AlterField(
            model_name='user',
            name='maintenance_role',
            field=models.CharField(
                blank=True,
                choices=[
                    ('Admin', 'Admin'),
                    ('GM', 'GM'),
                    ('Maintenance Manager', 'Maintenance Manager'),
                    ('Staff User', 'Staff User'),
                    ('New User', 'New User'),
                ],
                default='New User',
                max_length=30,
                null=True,
            ),
        ),

        # 2. Add the new JSONField under a temporary name
        migrations.AddField(
            model_name='user',
            name='maintenance_permission_json',
            field=models.JSONField(
                blank=True,
                default=list,
                null=True,
                help_text='List of granted permissions: View, Create, Edit',
            ),
        ),

        # 3. Migrate data from old CharField into the new JSONField
        migrations.RunPython(migrate_permission_to_json, reverse_migrate_permission),

        # 4. Drop the old CharField
        migrations.RemoveField(
            model_name='user',
            name='maintenance_permission',
        ),

        # 5. Rename the new JSONField to the original column name
        migrations.RenameField(
            model_name='user',
            old_name='maintenance_permission_json',
            new_name='maintenance_permission',
        ),
    ]
