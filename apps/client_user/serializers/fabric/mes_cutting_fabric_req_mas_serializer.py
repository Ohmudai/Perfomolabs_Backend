from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_fabric_req_mas import MesCuttingFabricReqMasModel

class MesCuttingFabReqSerializer(serializers.ModelSerializer):
    
    style_name = serializers.CharField(source='style_id.style_no', read_only=True)
    plan_no = serializers.CharField(source='plan_id.plan_no', read_only=True)
    gmt_color = serializers.CharField(source='gmt_color_id.name', read_only=True)
    fab = serializers.CharField(source='fabric_id.name', read_only=True)
    fab_color = serializers.CharField(source='fabric_color_id.name', read_only=True)
    part_name = serializers.CharField(source='part.name', read_only=True)

    class Meta:
        model = MesCuttingFabricReqMasModel
        fields = ['id', 'style_id', 'plan_id', 'gmt_color_id', 'fabric_id', 'fabric_color_id', 'req_qty', 'issue_qty', 'issue_bal_qty', 'utlz_qty',  'request_date', 'request_from','part_name', 'request_person', 'request_to','style_name','plan_no','gmt_color','fab','fab_color']

