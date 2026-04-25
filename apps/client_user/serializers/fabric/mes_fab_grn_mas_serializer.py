from rest_framework import serializers
from apps.client_user.models.fabric.mes_fab_grn_mas import MesFabricGrnMas
from apps.client_user.models.fabric.mes_fab_grn_det import MesFabricGrnDet
from apps.client_user.serializers.fabric.mes_fab_grn_det_serializer import MesFabricGrnDetSerializer

class MesFabricGrnMasSerializer(serializers.ModelSerializer):

    roll_list = MesFabricGrnDetSerializer(many=True)
    
    style_no = serializers.CharField(source='style_id.style_no', read_only=True)
    grn_party = serializers.CharField(source='party_id.name', read_only=True)
    fab_type = serializers.CharField(source='fab_type_id.name', read_only=True)
    fab_name = serializers.CharField(source='fab_id.name', read_only=True)
    fab_color = serializers.CharField(source='fab_color_id.name', read_only=True)
    uom_name = serializers.CharField(source='uom_id.name', read_only=True)
    fab_mill = serializers.CharField(source='mill_id.name', read_only=True)
   

    class Meta:
        model = MesFabricGrnMas
        fields = ['id', 'lot_no', 'no_of_rolls', 'total_qty', 'created_by', 'created_at', 'updated_by', 'updated_at', 'grn_no', 'p_dc_no', 'grn_date', 'than_no', 'fab_color', 'fab_mill', 'fab_name', 'fab_type', 'fab_width', 'grn_party', 'po_date', 'po_no', 'style_no', 'uom', 'fab_color_id', 'fab_id', 'fab_type_id', 'mill_id', 'party_id', 'style_id', 'uom_id','roll_list', 'uom_name','w_uom_id','no_of_thans']

    def create(self, validated_data):

        items_data = validated_data.pop('roll_list', [])  
        
        fab_po = MesFabricGrnMas.objects.create(**validated_data)

        for item in items_data:

            if item.get('roll_wt') and float(item.get('roll_wt')) > 0:

                MesFabricGrnDet.objects.create(grn=fab_po, fab_po_id=fab_po.fab_po_id, **item)

        return fab_po
    

    def update(self, instance, validated_data):
        items_data = validated_data.pop('roll_list', [])

        # 🔹 Update parent
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        # 🔹 Track existing IDs
        existing_ids = []

        print (items_data)

        for item in items_data:

            item_id = item.get('id')

            if item.get('roll_wt') and float(item.get('roll_wt')) > 0:

                if item_id:
                    obj = MesFabricGrnDet.objects.filter(id=item_id, grn=instance).first()
                    
                    if obj:
                        # UPDATE
                        for key, value in item.items():
                            setattr(obj, key, value)
                        obj.save()
                        existing_ids.append(obj.id)
                    else:
                        # CREATE if id not found
                        new_obj = MesFabricGrnDet.objects.create(grn=instance,fab_po_id=instance.fab_po_id, **item)
                        existing_ids.append(new_obj.id)
                else:
                    # CREATE
                    new_obj = MesFabricGrnDet.objects.create(grn=instance,fab_po_id=18, **item)
                    existing_ids.append(new_obj.id)
            else : 
                MesFabricGrnDet.objects.filter(id=item_id).delete()

        return instance
    