from rest_framework import serializers
from apps.client_user.models.fabric.fab_po_list import FabPoList

class FabricPoListSerializer(serializers.ModelSerializer):

    class Meta:
        model = FabPoList
        fields = ['po_no','po_date','po_party','style_no','fab_name','fab_type','fab_color','fab_mill','fab_width','po_qty']