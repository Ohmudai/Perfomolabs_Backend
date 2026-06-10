from rest_framework import serializers
from apps.client_user.models.planner.pl_instant_task import PlInstantTaskMasModel
from apps.client_user.models.planner.pl_user_instant_det import PlUserInstantDetModel
from apps.client_user.models.planner.pl_plan_user_det import PlanUserDet




class InstantUserTaskDetCmpSerializer(serializers.ModelSerializer):    
    
    task_name = serializers.CharField(source='activity.name',read_only=True)
    user_name = serializers.CharField(source='user.first_name',read_only=True)
    scan_by = serializers.CharField(source='eligible_user.first_name',read_only=True)

    
    qr_id = serializers.SerializerMethodField(read_only=True)
    

    class Meta:
        model  = PlUserInstantDetModel

        fields = ['id', 'step', 'issue_entry_id', 'revised_id', 'qr_id', 'completed', 'reject_cnt', 'activity_behavior', 'activity_type', 'plan_st_date', 'plan_end_date', 'act_st_date', 'act_end_date', 'act_deviation', 'status', 'created_time', 'updated_time', 'created_by', 'updated_by', 'activity_id', 'eligible_user_id', 'instant_mas_id', 'src_activity_id', 'user_id','tenant','task_name','user_name','scan_by']

        extra_kwargs = {
            'created_time': {'required': False},
            'updated_time': {'required': False},
            'created_by':   {'required': False},
            'updated_by':   {'required': False},
            'tenant':       {'required': False},
        }

    
    def get_qr_id(self, obj):

        return f"{obj.id}/instant"

class InstantTaskCmpSerializer(serializers.ModelSerializer):

   
    buyer_name = serializers.CharField(source='buyer.name', read_only=True)
    style_no = serializers.CharField(source='instant_style.name', read_only=True)
    team_name = serializers.CharField(source='team.name', read_only=True)
    template_name = serializers.CharField(source='template.name', read_only=True)
    
    instant_list = InstantUserTaskDetCmpSerializer(many=True,source='pluserinstantdetmodel_set')
 
    class Meta:
        model  = PlInstantTaskMasModel
        fields = [
           'id', 'instant_no', 'assign_date', 'st_date', 'end_date', 'no_of_pcs', 'approved', 'completed', 'buyer_status', 'buyer', 'instant_style', 'team','assignee', 'template','buyer_name','style_no','team_name','template_name','instant_list','tenant'
        ] 

class UserTaskDetSerializer(serializers.ModelSerializer):    
    
    activity_name = serializers.CharField(source='activity.name',read_only=True)
    activity_behavior = serializers.CharField(source='activity.activity_behavior',read_only=True)
    activity_approval = serializers.CharField(source='activity.approval',read_only=True)
    task_owner = serializers.CharField(source='user.first_name',read_only=True)
    scan_by = serializers.CharField(source='eligible_user.first_name',read_only=True)
    
    cbr_no = serializers.SerializerMethodField(read_only=True)
    activity_status = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model  = PlUserInstantDetModel

        fields = ['id', 'step', 'issue_entry_id', 'revised_id', 'qr_id', 'completed', 'reject_cnt', 'activity_behavior', 'activity_type', 'plan_st_date', 'plan_end_date', 'act_st_date', 'act_end_date', 'act_deviation', 'status', 'created_time', 'updated_time', 'created_by', 'updated_by', 'activity_id', 'eligible_user_id', 'instant_mas_id', 'src_activity_id', 'user_id','tenant','task_owner','activity_name','cbr_no','activity_approval','activity_status','scan_by']

        extra_kwargs = {
            'created_time': {'required': False},
            'updated_time': {'required': False},
            'created_by':   {'required': False},
            'updated_by':   {'required': False},
            'tenant':       {'required': False},
        }

    def get_cbr_no(self, obj):

        return f"Instant Task / Qty : {obj.instant_mas.no_of_pcs}"
    
    def get_activity_status(self, obj):

        return 'need_start' if obj.act_st_date == '0000-00-00' else 'need_finish'
    
class InstantTaskDetSerializer(serializers.ModelSerializer):

    instant_no = serializers.CharField(source='instant_mas.instant_no', read_only=True)
    no_of_pcs = serializers.CharField(source='instant_mas.no_of_pcs', read_only=True)
    cc_no = serializers.CharField(source='instant_mas.cc_no', read_only=True)
    buyer_status = serializers.CharField(source='instant_mas.buyer_status', read_only=True)
    buyer = serializers.CharField(source='instant_mas.buyer.name', read_only=True)
    instant_style = serializers.CharField(source='instant_mas.instant_style.name', read_only=True)
    activity_name = serializers.CharField(source='activity.name', read_only=True)
    activity_approval = serializers.CharField(source='activity.approval', read_only=True)
    cbr_no = serializers.SerializerMethodField(read_only=True)
    task_owner = serializers.CharField(source='user.first_name',read_only=True)
    scan_by = serializers.CharField(source='eligible_user.first_name',read_only=True)
 
    class Meta:
        model  = PlUserInstantDetModel
        fields = [
          'id', 'step', 'issue_entry_id', 'revised_id', 'qr_id', 'completed', 'reject_cnt', 'activity_behavior', 'activity_type', 'plan_st_date', 'plan_end_date', 'act_st_date', 'act_end_date', 'act_deviation', 'status', 'created_time', 'updated_time', 'created_by', 'updated_by', 'activity_id', 'eligible_user_id', 'instant_mas_id', 'src_activity_id', 'user_id', 'buyer','instant_style','instant_no','activity_name','no_of_pcs','cc_no','buyer_status','cbr_no','activity_approval','task_owner','scan_by'] 
        

    
    def get_cbr_no(self, obj):

        return f"Instant Task / Qty : {obj.instant_mas.no_of_pcs}"
    


class UserMainTaskDetSerializer(serializers.ModelSerializer):    
    
    activity_name = serializers.CharField(source='activity.name',read_only=True)
    activity_behavior = serializers.CharField(source='activity.activity_behavior',read_only=True)
    activity_approval = serializers.CharField(source='activity.approval',read_only=True)
    task_owner = serializers.CharField(source='user.first_name',read_only=True)
    scan_by = serializers.CharField(source='eligible_user.first_name',read_only=True)
    
    cbr_no = serializers.SerializerMethodField(read_only=True)
    activity_status = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model  = PlanUserDet

        fields = ['id', 'activity_behavior', 'activity_type', 'plan_st_date', 'plan_end_date', 'revise_plan_st_date', 'revise_plan_end_date', 'act_st_date', 'act_end_date', 'act_deviation', 'total_deviation', 'order_deviation', 'completed', 'reject_cnt', 'issue_entry_id', 'qty', 'status', 'order_status', 'created_time', 'updated_time', 'created_by', 'updated_by', 'activity_id', 'cbr_id', 'color_id', 'eligible_user_id', 'src_activity_id', 'tenant_id', 'user_id', 'plan_mas_id','activity_name','activity_behavior','activity_approval','task_owner','scan_by','cbr_no','activity_status']

        extra_kwargs = {
            'created_time': {'required': False},
            'updated_time': {'required': False},
            'created_by':   {'required': False},
            'updated_by':   {'required': False},
            'tenant':       {'required': False},
        }

    def get_cbr_no(self, obj):

        return  f"{obj.plan_mas.cbr.style.name} /  {obj.cbr.cbr_no}"
    
    def get_activity_status(self, obj):

        return 'need_start' if obj.act_st_date == None else 'need_finish'
    



