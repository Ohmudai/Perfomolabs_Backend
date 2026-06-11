from rest_framework import serializers
from apps.client_user.models.planner.pl_instant_task import PlInstantTaskMasModel
from apps.client_user.models.planner.pl_instant_task_det import PlInstantTaskDetModel
from apps.client_user.models.planner.pl_user_instant_det import PlUserInstantDetModel
from apps.client_user.models.planner.pl_user_config import PlUserConfigModel

from django.db.models.expressions import RawSQL

from apps.client_user.serializers.planner.pl_instant_template import GetUserDataSerializer 
from apps.client_user.services.instant_task_service import  update_task_status, update_issue_entry_id



class InstantTaskDetSerializer(serializers.ModelSerializer):
    
    
    task_name = serializers.CharField(source='activity.name',read_only=True)
    user_name = serializers.CharField(source='user.first_name',read_only=True)
    scan_by = serializers.CharField(source='eligible_user.first_name',read_only=True)
    
    
    responsible_users = serializers.SerializerMethodField(read_only=True)
    activity_behavior = serializers.CharField(required=False)
    activity_type = serializers.CharField(required=False)

    class Meta:
        model  = PlInstantTaskDetModel
        fields = ['id', 'created_time', 'updated_time', 'created_by', 'updated_by', 'activity', 'eligible_user', 'instant_mas_id', 'user', 'plan_end_date', 'plan_st_date','src_activity','step','tenant', 'task_name','responsible_users','user_name','scan_by','activity_behavior','activity_type']

        extra_kwargs = {
            'created_time': {'required': False},
            'updated_time': {'required': False},
            'created_by':   {'required': False},
            'updated_by':   {'required': False},
            'tenant':       {'required': False},
        }


    def get_responsible_users(self, obj):

        queryset = PlUserConfigModel.objects.annotate(
            found=RawSQL("FIND_IN_SET(%s, res_ids)", (obj.activity.responsible_id.id,))
        ).filter(found__gt=0)

        serializer = GetUserDataSerializer(queryset, many=True)


        return serializer.data

class InstantTaskMasSerializer(serializers.ModelSerializer):

    instant_list = InstantTaskDetSerializer(many=True,source='plinstanttaskdetmodel_set')

 
    class Meta:
        model  = PlInstantTaskMasModel
        fields = [
           'id', 'instant_no', 'assign_date', 'st_date', 'end_date', 'no_of_pcs', 'approved', 'completed', 'buyer_status', 'created_time', 'updated_time', 'created_by', 'updated_by', 'buyer','buyer_id', 'instant_style', 'team','assignee', 'template','instant_list','tenant','cmp'
        ]
        extra_kwargs = {
            'approved':            {'required': False},
            'buyer_status':            {'required': False},
            'completed':              {'required': False},
            'updated_by':              {'required': False},
            'updated_time':                  {'required': False},            
            'created_by':                  {'required': False},            
            'created_time':                  {'required': False},         
        }

    def create(self, validated_data):

        team = validated_data.get('team')

        print(team.approval_required)

        if team.approval_required == False :

            validated_data['approved'] =  '1'
        
        instant_list = validated_data.pop('plinstanttaskdetmodel_set',[])
        

        instant_mas = PlInstantTaskMasModel.objects.create(**validated_data)

        PlUserInstantDetModel.objects.filter(instant_mas=instant_mas).delete() 

        Task_ids = []

        for tk in instant_list :
            validated_data.pop('responsible_users ',[])
            
            activity_behavior = tk.pop('activity_behavior', None)
            activity_type = tk.pop('activity_type', None)



            PlInstantTaskDetModel.objects.create(instant_mas=instant_mas, **tk)

            if team.approval_required == False :


                tk['activity_behavior'] = activity_behavior
                tk['activity_type'] = activity_type
                obj = PlUserInstantDetModel.objects.create(instant_mas=instant_mas, **tk)
                
                update_task_status(obj.id)
                Task_ids.append(obj.id)

        for ti in Task_ids :
            update_issue_entry_id(ti)

        return instant_mas
    
    def update(self, instance, validated_data):
        
        team = validated_data.get('team')

        # Child data
        instant_list = validated_data.pop(
            'plinstanttaskdetmodel_set',
            []
        )

        # Update parent
        for key, value in validated_data.items():
            setattr(instance, key, value)

        instance.save()

        # Update/Create child rows
       
        PlUserInstantDetModel.objects.filter(instant_mas=instance).delete() 

        Task_ids = []

        for item in instant_list:
            
            activity_behavior = item.pop('activity_behavior', None)
            activity_type = item.pop('activity_type', None)


            item.pop('responsible_users', None)

            child_id = item.get('id')

            if child_id:

                try:
                    child = instance.plinstanttaskdetmodel_set.get(
                        id=child_id
                    )

                    for key, value in item.items():
                        setattr(child, key, value)

                    child.save()

                except PlInstantTaskDetModel.DoesNotExist:
                    pass

            else:
                PlInstantTaskDetModel.objects.create(
                    instant_mas=instance,
                    **item
                )


            if team.approval_required == False :
                
                item['activity_behavior'] = activity_behavior
                item['activity_type'] = activity_type

                obj = PlUserInstantDetModel.objects.create(
                instant_mas=instance,
                    **item
                )
                
                update_task_status(obj.id)                 
                Task_ids.append(obj.id)
        
        for ti in Task_ids :
            update_issue_entry_id(ti)
        
        return instance

