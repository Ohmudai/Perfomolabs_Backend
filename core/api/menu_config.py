

from core.services.api_response  import api_response
from rest_framework.views import APIView

from apps.client_user.services.raw_query_service import RawQueryService

from core.models.menu_group import MenuGroupModel
from core.models.menu_sub_group import MenuSubGroupModel
from core.models.menu import MenuModel

from core.serializers.menu import MenuGroupSerializer, MenuSubGroupSerializer, MenuSerializer
from core.serializers.menu_config import MenuGroupSaveSerializer


from rest_framework.pagination import PageNumberPagination
from django.db.models import Q
import json



class SaveMenuGroup(APIView) :
    
    def post(self, request) :     

        data = request.data

        obj_id = data.get('id')
        unique_id = data.get('unique_id')


        if obj_id : 

            PreCheck = MenuGroupModel.objects.filter(unique_id = unique_id).exclude(id=obj_id)

            if PreCheck :
                
                return api_response('true',0,'warning','ID Already Exist', '', 200)

            else  :

                preDt = MenuGroupModel.objects.get(id=obj_id)
                
                if preDt : 
                    serializer = MenuGroupSerializer(preDt, data=request.data)
                    if serializer.is_valid():
                        serializer.save()                
                        return api_response('true',0,'success','Updated', serializer.data, 200)  
                    else :                
                        return api_response('true',0,'error','Error ', serializer.errors, 500)  

        else : 

            preDt = MenuGroupModel.objects.filter(unique_id = unique_id)

            if preDt : 
                return api_response('true',0,'warning','ID Already Exist', '', 200)
            else :        
                serializer = MenuGroupSerializer(data=request.data)
                if serializer.is_valid():
                    serializer.save()                
                    return api_response('true',0,'success','Saved ', serializer.data, 200)  
                else :
                    return api_response('false','', 'error','Saved', '',serializer.errors, 500)  
            

class getMenuGroupList(APIView):

    def post(self, request):        
        data = request.data  

        queryset = MenuGroupModel.objects.order_by('s_no')        

        search = data.get('search')

        if search:
            queryset = queryset.filter(Q(name__icontains=search))

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = MenuGroupSerializer(result_page, many=True)

        for dt in serializer.data :
            dt['status'] = 'Enabled' if dt['status'] == 1 else 'Disabled'

        return api_response('false',queryset.count(), '','', serializer.data,'',200)
    
class getMenuGroup(APIView):

    def get(self, request, pk):

        queryset = MenuGroupModel.objects.get(pk=pk)        

        serializer = MenuGroupSerializer(queryset)

        return api_response('false',0,'','', serializer.data, 200)  



class getMenuSubGroupList(APIView):

    def post(self, request):
        data = request.data  

        menu_group_id = data.get('menu_group_id')
        search = data.get('search')

        queryset = MenuSubGroupModel.objects.filter(menu_group_id = menu_group_id).order_by('s_no')     

        if search:
            queryset = queryset.filter(Q(name__icontains=search))

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = MenuSubGroupSerializer(result_page, many=True)

        for dt in serializer.data :
            dt['status'] = 'Enabled' if dt['status'] == 1 else 'Disabled'

        return api_response('false',queryset.count(), '','',serializer.data,'',200)
    


class SaveMenuSubGroup(APIView) :
    
    def post(self, request) :     

        data = request.data

        obj_id = data.get('id')
        unique_id = data.get('unique_id')


        if obj_id : 

            PreCheck = MenuSubGroupModel.objects.filter(unique_id = unique_id).exclude(id=obj_id)

            if PreCheck :
                
                return api_response('true',0,'warning','ID Already Exist', '', 200)

            else  :

                preDt = MenuSubGroupModel.objects.get(id=obj_id)
                
                if preDt : 
                    serializer = MenuSubGroupSerializer(preDt, data=request.data)
                    if serializer.is_valid():
                        serializer.save()                
                        return api_response('true',0,'success','Updated', serializer.data, 200)  
                    else :                
                        return api_response('true',0,'error','Error ', serializer.errors, 500)  

        else : 

                preDt = MenuSubGroupModel.objects.filter(unique_id = unique_id)

                if preDt : 
                    return api_response('true',0,'warning','ID Already Exist', '', 200)
                else : 
                    serializer = MenuSubGroupSerializer(data=request.data)
                    if serializer.is_valid():
                        serializer.save()                
                        return api_response('true',0,'success','Saved ', serializer.data, 200)  
                    else :
                        return api_response('false','', 'error','Saved', '',serializer.errors, 500)  
            

class getMenuSubGroup(APIView):

    def get(self, request, pk):

        instance = MenuSubGroupModel.objects.get(pk=pk)

        serializer = MenuSubGroupSerializer(instance)

        return api_response('false',0,'','', serializer.data, 200)  
    

