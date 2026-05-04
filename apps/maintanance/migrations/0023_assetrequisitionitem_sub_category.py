from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('maintanance', '0022_inventory_workflow_models'),
    ]

    operations = [
        migrations.AddField(
            model_name='assetrequisitionitem',
            name='asset_sub_category',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='requisition_sub_items',
                to='maintanance.assetcategory',
            ),
        ),
        migrations.AlterField(
            model_name='assetrequisitionitem',
            name='asset_category',
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='requisition_items',
                to='maintanance.assetcategory',
            ),
        ),
    ]
