from django.db import models
from core.models.tenant import Tenant
from core.models.company import Company

class ConnectionAuthModel(models.Model):
    
    id = models.AutoField(primary_key=True)
    s_no = models.IntegerField()
    company = models.ForeignKey(Company,on_delete=models.PROTECT)
    name = models.CharField(max_length=100)        
    auth_type = models.CharField(max_length=100)     
    key = models.TextField(null=True, blank=True)     
    payload = models.TextField(null=True, blank=True)     
    value = models.TextField(null=True, blank=True)     
    add_to = models.CharField(max_length=100, null=True, blank=True)
    bearer_token = models.TextField(null=True, blank=True)
    add_to_jwt = models.CharField(max_length=100, null=True, blank=True)
    algorithm = models.CharField(max_length=500, null=True, blank=True)
    secret = models.CharField(max_length=100, null=True, blank=True)
    username = models.CharField(max_length=100, null=True, blank=True)
    password = models.CharField(max_length=100, null=True, blank=True)
    created_by = models.CharField(max_length=255, null=True, blank=True)
    updated_by = models.CharField(max_length=255, null=True, blank=True)
    is_active = models.BooleanField(default=False,null=True, blank=True)


    class Meta:
        db_table = "core_company_api_auth_dtl"
        ordering = ['s_no']

        constraints = [
        models.UniqueConstraint(
            fields=['company_id', 'name', 'auth_type'],
            name='unique_company_auth'
        )
    ]
        

class ApiConfigModel(models.Model):
    
    id = models.AutoField(primary_key=True)
    company = models.ForeignKey(Company,on_delete=models.PROTECT)
    connection = models.ForeignKey(ConnectionAuthModel,on_delete=models.PROTECT)
    base_url = models.CharField(max_length=100)        
    api_name = models.CharField(max_length=100)        
    endpoint = models.CharField(max_length=100)     
    http_method = models.CharField(max_length=100)     
    request_type = models.CharField(max_length=100)     
    description = models.CharField(max_length=100,blank=True)     
    status = models.BooleanField(default=True)    
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=255, blank=True)
    updated_by = models.CharField(max_length=255,blank=True)

    class Meta:
        db_table = "core_company_api_dtl"


class ApiParamConfigModel(models.Model):
    
    id = models.AutoField(primary_key=True)
    company = models.ForeignKey(Company,on_delete=models.PROTECT)
    connection = models.ForeignKey(ConnectionAuthModel,on_delete=models.PROTECT)
    api = models.ForeignKey(ApiConfigModel,on_delete=models.PROTECT)
    field_name = models.CharField(max_length=100)        
    location = models.CharField(max_length=100)        
    data_type = models.CharField(max_length=100)       
    required = models.BooleanField(default=True)   
    default_value = models.CharField(max_length=100)        
    status = models.BooleanField(default=True)    
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=255, blank=True)
    updated_by = models.CharField(max_length=255,blank=True)

    class Meta:
        db_table = "core_company_api_param_dtl"


class ApiJsonUserConfig(models.Model):
    
    id = models.AutoField(primary_key=True)
    company = models.CharField(max_length=100)        
    username = models.CharField(max_length=100)        
    email = models.CharField(max_length=100)        
    address = models.CharField(max_length=100)       
    zip = models.CharField(max_length=100)   
    state = models.CharField(max_length=100)        
    country = models.CharField(max_length=100)        
    phone = models.CharField(max_length=100) 
    photo = models.CharField(max_length=200) 
    created_time = models.DateTimeField(auto_now_add=True)
    updated_time = models.DateTimeField(auto_now=True)
    created_by = models.CharField(max_length=255, blank=True)
    updated_by = models.CharField(max_length=255,blank=True)

    class Meta:
        db_table = "coreapi_user_test"
    
    