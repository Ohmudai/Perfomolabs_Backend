from rest_framework import serializers
from apps.client_user.models.planner.pl_plan_user_det import PlanUserDet


class PlanUserDetSerializer(serializers.ModelSerializer):

    activity_name = serializers.CharField(
        source='activity.name',
        read_only=True
    )

    cbr_id = serializers.IntegerField(
        source='cbr.id',
        read_only=True
    )

    # Returns -1 for NULL (OrderSheet), actual id otherwise
    src_activity_id = serializers.SerializerMethodField()

    # Returns 'OrderSheet' for NULL, actual name otherwise
    src_activity_name = serializers.SerializerMethodField()

    class Meta:
        model  = PlanUserDet
        fields = [
            'id',
            'plan_mas',
            'cbr',
            'cbr_id',
            'user',
            'eligible_user',
            'activity',
            'activity_name',
            'src_activity',
            'src_activity_id',
            'src_activity_name',
            'color',
            'activity_behavior',
            'activity_type',
            'plan_st_date',
            'plan_end_date',
            'revise_plan_st_date',
            'revise_plan_end_date',
            'act_st_date',
            'act_end_date',
            'act_deviation',
            'total_deviation',
            'order_deviation',
            'completed',
            'reject_cnt',
            'issue_entry_id',
            'qty',
            'status',
            'order_status',
            'tenant',
            'created_time',
            'updated_time',
            'created_by',
            'updated_by',
        ]
        extra_kwargs = {
            'created_time':        {'required': False},
            'updated_time':        {'required': False},
            'created_by':          {'required': False},
            'updated_by':          {'required': False},
            'tenant':              {'required': False},
            'plan_mas':            {'required': False},
            'cbr':                 {'required': False},
            'user':                {'required': False},
            'eligible_user':       {'required': False},
            'activity':            {'required': False},
            'src_activity':        {'required': False},
            'color':               {'required': False},
            'activity_behavior':   {'required': False},
            'activity_type':       {'required': False},
            'revise_plan_st_date': {'required': False},
            'revise_plan_end_date':{'required': False},
            'act_st_date':         {'required': False},
            'act_end_date':        {'required': False},
            'act_deviation':       {'required': False},
            'total_deviation':     {'required': False},
            'order_deviation':     {'required': False},
            'completed':           {'required': False},
            'reject_cnt':          {'required': False},
            'issue_entry_id':      {'required': False},
            'qty':                 {'required': False},
            'status':              {'required': False},
            'order_status':        {'required': False},
        }

    def get_src_activity_id(self, obj):
        # NULL in DB → -1 for frontend (OrderSheet)
        return obj.src_activity_id if obj.src_activity_id is not None else -1

    def get_src_activity_name(self, obj):
        # NULL in DB → 'OrderSheet' for frontend
        return obj.src_activity.name if obj.src_activity is not None else 'OrderSheet'

    def create(self, validated_data):
        return PlanUserDet.objects.create(**validated_data)

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance