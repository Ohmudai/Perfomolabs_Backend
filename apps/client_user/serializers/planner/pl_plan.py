from rest_framework import serializers
from apps.client_user.models.planner.pl_plan_mas import (
    PlPlanEntryMas,
    PlPlanEntryDet,
    PlPlanResponsibilityDet,
)

from apps.client_user.serializers.planner.pl_plan_user_det import PlanUserDetSerializer

class PlPlanEntryDetSerializer(serializers.ModelSerializer):

    activity_name = serializers.CharField(
        source='activity.name',
        read_only=True
    )

    # Returns -1 for NULL (OrderSheet), actual id otherwise
    src_activity_id = serializers.SerializerMethodField()

    # Returns 'OrderSheet' for NULL, actual name otherwise
    src_activity_name = serializers.SerializerMethodField()

    class Meta:
        model  = PlPlanEntryDet
        fields = [
            'id',
            'plan_mas',
            'activity',
            'activity_name',
            'sequence',
            'src_activity',      # write FK (nullable)
            'src_activity_id',   # read → -1 or actual id
            'src_activity_name', # read → 'OrderSheet' or actual name
            'source_delay',
            'duration',
            'activity_st_date',
            'activity_end_date',
            'tenant',
            'created_time',
            'updated_time',
            'created_by',
            'updated_by',
        ]
        extra_kwargs = {
            'created_time':   {'required': False},
            'updated_time':   {'required': False},
            'created_by':     {'required': False},
            'updated_by':     {'required': False},
            'tenant':         {'required': False},
            'plan_mas':       {'required': False},
            'activity':       {'required': False},
            'src_activity':   {'required': False},  # nullable FK for write
            'sequence':       {'required': False},
            'source_delay':   {'required': False},
            'duration':       {'required': False},
        }

    def get_src_activity_id(self, obj):
        # NULL in DB → -1 for frontend (OrderSheet)
        return obj.src_activity_id if obj.src_activity_id is not None else -1

    def get_src_activity_name(self, obj):
        # NULL in DB → 'OrderSheet' for frontend
        return obj.src_activity.name if obj.src_activity is not None else 'OrderSheet'

    def create(self, validated_data):
        return PlPlanEntryDet.objects.create(**validated_data)

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

class PlPlanResponsibilityDetSerializer(serializers.ModelSerializer):

    class Meta:
        model  = PlPlanResponsibilityDet
        fields = [
            'id',
            'plan_mas',
            'responsible',
            'user',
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
            'plan_mas':     {'required': False},
        }

    def create(self, validated_data):
        return PlPlanResponsibilityDet.objects.create(**validated_data)

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class PlPlanEntryMasSerializer(serializers.ModelSerializer):

    template_name = serializers.CharField(
        source='template.name',
        read_only=True
    )

    cbr_id = serializers.IntegerField(
        source='cbr.id',
        read_only=True
    )

    details          = PlPlanEntryDetSerializer(many=True, read_only=True)
    responsibilities = PlPlanResponsibilityDetSerializer(many=True, read_only=True)

    class Meta:
        model  = PlPlanEntryMas
        fields = [
            'id',
            'cbr',
            'cbr_id',
            'template',
            'template_name',
            'ratio',
            'pre_production_duration',
            'production_duration',
            'total_duration',
            'plan_st_date',
            'plan_end_date',
            'pre_prod_cmplted',
            'details',
            'responsibilities',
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
            'template':                {'required': False},
            'cbr':                     {'required': False},
            'pre_production_duration': {'required': False},
            'production_duration':     {'required': False},
            'total_duration':          {'required': False},
            'pre_prod_cmplted':        {'required': False},
        }

    def create(self, validated_data):
        return PlPlanEntryMas.objects.create(**validated_data)

    def update(self, instance, validated_data):
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance
    


class TaskCompletionSerializer(serializers.ModelSerializer):

   
    buyer = serializers.CharField(source='cbr.buyer.name', read_only=True)
    ord_rec_date = serializers.CharField(source='cbr.ord_rec_date', read_only=True)
    ex_factory_date = serializers.CharField(source='cbr.ex_factory_date', read_only=True)
    style = serializers.CharField(source='cbr.style.name', read_only=True)
    merchant = serializers.CharField(source='cbr.merchant.name', read_only=True)
    mm_name = serializers.CharField(source='cbr.mm.name', read_only=True)
    currency = serializers.CharField(source='cbr.currency.name', read_only=True)
    price = serializers.CharField(source='cbr.price', read_only=True)
    order_qty = serializers.CharField(source='cbr.order_qty', read_only=True)
    cbr_no = serializers.CharField(source='cbr.cbr_no', read_only=True)
    buyer_style = serializers.CharField(source='cbr.buyer_style.name', read_only=True)
    act_list = PlanUserDetSerializer(many=True,source='user_details')

    act_list = serializers.SerializerMethodField()

 
    class Meta:
        model  = PlPlanEntryMas
        fields = [
           'id', 'ratio','buyer_style', 'pre_production_duration', 'production_duration', 'total_duration', 'plan_st_date', 'plan_end_date', 'pre_prod_cmplted', 'created_time', 'updated_time', 'created_by', 'updated_by', 'cbr_id', 'template_id', 'tenant_id','act_list',
            'buyer',
            'ord_rec_date',
            'ex_factory_date',
            'style',
            'merchant',
            'mm_name',
            'currency',
            'price',
            'order_qty',
            'cbr_no',
        ] 


    def get_act_list(self, obj):
        print(obj)
        queryset = obj.user_details.filter(activity__type = 'pre_production').order_by('sequence')

        return PlanUserDetSerializer(queryset, many=True).data