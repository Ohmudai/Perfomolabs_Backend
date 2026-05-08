from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_lot_plan_mas import MesCuttingLotPlanMas
from apps.client_user.models.fabric.mes_cutting_lot_plan_sizes import MesCuttingLotPlanSizes
from apps.client_user.models.fabric.mes_cutting_lot_plan_markers import MesCuttingLotPlanMarkers
from apps.client_user.models.fabric.mes_cutting_lot_plan_marker_layers import MesCuttingLotPlanMarkerLayers
from apps.client_user.models.fabric.mes_cutting_lot_plan_marker_sizes import MesCuttingLotPlanMarkerSizes
from apps.client_user.models.fabric.part import MesPartMasModel

from apps.client_user.serializers.fabric.mes_cutting_lot_plan_sizes_serializer import MesCuttingLotPlanSizeSerializer
from apps.client_user.serializers.fabric.mes_cutting_lot_plan_markers_serializer import MesCuttingLotPlanMarkerSerializer
from apps.client_user.services.layer_service import get_max_lot_plan_no
from apps.client_user.models.fabric.mes_cutting_fabric_issue_mas import MesCuttingFabricIssueMasModel



class MesCuttinglotPlanMasSerializer(serializers.ModelSerializer):


    plies_cnt_perc = serializers.IntegerField(required=False)   

    part_id = serializers.PrimaryKeyRelatedField(
        queryset=MesPartMasModel.objects.all(),
        source='part'
    ) 

    issue_id = serializers.PrimaryKeyRelatedField(
        queryset=MesCuttingFabricIssueMasModel.objects.all(),
        source='fab_issue'
    ) 
     
    qty_details = MesCuttingLotPlanSizeSerializer(many=True, required=False)   
    marker_list = MesCuttingLotPlanMarkerSerializer(many=True, required=False)   

    class Meta:
        model = MesCuttingLotPlanMas
        fields = ['id', 'plan_date', 'fab_plan_qty', 'can_cut_qty', 'fabric_color_id', 'fabric_id', 'gmt_color_id', 'plan_id', 'style_id', 'max_plies', 'part_id','issue_id','plies_cnt_perc', 'req_total_plies', 'qty_details','marker_list','po_ids','lot_plan_no']
      



    def create(self, validated_data) :

        qty_details = validated_data.pop('qty_details',[])
        marker_list = validated_data.pop('marker_list',[])

        validated_data['lot_plan_no'] = get_max_lot_plan_no()

        lot_plan_mas = MesCuttingLotPlanMas.objects.create(**validated_data)

        if lot_plan_mas.fab_issue:
            lot_plan_mas.fab_issue.lot_plan_id = lot_plan_mas.id
            lot_plan_mas.fab_issue.save(update_fields=['lot_plan_id'])


        for qty in qty_details :

            MesCuttingLotPlanSizes.objects.create(lot_plan_mas=lot_plan_mas, **qty)
            

        for marker in marker_list :
              
            
            lay_details = marker.pop('lay_details',[])
            size_list = marker.pop('size_list',[])

            lot_marker = MesCuttingLotPlanMarkers.objects.create(lot_plan_mas_id=lot_plan_mas, **marker)
            

            for lay in lay_details :   

                MesCuttingLotPlanMarkerLayers.objects.create(lot_plan_mas_id=lot_plan_mas,lot_plan_marker_id=lot_marker, **lay)
                
            for size in size_list :            

                MesCuttingLotPlanMarkerSizes.objects.create(lot_plan_mas_id=lot_plan_mas,lot_plan_marker_id=lot_marker, **size)
      
        return lot_plan_mas




    def update(self, instance, validated_data):

        qty_details = validated_data.pop('qty_details',[])
        marker_list = validated_data.pop('marker_list',[])

        print (qty_details)
        
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()     

        for qty in qty_details :
            
            qty_id = qty.get('id')

            if qty_id :

                qty_data = MesCuttingLotPlanSizes.objects.filter(id=qty_id,lot_plan_mas=instance).first()

                if qty_data :

                    for key, value in qty.items():
                        
                        setattr(qty_data, key, value)

                        qty_data.save()

        for marker in marker_list :

            lay_details = marker.pop('lay_details',[])
            size_list = marker.pop('size_list',[])            
            
            marker_id = marker.get('id')

            if marker_id :

                maker_data = MesCuttingLotPlanMarkers.objects.filter(id=marker_id,lot_plan_mas_id=instance).first()

                if maker_data :

                    for key, value in marker.items():
                        
                        setattr(maker_data, key, value)

                    maker_data.save()
                        
                    
                    MesCuttingLotPlanMarkerLayers.objects.filter(lot_plan_mas_id=instance, lot_plan_marker_id = maker_data).delete() 

                    for lay in lay_details :                            

                        MesCuttingLotPlanMarkerLayers.objects.create(lot_plan_mas_id=instance,lot_plan_marker_id=maker_data, **lay)
                                                    
                    for size in size_list :
                        
                        sizeid = lay.get('id') 

                        if sizeid :
                            
                            size_data = MesCuttingLotPlanMarkerSizes.objects.filter(id=sizeid,lot_plan_mas_id=instance, lot_plan_marker_id = maker_data).first()    

                            if size_data :

                                for key, value in size.items():                        
                                    setattr(size_data, key, value)
                                size_data.save()
        return instance