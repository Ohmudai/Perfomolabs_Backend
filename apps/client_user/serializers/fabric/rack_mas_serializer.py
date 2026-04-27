from rest_framework import serializers
from apps.client_user.models.fabric.mes_rack_mas import MesRackMas, MesRackLineDetails


class RackLineDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = MesRackLineDetails
        fields = ['id', 'rack_name', 'capacity']


class RackMasSerializer(serializers.ModelSerializer):
    line_details = serializers.SerializerMethodField()

    class Meta:
        model = MesRackMas
        fields = [
            'id',
            'name',
            'fabric_godown_id',
            'req_lines',
            'req_cols',
            'capacity_per_pallet',
            'status',
            'created_by',
            'updated_by',
            'created_at',
            'updated_at',
            'line_details'
        ]

    def get_line_details(self, obj):
        lines = MesRackLineDetails.objects.filter(rack_id=obj.id)
        return RackLineDetailsSerializer(lines, many=True).data


class RackLineWithNameSerializer(serializers.ModelSerializer):
    rack_name_master = serializers.SerializerMethodField()

    class Meta:
        model = MesRackLineDetails
        fields = [
            'id',
            'rack_name_master',
            'rack_name',
            'capacity',
            'allotted',
            'balance'
        ]

    def get_rack_name_master(self, obj):
        rack = MesRackMas.objects.filter(id=obj.rack_id).first()
        return rack.name if rack else None