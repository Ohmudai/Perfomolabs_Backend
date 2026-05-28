from rest_framework import serializers
from apps.client_user.models.planner.pl_plan_user_det import PlanUserDet

from django.db.models.expressions import RawSQL

from apps.client_user.serializers.planner.pl_instant_template import GetUserDataSerializer 
from apps.client_user.services.instant_task_service import  update_task_status, update_issue_entry_id


class UseTodoSerializer(serializers.ModelSerializer):
    
    
    style = serializers.CharField(source='plan_mas.cbr.style.name', read_only=True)
    buyer = serializers.CharField(source='plan_mas.cbr.buyer.name', read_only=True)
    activity_name = serializers.CharField(source='activity.name', read_only=True)
    assignee = serializers.CharField(source='user.first_name', read_only=True)
    scanner = serializers.CharField(source='eligible_user.first_name', read_only=True)
    # qr_id = serializers.CharField(source='id', read_only=True)

    cbr_no = serializers.SerializerMethodField()

    class Meta:
        model  = PlanUserDet
        fields = ['id', 'activity_behavior', 'activity_type', 'plan_st_date', 'plan_end_date', 'revise_plan_st_date', 'revise_plan_end_date', 'act_st_date', 'act_end_date', 'act_deviation', 'total_deviation', 'order_deviation', 'completed', 'reject_cnt', 'issue_entry_id', 'qty', 'status', 'order_status', 'created_time', 'updated_time', 'created_by', 'updated_by', 'activity_id', 'cbr_id', 'color_id', 'eligible_user_id', 'src_activity_id', 'tenant_id', 'user_id', 'plan_mas_id','style','cbr_no','activity_name','assignee','scanner','buyer'] 
        
    def get_cbr_no(self,obj) :

        return  f"{obj.plan_mas.cbr.style.name} /  {obj.cbr.cbr_no}"