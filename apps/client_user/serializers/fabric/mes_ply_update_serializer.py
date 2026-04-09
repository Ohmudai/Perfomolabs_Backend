from rest_framework import serializers
from apps.client_user.models.fabric.mes_cutting_marker_mas import MesCuttingMarkerMas
from apps.client_user.models.fabric.mes_cutting_marker_det import MesCuttingMarkerDet
from apps.client_user.models.fabric.mes_cutting_marker_sizes import MesCuttingMarkerSizes
from apps.client_user.serializers.fabric.mes_cutting_marker_det_serializer import MesCuttingMarkerDetSerializer
from apps.client_user.services.marker_service import add_fab_req

class MesPlyUpdateSerializer(serializers.ModelSerializer):

    marker_list = MesCuttingMarkerDetSerializer(many=True)   
 

    class Meta:
        model = MesCuttingMarkerMas
        fields = ['id', 'style_id', 'color_id', 'fabric_id','marker_list']


    def update(self, instance, validated_data):

        marker_list = validated_data.pop('marker_list', [])

        
        for marker in marker_list:

            marker_id = marker.get('id')

            size_list = marker.pop('size_list', [])
            marker.pop('id', None)
            

            if marker_id:
                marker_data = MesCuttingMarkerDet.objects.filter(
                    id=marker_id,
                    marker_mas=instance
                ).first()

                if marker_data:

                    for key in ['total_fab_required', 'total_plies']:

                        if key in marker:

                            setattr(marker_data, key, marker[key])  

                            marker_data.save()
                
                req_qty = float(marker.get('total_fab_required', 0)) - float(marker.get('pre_total_fab_required') or 0)

                add_fab_req(instance.style_id,1,instance.color_id,1,1,req_qty)
            
            for size in size_list:

                    size_id = size.get('size_id')
                    size.pop('id', None)

                    if size_id:
                        size_det = MesCuttingMarkerSizes.objects.filter(
                            size_id=size_id,
                            marker_det=marker_data,
                            marker_mas=instance
                        ).first()

                        if size_det:
                            
                            for key in ['cut_plan_qty']:
                                if key in size:
                                    setattr(size_det, key, size[key]) 
                                    size_det.save()

                          
                   

        return instance