from django.db import models

class MesStyleMasModel(models.Model):

    id = models.AutoField(primary_key=True)
    cmp_id = models.IntegerField()
    style_no = models.CharField(max_length=190)
    status = models.BooleanField(default=False)
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=190)
    updated_by = models.CharField(max_length=190)
    tenant = models.ForeignKey('core.Tenant', on_delete=models.CASCADE, null=True, blank=True)
    
    class Meta:
        db_table = 'mes_style_mas'
              
        def __str__(self):
            return f"Style {self.id}"

        