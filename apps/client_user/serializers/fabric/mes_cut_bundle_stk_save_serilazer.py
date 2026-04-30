from rest_framework import serializers
from apps.client_user.models.fabric.mes_cut_bundle_stk import MesCutBundleStkModel
from apps.client_user.models.fabric.mes_style_mas import MesStyleMasModel
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.fabric_mas import MesFabricMasModel
from apps.client_user.models.fabric.part import MesPartMasModel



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
        queryset=MesPartMasModel.objects.all()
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
            'style_id'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

    def create(self, validated_data):

        obj = MesCutBundleStkModel.objects.create(**validated_data)

        return obj
            
        

   