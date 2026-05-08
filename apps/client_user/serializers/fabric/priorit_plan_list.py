from rest_framework import serializers
from apps.client_user.models.fabric.cbr_po_clrwise import CbrPoClrwise

class CbrPriorityPlanListSerializer(serializers.Serializer):


    plan_id = serializers.IntegerField()
    style_id = serializers.IntegerField()
    marker_mas_id = serializers.IntegerField()
    fabric_id = serializers.IntegerField()
    fab_color_id = serializers.IntegerField()
    gmt_color_id = serializers.IntegerField()
    style_id = serializers.IntegerField()
    part_id = serializers.IntegerField()

    plan_no = serializers.CharField()
    style_name = serializers.CharField()
    fabric_name = serializers.CharField()
    part_name = serializers.DateField()

    total_po_qty = serializers.IntegerField()

        