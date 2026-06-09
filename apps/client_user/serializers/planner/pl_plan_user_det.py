from rest_framework import serializers
from apps.client_user.models.planner.pl_plan_user_det import PlanUserDet
from apps.client_user.services.instant_task_service import  get_color_css


class PlanUserDetSerializer(serializers.ModelSerializer):

    activity_name = serializers.CharField(
        source='activity.name',
        read_only=True
    )

    cbr_id = serializers.IntegerField(
        source='cbr.id',
        read_only=True
    )

    user_name = serializers.CharField(
        source='user.username',
        read_only=True
    )

    eligible_user_name = serializers.CharField(
        source='eligible_user.username',
        read_only=True
    )

    status_css = serializers.SerializerMethodField()

    # Returns -1 for NULL (OrderSheet), actual id otherwise
    src_activity_id = serializers.SerializerMethodField()

    # Returns 'OrderSheet' for NULL, actual name otherwise
    src_activity_name = serializers.SerializerMethodField()
    qr_id = serializers.SerializerMethodField()

    class Meta:
        model  = PlanUserDet
        fields = [
            'qr_id',
            'user_name',
            'eligible_user_name',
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
            'status_css',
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
        

    def get_status_css(self,obj) :

        return get_color_css(obj.order_status)
    

    def get_qr_id(self,obj) : 

        if obj.activity_behavior == 'internal_receipt' :

            k = PlanUserDet.objects.filter(plan_mas_id = obj.plan_mas_id, issue_entry_id = obj.id, color_id = obj.color_id).first()

            if k and k.id:

                qr_id = f"{k.id}/normal"
            
            else : 
                qr_id = f"{obj.id}/normal"
        else :
            qr_id = f"{obj.id}/normal"		


        return qr_id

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