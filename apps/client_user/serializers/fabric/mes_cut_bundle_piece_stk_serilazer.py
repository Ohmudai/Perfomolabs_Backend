from rest_framework import serializers
from apps.client_user.models.fabric.mes_cut_bundle_piece_stk import MesCutBundlePieceStkModel
from apps.client_user.models.fabric.mes_style_mas import MesStyleMasModel
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.fabric_mas import MesFabricMasModel
from apps.client_user.models.fabric.part import MesPartMasModel

from apps.client_user.models.fabric.mes_cut_bundle_piece_stk import MesCutBundlePieceStkModel
from apps.client_user.models.Common.size import SizeMas



class CutBundleStkPieceSerializer(serializers.ModelSerializer):


    style_id = serializers.PrimaryKeyRelatedField(
    queryset=MesStyleMasModel.objects.all()
    )

    gmt_color_id = serializers.PrimaryKeyRelatedField(
        queryset=ColorMas.objects.all()
    )

    fabric_id = serializers.PrimaryKeyRelatedField(
        queryset=MesFabricMasModel.objects.all()
    )

    fabric_color_id = serializers.PrimaryKeyRelatedField(
        queryset=ColorMas.objects.all()
    )

    part_id = serializers.PrimaryKeyRelatedField(
        queryset=MesPartMasModel.objects.all(),
        source='part'
    )

    budle_stk_id = serializers.PrimaryKeyRelatedField(
    queryset=MesCutBundlePieceStkModel.objects.all(),
    source='bundle'
    )
    size_id = serializers.PrimaryKeyRelatedField(
        queryset=SizeMas.objects.all(),
        source='size'
    )

        
    class Meta:
        model = MesCutBundlePieceStkModel
        fields = [
            'id', 'location_id', 'lay_id', 'barcode_id', 'piece_no', 'created_time', 'updated_time', 'created_by', 'updated_by', 'budle_stk_id', 'fabric_color_id', 'fabric_id', 'gmt_color_id', 'part_id', 'plan_id', 'style_id','size_id'
        ]

        

   