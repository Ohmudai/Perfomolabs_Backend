from rest_framework import serializers
from apps.client_user.models.fabric.mes_cut_bundle_piece_stk import MesCutBundlePieceStkModel
from apps.client_user.models.fabric.mes_style_mas import MesStyleMasModel
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.fabric_mas import MesFabricMasModel
from apps.client_user.models.fabric.part import MesPartMasModel

from apps.client_user.models.fabric.mes_cut_bundle_stk import MesCutBundleStkModel



class CutBundleStkSerializer(serializers.ModelSerializer):

    style_no = serializers.CharField(source='style_id.style_no', read_only=True)
    fab_name = serializers.CharField(source='fabric_id.name', read_only=True)
    fab_color = serializers.CharField(source='fab_color_id.name', read_only=True)
    gmt_color = serializers.CharField(source='gmt_color_id.name', read_only=True)
    part = serializers.CharField(source='part_id.name', read_only=True)



        
    class Meta:
        model = MesCutBundleStkModel
        # fields = ['id', 'location_id', 'lay_id', 'barcode_id', 'piece_count', 'created_time', 'updated_time', 'created_by', 'updated_by', 'fabric_color_id', 'fabric_id', 'gmt_color_id', 'part_id', 'plan_id', 'style_no'
        # ]
        fields = ['style_no']

        

   