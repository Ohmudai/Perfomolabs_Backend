from rest_framework import serializers
from apps.client_user.models.fabric.mes_cut_bundle_stk import MesCutBundleStkModel
from apps.client_user.models.fabric.mes_cut_bundle_piece_stk import MesCutBundlePieceStkModel
from apps.client_user.models.fabric.mes_style_mas import MesStyleMasModel
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.fabric_mas import MesFabricMasModel
from apps.client_user.models.fabric.part import MesPartMasModel
from apps.client_user.models.Common.size import SizeMas

from apps.client_user.serializers.fabric.mes_cut_bundle_piece_stk_serilazer import CutBundleStkPieceSerializer



class CutBundleStkSaveSerializer(serializers.ModelSerializer):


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

    size_id = serializers.PrimaryKeyRelatedField(
        queryset=SizeMas.objects.all(),
        source='size'
    )

    
    piece_list = serializers.ListField(
        child=serializers.DictField(),
        required=False
    )
    
    class Meta:
        model = MesCutBundleStkModel
        fields = [
            'id',
            'location_id',
            'lay_id',
            'barcode_id',
            'piece_count',
            'created_time',
            'updated_time',
            'created_by',
            'updated_by',
            'fabric_color_id',
            'fabric_id',
            'gmt_color_id',
            'part_id',
            'plan_id',
            'style_id',
            'size_id',
            'piece_list'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

    def create(self, validated_data):

        piece_list = validated_data.pop('piece_list', [])

        obj = MesCutBundleStkModel.objects.create(**validated_data)

        print(validated_data)

        for pc in piece_list:

            MesCutBundlePieceStkModel.objects.create(
                bundle=obj,
                piece_no=pc['piece_no'],
                created_by=validated_data['created_by'],
                updated_by=validated_data['updated_by'],
                style_id=validated_data['style_id'],
                plan_id=validated_data['plan_id'],
                fabric_id=validated_data['fabric_id'],
                fabric_color_id=validated_data['fabric_color_id'],
                gmt_color_id=validated_data['gmt_color_id'],
                part=validated_data['part'],
                location_id=validated_data['location_id'],
                lay_id=validated_data['lay_id'],
                barcode_id=validated_data['barcode_id'],
                size=validated_data['size']
            )

        return obj
   
   