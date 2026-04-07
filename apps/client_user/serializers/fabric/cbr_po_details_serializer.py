from rest_framework import serializers
from apps.client_user.models.fabric.cbr_po_details import CbrPoDetails

class CbrPoListSerializer(serializers.ModelSerializer):

    class Meta:
        model = CbrPoDetails
        fields = ['id','buyer_ord_no','buyer_ord_dt','buyer_ex_fac_dt','po_no','po_ex_fac_dt','buyer_name','buyer_id','style_no','style_id','style_type']