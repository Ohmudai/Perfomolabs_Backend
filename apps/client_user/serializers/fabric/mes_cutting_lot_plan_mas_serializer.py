from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_lot_plan_mas import MesCuttingLotPlanMas

from apps.client_user.serializers.fabric.mes_cutting_ply_det_serializer import MesCuttingPlyDetSerializer
from apps.client_user.services.marker_service import add_fab_req



class MesCuttinglotPlanMasSerializer(serializers.ModelSerializer):
     

    class Meta:
        model = MesCuttingLotPlanMas
        fields = ['id', 'plan_date', 'lot_no', 'fab_plan_qty', 'can_cut_qty', 'created_time', 'updated_time', 'created_by', 'updated_by', 'fabric_color_id', 'fabric_id', 'gmt_color_id', 'plan_id', 'style_id', 'max_plies', 'plies_cnt_perc', 'req_total_plies', 'qty_details', 'marker_list']



    # def create(self, validated_data) :

    #     marker_list = validated_data.pop('marker_list', [])

    #     ply_mas = MesCuttingPlyMasModel.objects.create(**validated_data)

    #     for marker in marker_list :

    #         size_list = marker.pop('size_list',[])

    #         ply_det = MesCuttingPlyDetModel.objects.create(ply_mas=ply_mas, **marker)

    #         req_qty = float(marker.get('total_fab_required', 0))

    #         add_fab_req(ply_mas.style_id,1,ply_mas.gmt_color_id,1,1,req_qty)
            
    #         for size in size_list:
                
    #             MesCuttingPlySizesModel.objects.create(ply_mas=ply_mas,ply_det=ply_det,**size)
         
    #     return ply_mas




    # def update(self, instance, validated_data):

        # marker_list = validated_data.pop('marker_list', [])   
        
        # for attr, value in validated_data.items():
        #     setattr(instance, attr, value)
        # instance.save()     
        
        # for marker in marker_list:

        #     ply_det_id = marker.get('id')

        #     size_list = marker.pop('size_list', [])
            
        #     if ply_det_id:

        #         ply_data = MesCuttingPlyDetModel.objects.filter(id=ply_det_id,ply_mas=instance).first()
                
        #         print(ply_data)
                
        #         if ply_data:

        #             for key, value in marker.items():
                            
        #                 setattr(ply_data, key, value)

        #                 ply_data.save()
                
        #         req_qty = float(marker.get('total_fab_required', 0)) - float(marker.get('pre_total_fab_required') or 0)

        #         add_fab_req(instance.style_id,1,instance.gmt_color_id,1,1,req_qty)
            
        #     for size in size_list:

        #             size_id = size.get('size_id')
        #             size.pop('id', None)

        #             if size_id:
        #                 size_det = MesCuttingPlySizesModel.objects.filter(
        #                     size_id=size_id,
        #                     ply_det=ply_data,
        #                     ply_mas=instance
        #                 ).first()

        #                 if size_det:
                            
        #                     for key, value in size.items():
                               
        #                         setattr(size_det, key, value)

        #                         size_det.save()

        # return instance