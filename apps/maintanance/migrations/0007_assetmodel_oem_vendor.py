import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('maintanance', '0006_location_enhancements'),
    ]

    operations = [
        migrations.AddField(
            model_name='assetmodel',
            name='oem_vendor',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='maintanance.vendor'),
        ),
    ]
