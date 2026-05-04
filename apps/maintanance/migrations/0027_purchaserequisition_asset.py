# Generated manually for PurchaseRequisition (Asset) model

import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('maintanance', '0026_alter_purchaserequisition_options_and_more'),
    ]

    operations = [
        migrations.CreateModel(
            name='PurchaseRequisition',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('pr_number', models.CharField(max_length=50, unique=True)),
                # 1. Requestor Information
                ('requestor_name', models.CharField(max_length=191)),
                ('contact_details', models.CharField(blank=True, max_length=191, null=True)),
                ('date_of_request', models.DateField(blank=True, null=True)),
                # 2. Asset Details
                ('asset_name', models.CharField(
                    help_text='Asset name / description, e.g. Laptop \u2013 Dell Latitude 7440',
                    max_length=255
                )),
                ('quantity_required', models.PositiveIntegerField(default=1)),
                ('specifications', models.TextField(
                    blank=True, null=True,
                    help_text='Specifications or model number'
                )),
                ('serial_number_of_replaced', models.CharField(
                    blank=True, max_length=191, null=True,
                    help_text='Serial number of asset being replaced (if applicable)'
                )),
                # 3. Purpose / Justification
                ('reason_for_purchase', models.TextField(
                    help_text='Reason for purchase, e.g. Replacement of old printer'
                )),
                ('expected_usage', models.TextField(
                    blank=True, null=True,
                    help_text='Expected usage or department allocation'
                )),
                # 4. Financial Details
                ('estimated_cost_per_unit', models.DecimalField(decimal_places=2, default=0, max_digits=15)),
                ('total_estimated_cost', models.DecimalField(
                    decimal_places=2, default=0, max_digits=15,
                    help_text='Auto-calculated: quantity \u00d7 estimated cost per unit'
                )),
                ('budget_code', models.CharField(
                    blank=True, max_length=100, null=True,
                    help_text='Budget code / cost center'
                )),
                ('preferred_vendor_name', models.CharField(
                    blank=True, max_length=255, null=True,
                    help_text='Free-text vendor name if not in master'
                )),
                # 5. Delivery & Location
                ('delivery_address', models.TextField(
                    blank=True, null=True,
                    help_text='Delivery address (office or department)'
                )),
                ('responsible_person', models.CharField(
                    blank=True, max_length=191, null=True,
                    help_text='Person responsible for receiving the asset'
                )),
                # Status
                ('status', models.CharField(
                    choices=[
                        ('Draft', 'Draft'),
                        ('Pending', 'Pending'),
                        ('Approved', 'Approved'),
                        ('Rejected', 'Rejected'),
                        ('PO_Created', 'PO Created'),
                        ('Cancelled', 'Cancelled'),
                    ],
                    default='Draft', max_length=20
                )),
                ('priority', models.CharField(
                    choices=[
                        ('Low', 'Low'),
                        ('Medium', 'Medium'),
                        ('High', 'High'),
                        ('Urgent', 'Urgent'),
                    ],
                    default='Medium', max_length=20
                )),
                ('notes', models.TextField(blank=True, null=True)),
                # Timestamps
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('deleted_at', models.DateTimeField(blank=True, null=True)),
                # FKs
                ('tenant', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    to='core.tenant'
                )),
                ('department', models.ForeignKey(
                    blank=True, null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='purchase_requisitions',
                    to='core.department'
                )),
                ('asset', models.ForeignKey(
                    blank=True, null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='purchase_requisitions',
                    to='maintanance.asset',
                    help_text='Link to an existing Asset record (e.g. the asset being replaced)'
                )),
                ('asset_type', models.ForeignKey(
                    blank=True, null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='purchase_requisitions',
                    to='maintanance.assetcategory',
                    help_text='Asset type / category'
                )),
                ('preferred_vendor', models.ForeignKey(
                    blank=True, null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='preferred_in_requisitions',
                    to='maintanance.vendor',
                    help_text='Preferred vendor or supplier (optional)'
                )),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),
        migrations.AddIndex(
            model_name='purchaserequisition',
            index=models.Index(fields=['pr_number'], name='idx_pr_number'),
        ),
        migrations.AddIndex(
            model_name='purchaserequisition',
            index=models.Index(fields=['status'], name='idx_pr_status'),
        ),
    ]
