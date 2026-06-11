from rest_framework import serializers

from django.db import models

from core.models import ConnectionAuthModel
from core.models.api_management import ApiConfigModel, ApiParamConfigModel,ApiJsonUserConfig

class ConnectionAuthSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConnectionAuthModel
        fields = "__all__"


class ApiSerializer(serializers.ModelSerializer): 

    description = serializers.CharField(required=False, allow_blank=True)
    created_by = serializers.CharField(required=False, allow_blank=True)
    updated_by = serializers.CharField(required=False, allow_blank=True)
    
    status = serializers.SerializerMethodField(read_only=True)
    
    auth_type = serializers.CharField(source='connection.auth_type', read_only=True)
    conn_name = serializers.CharField(source='connection.name', read_only=True)
    cmpname = serializers.CharField(source='company.name', read_only=True)


    class Meta:
        model = ApiConfigModel
        fields = ['id', 'api_name', 'endpoint', 'http_method','base_url', 'request_type', 'description', 'status', 'created_time', 'updated_time', 'created_by', 'updated_by', 'company', 'connection','cmpname','auth_type','conn_name']

    def get_status(self, obj) : 
 
        return '1' if obj.status == True else '0'
    

class ApiListSerializer(serializers.ModelSerializer):


    description = serializers.CharField(required=False)

    status = serializers.SerializerMethodField()

    class Meta:
        model = ApiConfigModel
        fields = ['id', 'api_name', 'endpoint', 'http_method','base_url', 'request_type', 'description', 'status', 'created_time', 'updated_time', 'created_by', 'updated_by', 'company', 'connection']


    def get_status(self, obj) : 

        return 'Enabled' if obj.status == True else 'Disabled'
    

# class ApiParamsSerializer(serializers.ModelSerializer): 

#     # description = serializers.CharField(required=False, allow_blank=True)
#     created_by = serializers.CharField(required=False, allow_blank=True)
#     updated_by = serializers.CharField(required=False, allow_blank=True)
    
    
#     # auth_type = serializers.CharField(source='connection.auth_type', read_only=True)
#     # conn_name = serializers.CharField(source='connection.name', read_only=True)
#     # cmpname = serializers.CharField(source='company.name', read_only=True)


#     class Meta:
#         model = ApiParamConfigModel
#         fields = ['id', 'field_name', 'location', 'data_type', 'required', 'default_value', 'status', 'created_time', 'updated_time', 'created_by', 'updated_by', 'api_id', 'company_id', 'connection_id']


class ApiParamsSerializer(serializers.ModelSerializer):

    class Meta:
        model = ApiParamConfigModel
        fields = '__all__'

class JsonTestSerializer(serializers.ModelSerializer):

    class Meta:
        model = ApiJsonUserConfig
        fields = '__all__'