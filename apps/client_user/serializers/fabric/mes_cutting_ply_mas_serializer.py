from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_ply_mas import MesCuttingPlyMasModel
from apps.client_user.models.fabric.mes_cutting_ply_det import MesCuttingPlyDetModel
from apps.client_user.models.fabric.mes_cutting_ply_sizes import MesCuttingPlySizesModel

from apps.client_user.models.fabric.mes_priority_plan_mas import MesPriorityPlanMasModel
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.fabric_mas import MesFabricMasModel
from apps.client_user.models.fabric.part import MesPartMasModel

from apps.client_user.serializers.fabric.mes_cutting_ply_det_serializer import MesCuttingPlyDetSerializer
from apps.client_user.services.marker_service import add_fab_req



class MesCuttingPlyMasSerializer(serializers.ModelSerializer):
    
    marker_list = MesCuttingPlyDetSerializer(many=True)   

    plan_id = serializers.PrimaryKeyRelatedField(
        queryset=MesPriorityPlanMasModel.objects.all(),
        source='plan'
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
        model = MesCuttingPlyMasModel
        fields = ['id', 'avg_cons', 'total_plies', 'fab_req_qty', 'cut_plan_qty','per_pcs_ply','created_by', 'created_at', 'updated_by', 'updated_at', 'fabric_id', 'fab_color_id', 'gmt_color_id', 'plan_id','style_id','part_id', 'marker_list']



    def create(self, validated_data) :

        marker_list = validated_data.pop('marker_list', [])

        ply_mas = MesCuttingPlyMasModel.objects.create(**validated_data)

        print(ply_mas)

        for marker in marker_list :
            
            marker.pop('pre_total_fab_required', None)

            size_list = marker.pop('size_list',[])

            ply_det = MesCuttingPlyDetModel.objects.create(ply_mas=ply_mas, **marker)

            req_qty = float(marker.get('total_fab_required', 0))

            add_fab_req(ply_mas.style_id_id,ply_mas.plan_id,ply_mas.gmt_color_id,ply_mas.fabric_id,ply_mas.part_id,ply_mas.fabric_color_id,req_qty)
            
            for size in size_list:
                
                MesCuttingPlySizesModel.objects.create(ply_mas=ply_mas,ply_det=ply_det,**size)
         
        return ply_mas




    def update(self, instance, validated_data):


        marker_list = validated_data.pop('marker_list', [])   
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()     
        
        for marker in marker_list:

            ply_det_id = marker.get('id')

            size_list = marker.pop('size_list', [])

            req_qty = float(marker.get('total_fab_required', 0)) - float(marker.get('pre_total_fab_required') or 0)

            marker.pop('pre_total_fab_required', None)

            
            if ply_det_id:

                ply_data = MesCuttingPlyDetModel.objects.filter(id=ply_det_id,ply_mas=instance).first()
                                
                if ply_data:

                    for key, value in marker.items():
                            
                        setattr(ply_data, key, value)

                        ply_data.save()
                
                
                add_fab_req(instance.style_id_id,instance.plan_id,instance.gmt_color_id,instance.fabric_id,instance.part_id,instance.fabric_color_id,req_qty)
            
                for size in size_list:

                    size_id = size.get('size_id')
                    size.pop('id', None)

                    if size_id:
                        size_det = MesCuttingPlySizesModel.objects.filter(
                            size_id=size_id,
                            ply_det=ply_data,
                            ply_mas=instance
                        ).first()

                        if size_det:
                            
                            for key, value in size.items():
                               
                                setattr(size_det, key, value)

                                size_det.save()

        return instance