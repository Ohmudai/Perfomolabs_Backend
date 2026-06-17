from rest_framework import serializers

class CbrPoClrListnewSerializer(serializers.Serializer):

    cbr_no = serializers.SerializerMethodField(read_only=True)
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


    def get_cbr_no(self, obj):

        return  f"{obj.po.cbr.style.name} /  {obj.cbr.cbr_no}"

        
