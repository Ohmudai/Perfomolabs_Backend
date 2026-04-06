from rest_framework import serializers
from apps.client_user.models.fabric.cbr_po_clrwise import CbrPoClrwise

class CbrPoClrListSerializer(serializers.Serializer):

    order_no = serializers.CharField(default='Test order')
    order_dt = serializers.DateField(default='2025-12-12')    
    style_no = serializers.CharField(default='Test Style')
    item_type = serializers.CharField(default='Test ITEM')
    cbr_id = serializers.IntegerField()
    color_ids = serializers.CharField()
    color_names = serializers.CharField()
    ord_qty = serializers.IntegerField()
    cut_ord_qty = serializers.IntegerField()
    cut_qty = serializers.IntegerField(default='0')
    bal_cut = serializers.IntegerField(default='0')

        