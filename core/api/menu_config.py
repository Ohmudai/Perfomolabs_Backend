

from core.services.api_response  import api_response
from rest_framework.views import APIView

from apps.client_user.services.raw_query_service import RawQueryService

from core.models.menu_group import MenuGroupModel
from core.models.menu_sub_group import MenuSubGroupModel
from core.models.menu import MenuModel

from core.serializers.menu import MenuGroupSerializer, MenuSubGroupSerializer, MenuSerializer


from rest_framework.pagination import PageNumberPagination
from django.db.models import Q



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