from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_ply_mas import MesCuttingPlyMasModel
from apps.client_user.models.fabric.mes_cutting_ply_det import MesCuttingPlyDetModel
from apps.client_user.models.fabric.mes_cutting_ply_sizes import MesCuttingPlySizesModel

from apps.client_user.models.fabric.mes_priority_plan_mas import MesPriorityPlanMasModel
from apps.client_user.models.Common.color import ColorMas
from apps.client_user.models.fabric.fabric_type import MesFabricTypeMas

from apps.client_user.serializers.fabric.mes_cutting_ply_det_serializer import MesCuttingPlyDetSerializer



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
        queryset=MesFabricTypeMas.objects.all(),
        source='fabric'
    )

    fab_color_id = serializers.PrimaryKeyRelatedField(
        queryset=ColorMas.objects.all(),
        source='fabric_color'
    )

    class Meta:
        model = MesCuttingPlyMasModel
        fields = ['id', 'avg_cons', 'total_plies', 'fab_req_qty', 'created_by', 'created_at', 'updated_by', 'updated_at', 'fabric_id', 'fab_color_id', 'gmt_color_id', 'plan_id', 'marker_list']



    def create(self, validated_data) :

        marker_list = validated_data.pop('marker_list', [])

        ply_mas = MesCuttingPlyMasModel.objects.create(**validated_data)

        for marker in marker_list :

            print(marker)

            size_list = marker.pop('size_list',[])

            ply_det = MesCuttingPlyDetModel.objects.create(ply_mas=ply_mas, **marker)

            # req_qty = float(marker.get('total_fab_required', 0)) - float(marker.get('pre_total_fab_required') or 0)

            # add_fab_req(instance.style_id,1,instance.color_id,1,1,req_qty)
            
            for size in size_list:
                
                MesCuttingPlySizesModel.objects.create(ply_mas=ply_mas,ply_det=ply_det,**size)
         
        return ply_mas




    # def update(self, instance, validated_data):

        # marker_list = validated_data.pop('marker_list', [])

        
        # for marker in marker_list:

        #     marker_id = marker.get('id')

        #     size_list = marker.pop('size_list', [])
        #     marker.pop('id', None)
            

        #     if marker_id:
        #         marker_data = MesCuttingPlyDetModel.objects.filter(
        #             id=marker_id,
        #             marker_mas=instance
        #         ).first()

        #         if marker_data:

        #             for key in marker.items():

        #                 if key in marker:

        #                     setattr(marker_data, key, marker[key])  

        #                     marker_data.save()
                
        #         req_qty = float(marker.get('total_fab_required', 0)) - float(marker.get('pre_total_fab_required') or 0)

        #         add_fab_req(instance.style_id,1,instance.color_id,1,1,req_qty)
            
        #     for size in size_list:

        #             size_id = size.get('size_id')
        #             size.pop('id', None)

        #             if size_id:
        #                 size_det = MesCuttingPlySizesModel.objects.filter(
        #                     size_id=size_id,
        #                     marker_det=marker_data,
        #                     marker_mas=instance
        #                 ).first()

        #                 if size_det:
                            
        #                     for key in size.items():
        #                         if key in size:
        #                             setattr(size_det, key, size[key]) 
        #                             size_det.save()

                          
                   

        # return instance