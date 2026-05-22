# apps/client_user/serializers/Common/responsibility_mas.py

from rest_framework import serializers
from apps.client_user.models.planner.pl_team_mas import TeamsMasModel


class TeamsSerializer(serializers.ModelSerializer):
    class Meta:
        model  = TeamsMasModel
        fields = [
            'id', 'name', 'status', 'created_time', 'updated_time', 'created_by', 'updated_by','approval_required'
        ]
        read_only_fields = ['id', 'created_time', 'updated_time']

    def validate(self, data):
        instance = self.instance
        errors   = {}

        name = data.get('name', '').strip() if data.get('name') else ''
        if name:
            query = TeamsMasModel.objects.filter(name__iexact=name)
            if instance:
                query = query.exclude(pk=instance.pk)
            if query.exists():
                errors['name'] = 'Team with this Name already exists.'       

        if errors:
            raise serializers.ValidationError(errors)

        return data