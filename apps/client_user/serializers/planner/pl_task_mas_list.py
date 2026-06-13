from rest_framework import serializers
from apps.client_user.models.planner.pl_plan_mas import PlPlanEntryMas



class TaskMasListSerializer(serializers.ModelSerializer):
    
    buyer_style_no = serializers.CharField(source='cbr.style.name', read_only=True)
    style_type = serializers.CharField(source='cbr.style_type', read_only=True)
    ord_rec_date = serializers.CharField(source='cbr.ord_rec_date', read_only=True)
    ex_factory_date = serializers.CharField(source='cbr.ex_factory_date', read_only=True)
    month = serializers.CharField(source='cbr.month', read_only=True)
    order_qty = serializers.CharField(source='cbr.order_qty', read_only=True)
    approx_sam = serializers.CharField(source='cbr.approx_sam', read_only=True)
    buyer = serializers.CharField(source='cbr.buyer.name', read_only=True)
    marketing_manager = serializers.CharField(source='cbr.mm.name', read_only=True)
    merchant = serializers.CharField(source='cbr.merchant.name', read_only=True)
    merchant = serializers.CharField(source='cbr.merchant.name', read_only=True)
    unit = serializers.CharField(source='cbr.cmp.name', read_only=True)
    buyer_name = serializers.CharField(source='cbr.buyer.name', read_only=True)
    price = serializers.CharField(source='cbr.price', read_only=True)

    
    cbr_no = serializers.SerializerMethodField(read_only=True)
 
    class Meta:
        model  = PlPlanEntryMas
        fields = [
           'id', 'ratio', 'pre_production_duration', 'production_duration', 'total_duration', 'plan_st_date', 'plan_end_date', 'pre_prod_cmplted', 'created_time', 'updated_time', 'created_by', 'updated_by', 'cbr_id', 'tenant_id', 'template_id', 'cbr_no','buyer_style_no','buyer','marketing_manager','merchant','style_type','ord_rec_date','month','approx_sam','order_qty','unit','buyer_name','price','ex_factory_date'
        ] 


    def get_cbr_no(self, obj):

        return  f"{obj.cbr.style.name} /  {obj.cbr.cbr_no}"