from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_lay_entry_mas import MesCuttingLayEntryMasModel


class MesCuttingBundleNumberListSerializer(serializers.ModelSerializer):
    
    style_name = serializers.CharField(source='style_id.style_no', read_only=True)
    gmt_color = serializers.CharField(source='gmt_color_id.name', read_only=True)
    fab = serializers.CharField(source='fabric_id.name', read_only=True)
    fab_color = serializers.CharField(source='fabric_color_id.name', read_only=True)
    lay_no = serializers.CharField(source='lot_plan_lay_id.lay_no', read_only=True)
    # part_name = serializers.CharField(source='part.name', read_only=True)

    class Meta:
        model = MesCuttingLayEntryMasModel
        fields = ['id', 'date', 'planned_plies','lay_no', 'total_issue', 'total_no_of_ply', 'total_used_bit', 'total_unused_bit', 'fab_color', 'fab', 'gmt_color', 'lot_plan_lay_id', 'style_name']


