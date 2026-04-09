from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_fabric_req_mas import MesCuttingFabricReqMasModel

class MesCuttingFabReqSerializer(serializers.ModelSerializer):

    class Meta:
        model = MesCuttingFabricReqMasModel
        fields = ['id', 'style_id', 'plan_id', 'gmt_color_id', 'fabric_id', 'fabric_color_id', 'req_qty', 'issue_qty', 'issue_bal_qty', 'utlz_qty',  'request_date', 'request_from', 'request_person', 'request_to']

