from rest_framework import serializers
from apps.client_user.models.fabric.mes_priority_plan_mas import MesPriorityPlanMasModel

class MesPriorityPlanMaserializer(serializers.ModelSerializer):

    class Meta:
        model = MesPriorityPlanMasModel
        fields = ['id', 'style_id', 'plan_no', 'po_ids', 'total_po_qty', 'created_by', 'created_at', 'updated_by', 'updated_at']

   