class InstantTaskMasListSerializer(serializers.ModelSerializer):
    
    buyer_name = serializers.CharField(source='buyer.name', read_only=True)
    style_no = serializers.CharField(source='instant_style.name', read_only=True)
    team_name = serializers.CharField(source='team.name', read_only=True)
    template_name = serializers.CharField(source='template.name', read_only=True)
 
    class Meta:
        model  = PlInstantTaskMasModel
        fields = [
           'id', 'instant_no', 'assign_date', 'st_date', 'end_date', 'no_of_pcs', 'approved', 'completed', 'buyer_status', 'buyer', 'instant_style', 'team', 'template','buyer_name','style_no','team_name','template_name'
        ] 

class InstantTaskMasListAppSerializer(serializers.ModelSerializer):
    
    buyer_name = serializers.CharField(source='buyer.name', read_only=True)
    style_no = serializers.CharField(source='instant_style.name', read_only=True)
    team_name = serializers.CharField(source='team.name', read_only=True)
    template_name = serializers.CharField(source='template.name', read_only=True)

    
    instant_list = InstantTaskDetSerializer(many=True,source='plinstanttaskdetmodel_set')
 
    class Meta:
        model  = PlInstantTaskMasModel
        fields = [
           'id', 'instant_no', 'assign_date', 'st_date', 'end_date', 'no_of_pcs', 'approved', 'completed', 'buyer_status', 'buyer', 'instant_style', 'team', 'template','buyer_name','style_no','team_name','template_name','instant_list'
        ] 


class UserInstantTasksSerializer(serializers.ModelSerializer):
    
    
    buyer = serializers.CharField(source='instant_mas.buyer.name', read_only=True)
    style = serializers.CharField(source='instant_mas.instant_style.name', read_only=True)
    instant_no = serializers.CharField(source='instant_mas.instant_no', read_only=True)
    activity_name = serializers.CharField(source='activity.name', read_only=True)
    assignee = serializers.CharField(source='user.first_name', read_only=True)
    scanner = serializers.CharField(source='eligible_user.first_name', read_only=True)
    
    qr_id = serializers.SerializerMethodField()

    class Meta:
        model  = PlUserInstantDetModel
        fields = [
           'id', 'step', 'issue_entry_id', 'revised_id', 'qr_id', 'completed', 'reject_cnt', 'activity_behavior', 'activity_type', 'plan_st_date', 'plan_end_date', 'act_st_date', 'act_end_date', 'act_deviation', 'status', 'created_time', 'updated_time', 'created_by', 'updated_by', 'activity_id', 'eligible_user_id', 'instant_mas_id', 'src_activity_id', 'user_id','buyer','style','activity_name','assignee','scanner','instant_no'] 

    def get_qr_id(self,obj) : 
          
        qr_id = f"{obj.id}/instant"	

        return qr_id