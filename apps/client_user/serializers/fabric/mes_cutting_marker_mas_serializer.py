from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_marker_mas import MesCuttingMarkerMas
from apps.client_user.models.fabric.mes_cutting_marker_det import MesCuttingMarkerDet
from apps.client_user.models.fabric.mes_cutting_marker_sizes import MesCuttingMarkerSizes

from apps.client_user.models.fabric.mes_style_mas import MesStyleMasModel
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.fabric_mas import MesFabricMasModel
from apps.client_user.models.fabric.part import MesPartMasModel


from apps.client_user.serializers.fabric.mes_cutting_marker_det_serializer import MesCuttingMarkerDetSerializer

class MesCuttingMarkerMasSerializer(serializers.ModelSerializer):

    marker_list = MesCuttingMarkerDetSerializer(many=True)   

    style_id = serializers.PrimaryKeyRelatedField(
        queryset=MesStyleMasModel.objects.all(),
        source='style'
    ) 

    gmt_color_id = serializers.PrimaryKeyRelatedField(
    queryset=ColorMas.objects.all(),
    source='gmt_color'
    )

    fabric_id = serializers.PrimaryKeyRelatedField(
    queryset=MesFabricMasModel.objects.all(),
    source='fabric'
    )   

    fab_color_id = serializers.PrimaryKeyRelatedField(
        queryset=ColorMas.objects.all(),
        source='fabric_color'
    )

    part_id = serializers.PrimaryKeyRelatedField(
        queryset=MesPartMasModel.objects.all(),
        source='part'
    )

    class Meta:
        model = MesCuttingMarkerMas
        fields = ['id', 'style_id', 'gmt_color_id','fabric_id','fab_color_id', 'part_id', 'created_by', 'created_at', 'updated_by', 'updated_at','marker_list']

    def create(self, validated_data):

        marker_list = validated_data.pop('marker_list', [])  
        
        marker_mas = MesCuttingMarkerMas.objects.create(**validated_data)
        
        for marker in marker_list:

            if marker.get('total') and float(marker.get('total')) > 0:

                size_list = marker.pop('size_list', [])  

                marker_det = MesCuttingMarkerDet.objects.create(marker_mas=marker_mas, **marker)    

                for size in size_list:
                                        
                    MesCuttingMarkerSizes.objects.create(marker_det=marker_det,marker_mas=marker_mas, **size)

        return marker_mas
    

    def update(self, instance, validated_data):

        marker_list = validated_data.pop('marker_list', [])

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        for marker in marker_list:

            if marker.get('total') and float(marker.get('total')) > 0:

                marker_id = marker.get('id')

                size_list = marker.pop('size_list', [])
                marker.pop('id', None)
                

                if marker_id:
                    marker_data = MesCuttingMarkerDet.objects.filter(
                        id=marker_id,
                        marker_mas=instance
                    ).first()

                    if marker_data:
                        for key, value in marker.items():
                            setattr(marker_data, key, value)
                        marker_data.save()
                    else:
                        marker_data = MesCuttingMarkerDet.objects.create(
                            marker_mas=instance,
                            **marker
                        )
                else:
                    marker_data = MesCuttingMarkerDet.objects.create(
                        marker_mas=instance,
                        **marker
                    )

                for size in size_list:

                    size_id = size.get('size_id')
                    size.pop('id', None)

                    if size_id:
                        size_det = MesCuttingMarkerSizes.objects.filter(
                            size_id=size_id,
                            marker_det=marker_data, marker_mas=instance
                        ).first()

                        if size_det:
                            for key, value in size.items():
                                setattr(size_det, key, value)
                            size_det.save()
                        else:
                            MesCuttingMarkerSizes.objects.create( marker_det=marker_data, marker_mas=instance,**size)
                    else:

                        MesCuttingMarkerSizes.objects.create(marker_det=marker_data, marker_mas=instance,**size)

        return instance