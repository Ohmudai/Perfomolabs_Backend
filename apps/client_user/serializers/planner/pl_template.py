from rest_framework import serializers
from apps.client_user.models.planner.pl_template_mas import PlTemplateMas, PlTemplateActivity


class PlTemplateActivitySerializer(serializers.ModelSerializer):

    activity_name = serializers.CharField(
        source='activity.name',
        read_only=True
    )

    src_activity_name = serializers.SerializerMethodField()

    # Returns -1 for NULL (OrderSheet), actual id otherwise
    src_activity_id = serializers.SerializerMethodField()

    class Meta:
        model  = PlTemplateActivity
        fields = [
            'id',
            'template_mas',
            'activity',
            'activity_name',
            'duration',
            'no_of_pcs',
            'src_activity',
            'src_activity_id',
            'src_activity_name',
            'sub_srcs',
            'source_delay',
            'sequence',
            'session_id',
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
            'src_activity': {'required': False},
            'session_id':   {'required': False},
            'duration':     {'required': False},
            'no_of_pcs':    {'required': False},
            'sub_srcs':     {'required': False},
            'source_delay': {'required': False},
        }

    def get_src_activity_id(self, obj):
        # NULL in DB → -1 for frontend (OrderSheet)
        return obj.src_activity_id if obj.src_activity_id is not None else -1

    def get_src_activity_name(self, obj):
        # NULL in DB → 'OrderSheet' for frontend
        return obj.src_activity.name if obj.src_activity is not None else 'OrderSheet'

    def create(self, validated_data):
        activity = PlTemplateActivity.objects.create(**validated_data)
        return activity

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class PlTemplateMasSerializer(serializers.ModelSerializer):

    buyer_name = serializers.CharField(
        source='buyer.name',
        read_only=True
    )

    buyer_id = serializers.IntegerField(
        source='buyer.id',
        read_only=True
    )

    activities = PlTemplateActivitySerializer(many=True, read_only=True)

    class Meta:
        model  = PlTemplateMas
        fields = [
            'id',
            'name',
            'buyer',
            'buyer_id',
            'buyer_name',
            'pre_production_duration',
            'production_duration',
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
            'buyer':                   {'required': False},
            'pre_production_duration': {'required': False},
            'production_duration':     {'required': False},
            'buyer':     {'required': False},
        }

    def create(self, validated_data):
        template = PlTemplateMas.objects.create(**validated_data)
        return template

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance