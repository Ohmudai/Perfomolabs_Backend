from rest_framework import serializers
from apps.client_user.models.fabric.mes_priority_plan_mas import MesPriorityPlanMasModel

class  MesPriorityPlanMaserializer(serializers.ModelSerializer):

    po_ids = serializers.ListField( child=serializers.IntegerField(), write_only=True)
    style_name = serializers.CharField(source='style_id.style_name', read_only=True)


    class Meta:
        model = MesPriorityPlanMasModel
        fields = ['id', 'style_id', 'plan_no','process_ids', 'po_ids', 'total_po_qty', 'created_by', 'created_at', 'updated_by', 'updated_at', 'style_name']


    def create(self, validated_data):
        po_ids = validated_data.pop('po_ids', [])

        validated_data['po_ids'] = str(", ".join(map(str, po_ids)))

        return MesPriorityPlanMasModel.objects.create(**validated_data)

    def update(self, instance, validated_data):
        po_ids = validated_data.pop('po_ids', None)

        if po_ids is not None:
            instance.po_ids = str(", ".join(map(str, po_ids)))

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        instance.save()

        return instance

   