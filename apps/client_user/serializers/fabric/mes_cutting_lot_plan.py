from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_lot_plan_mas import MesCuttingLotPlanMas

class MesCuttingLotPlannSerializer(serializers.ModelSerializer):
    
    style_name = serializers.CharField(source='style_id.style_no', read_only=True)
    plan_no = serializers.CharField(source='plan_id.plan_no', read_only=True)
    gmt_color = serializers.CharField(source='gmt_color_id.name', read_only=True)
    fab = serializers.CharField(source='fabric_id.name', read_only=True)
    fab_color = serializers.CharField(source='fabric_color_id.name', read_only=True)
    part_name = serializers.CharField(source='part.name', read_only=True)
    issue_no = serializers.CharField(source='fab_issue.issue_no', read_only=True)

    class Meta:
        model = MesCuttingLotPlanMas
        fields = ['id', 'plan_date', 'fab_plan_qty', 'can_cut_qty', 'req_total_plies', 'max_plies', 'plies_cnt_perc',  'fab_color', 'fab', 'gmt_color', 'plan_no', 'style_name', 'part_name','lot_plan_no','issue_no']

