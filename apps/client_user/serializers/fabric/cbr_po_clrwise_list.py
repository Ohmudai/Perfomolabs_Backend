from rest_framework import serializers

class CbrPoClrListnewSerializer(serializers.Serializer):

    po__buyer_ord_no = serializers.CharField()
    po__buyer_ord_dt = serializers.DateField()
    po__buyer_ex_fac_dt = serializers.DateField()
    po__buyer_name = serializers.CharField()
    po__style_no = serializers.CharField()
    po__style_id = serializers.IntegerField()
    po__style_type = serializers.CharField()
   
    color_ids = serializers.CharField()
    color_names = serializers.CharField()

    ord_qty = serializers.IntegerField()
    cut_ord_qty = serializers.IntegerField()

    # cut_qty = serializers.IntegerField(default=0)
    # bal_cut = serializers.IntegerField(default=0)

        
