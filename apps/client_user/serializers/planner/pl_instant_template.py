from rest_framework import serializers
from apps.client_user.models.planner.pl_instant_template_mas import PlInstantTemplateMas, PlInstantTemplateActivity

class PlInstantTemplateActivitySerializer(serializers.ModelSerializer):

    activity_name = serializers.CharField(
        source='activity.name',
        read_only=True
    )

    src_activity_name = serializers.SerializerMethodField()

    # Returns -1 for NULL (OrderSheet), actual id otherwise
    src_activity_id = serializers.SerializerMethodField()

    class Meta:
        model  = PlInstantTemplateActivity
        fields = [
            'id',
            'template_mas',
            'activity',
            'activity_name',
            'duration',
            'sequence',
            'tenant',
            'created_time',
            'updated_time',
            'created_by',
            'updated_by',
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

    def get_src_activity_id(self, obj):
        # NULL in DB → -1 for frontend (OrderSheet)
        return obj.src_activity_id if obj.src_activity_id is not None else -1

    def get_src_activity_name(self, obj):
        # NULL in DB → 'OrderSheet' for frontend
        return obj.src_activity.name if obj.src_activity is not None else 'OrderSheet'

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