class getMenuList(APIView):

    def post(self, request):
        data = request.data  

        menu_group_id = data.get('menu_group_id')
        menu_sub_group_id = data.get('menu_sub_group_id')
        search = data.get('search')


        queryset = MenuModel.objects.filter(menu_group_id = menu_group_id, menu_sub_group_id = menu_sub_group_id).order_by('s_no')        

        if search:
            queryset = queryset.filter(Q(name__icontains=search))

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = MenuSerializer(result_page, many=True)

        for dt in serializer.data :
            dt['status'] = 'Enabled' if dt['status'] == 1 else 'Disabled'

        return api_response('false',queryset.count(), '','',serializer.data,'',200)
    

class SaveMenu(APIView) :
    
    def post(self, request) :     

        data = request.data

        obj_id = data.get('id')
        unique_id = data.get('unique_id')

        if obj_id : 

            PreCheck = MenuModel.objects.filter(unique_id = unique_id).exclude(id=obj_id)

            if PreCheck :
                
                return api_response('true',0,'warning','ID Already Exist', '', 200)

            else  :

                preDt = MenuModel.objects.get(id=obj_id)
                
                if preDt : 
                    serializer = MenuSerializer(preDt, data=request.data)
                    if serializer.is_valid():
                        serializer.save()                
                        return api_response('true',0,'success','Updated', serializer.data, 200)  
                    else :                
                        return api_response('true',0,'error','Error ', serializer.errors, 500)  

        else : 
            preDt = MenuModel.objects.filter(unique_id = unique_id)

            if preDt : 
                return api_response('true',0,'warning','ID Already Exist', '', 200)
            else : 
                serializer = MenuSerializer(data=request.data)
                if serializer.is_valid():
                    serializer.save()                
                    return api_response('true',0,'success','Saved ', serializer.data, 200)  
                else :
                    return api_response('false','', 'error','Saved', '',serializer.errors, 500)  
            
class getMenu(APIView):

    def get(self, request, pk):

        instance = MenuModel.objects.get(pk=pk)

        serializer = MenuSerializer(instance)

        return api_response('false',0,'','', serializer.data, 200)  
    

class getMenuConfig(APIView):

    def post(self, request, role_id):

        return_data = {}

        GroupQ  = "select x.*, ifnull(y.id, '') as id from (select name, id as group_id, unique_id, s_no from core_menu_group where status = %s)x left join (select id, group_id from core_user_menu_group where role_id = %s)y on x.group_id = y.group_id group by group_id, unique_id, s_no, y.id;"
 
        return_data['group_list'] = list(RawQueryService.fetch_all(GroupQ, [1, role_id]))

        for group in return_data['group_list'] :
            
            group['checked'] = True if group['id'] != '' else False

            SubGroupQ = "select x.*, ifnull(y.id, '') as id,s_no from (select id as sub_group_id, unique_id, name , s_no from core_menu_sub_group where menu_group_id ='%s' order by s_no)x left join (select id, role_id, group_id, sub_group_id from core_user_menu_sub_group where role_id = %s and group_id =' %s')y on x.sub_group_id = y.sub_group_id group by sub_group_id,unique_id, name , s_no, y.id Order by s_no;"

            group['sub_group_list'] = list(RawQueryService.fetch_all(SubGroupQ, [group['group_id'], role_id, group['group_id']] ))

            for sgp in group['sub_group_list'] :
                
                sgp['checked'] = True if sgp['id'] != '' else False

                MenuQ = "select x.*, ifnull(y.id, '') as id , ifnull(y.add_rights, false) as add_rights, ifnull(y.edit_rights, false) as edit_rights, ifnull(y.delete_rights, false) as delete_rights, ifnull(y.view_rights, false) as view_rights, ifnull(y.homepage, false) as homepage from (select id as menu_id, menu_group_id, menu_sub_group_id, unique_id, name, url from core_menu where menu_group_id = '%s' and menu_sub_group_id = '%s')x left join (select id, role_id, group_id, sub_group_id, menu_id, add_rights, edit_rights, delete_rights, view_rights, homepage from core_user_menu where role_id  = %s and group_id = '%s' and sub_group_id  = '%s')y on x.menu_id = y.menu_id"

                sgp['menu_list'] = list(RawQueryService.fetch_all(MenuQ, [group['group_id'], sgp['sub_group_id'], role_id, group['group_id'], sgp['sub_group_id']] ))

                for menu in sgp['menu_list'] :
                    
                    menu['checked'] = True if menu['id'] != '' else False


        return api_response('false',0,'','', return_data, 200)  
    


class saveMenuConfig(APIView) :
    
    def post(self, request) :     

        data = request.data

        if isinstance(data, dict) or hasattr(data, 'get'):
            json_string = data.get('value') 

            if isinstance(json_string, list):
                json_string = json_string[0]

            ndata = json.loads(json_string)

            serializer = MenuGroupSaveSerializer(data=ndata)

            if serializer.is_valid():
                    serializer.save()        
                    return api_response('true', '', 'success','Plies updated', '' ,'',200)
                            
            else :                
                return api_response('false','', 'error','', serializer.errors,'',500)
            
