from rest_framework import serializers
from apps.client_user.models.fabric.cbr_po_clrwise import CbrPoClrwise

class CbrPoClrListSerializer(serializers.Serializer):

    buyer_ord_no = serializers.CharField()
    buyer_ord_dt = serializers.DateField()
    buyer_ex_fac_dt = serializers.DateField()
    buyer_name = serializers.CharField()
    part_name = serializers.CharField()
    style_no = serializers.CharField()
    style_id = serializers.IntegerField()
    style_type = serializers.CharField()
    fab_id = serializers.CharField()
    part_id = serializers.CharField()
    fab_color_id = serializers.CharField()
    fab_name = serializers.CharField()

    color_ids = serializers.CharField()
    color_names = serializers.CharField()

    ord_qty = serializers.IntegerField()
    cut_ord_qty = serializers.IntegerField()

    cut_qty = serializers.IntegerField(default=0)
    bal_cut = serializers.IntegerField(default=0)

        
