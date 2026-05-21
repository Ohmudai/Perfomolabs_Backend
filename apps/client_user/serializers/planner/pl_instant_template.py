from rest_framework import serializers
from apps.client_user.models.planner.pl_instant_template_mas import PlInstantTemplateMas, PlInstantTemplateActivity
from apps.client_user.models.planner.pl_user_config import PlUserConfigModel
from apps.client_user.serializers.planner.pl_config import UserConfigSerializer
from django.db.models.expressions import RawSQL


class GetUserDataSerializer(serializers.ModelSerializer) : 

    name = serializers.SerializerMethodField()


    value = serializers.CharField(
        source='user.user_id',
        read_only=True
    )

    class Meta:
        model = PlUserConfigModel
        fields = ['name', 'value']

    def get_name(self, obj):
        first_name = obj.user.first_name or ""
        last_name = obj.user.last_name or ""

        return f"{first_name}    {last_name}".strip()

class PlInstantTemplateActivitySerializer(serializers.ModelSerializer):

    task_name = serializers.CharField(
        source='activity.name',
        read_only=True
    )

    activity_behavior = serializers.CharField(
        source='activity.activity_behavior',
        read_only=True
    )
    activity_type = serializers.CharField(
        source='activity.activity_type',
        read_only=True
    )

    responsible_id = serializers.CharField(
        source='activity.responsible_id.id',
        read_only=True
    )

    responsible_users = serializers.SerializerMethodField()

    
    class Meta:
        model  = PlInstantTemplateActivity
        fields = [
            'id',
            'template_mas',
            'activity',
            'task_name',
            'responsible_id',
            'duration',
            'sequence',
            'tenant',
            'created_time',
            'updated_time',
            'created_by',
            'updated_by',
            'responsible_users',
            'activity_behavior',
            'activity_type',
        ]
        extra_kwargs = {
            'created_time': {'required': False},
            'updated_time': {'required': False},
            'created_by':   {'required': False},
            'updated_by':   {'required': False},
            'tenant':       {'required': False},
            'template_mas': {'required': False},
            'activity':     {'required': False},
            'duration': {'required': False},
            'sequence': {'required': False},
        }


    def get_responsible_users(self, obj):

        queryset = PlUserConfigModel.objects.annotate(
            found=RawSQL("FIND_IN_SET(%s, res_ids)", (obj.activity.responsible_id.id,))
        ).filter(found__gt=0)

        serializer = GetUserDataSerializer(queryset, many=True)


        return serializer.data

    
    def create(self, validated_data):
        activity = PlInstantTemplateActivity.objects.create(**validated_data)
        return activity

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class PlInstantTemplateMasSerializer(serializers.ModelSerializer):

    activities = PlInstantTemplateActivitySerializer(many=True, read_only=True)

    class Meta:
        model  = PlInstantTemplateMas
        fields = [
            'id',
            'name',
            'status',
            'activities',
            'tenant',
            'created_time',
            'updated_time',
            'created_by',
            'updated_by',
        ]
        extra_kwargs = {
            'created_time':            {'required': False},
            'updated_time':            {'required': False},
            'created_by':              {'required': False},
            'updated_by':              {'required': False},
            'tenant':                  {'required': False},            
        }

    def create(self, validated_data):
        template = PlInstantTemplateMas.objects.create(**validated_data)
        return template

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance