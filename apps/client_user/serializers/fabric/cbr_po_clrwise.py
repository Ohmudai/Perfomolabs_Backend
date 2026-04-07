from rest_framework import serializers
from apps.client_user.models.fabric.cbr_po_clrwise import CbrPoClrwise

class CbrPoClrListSerializer(serializers.Serializer):

    buyer_ord_no = serializers.CharField(source='po__buyer_ord_no')
    buyer_ord_dt = serializers.DateField(source='po__buyer_ord_dt')
    buyer_ex_fac_dt = serializers.DateField(source='po__buyer_ex_fac_dt')
    buyer_name = serializers.CharField(source='po__buyer_name')
    style_no = serializers.CharField(source='po__style_no')
    style_id = serializers.CharField(source='po__style_id')
    style_type = serializers.CharField(source='po__style_type')


    po_id = serializers.IntegerField()
    color_ids = serializers.CharField()
    color_names = serializers.CharField()
    ord_qty = serializers.IntegerField()
    cut_ord_qty = serializers.IntegerField()
    cut_qty = serializers.IntegerField(default='0')
    bal_cut = serializers.IntegerField(default='0')

        