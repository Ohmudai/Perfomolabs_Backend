from rest_framework import serializers
from apps.client_user.models.Common.party import PartyMas


class PartySerializer(serializers.ModelSerializer):
    class Meta:
        model = PartyMas
        fields = [
            'id', 'name', 'status', 'created_time', 'updated_time',
            'created_by', 'updated_by'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

   
