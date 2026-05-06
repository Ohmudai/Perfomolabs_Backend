

from core.services.api_response  import api_response
from rest_framework.views import APIView

from apps.client_user.models.fabric.mes_fab_grn_mas import MesFabricGrnMas
from apps.client_user.models.fabric.roll_inspection_entry import RollInspectionEntryMas
from apps.client_user.models.fabric.mes_fab_grn_det import MesFabricGrnDet
from apps.client_user.serializers.fabric.mes_fab_grn_mas_serializer import MesFabricGrnMasSerializer
from apps.client_user.serializers.fabric.mes_fab_grn_det_serializer import MesFabricGrnDetSerializer
from django.db import transaction, connection
from apps.client_user.models.fabric.mes_rack_allocation import MesRackAllocation
from apps.client_user.serializers.fabric.mes_rack_allocation_serializer import MesRackAllocationSerializer
from apps.client_user.serializers.fabric.mes_fab_grn_list_serializer import MesFabricGrnListSerializer


from rest_framework.decorators import authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from core.models.auth.session_authentication import SessionAuthentication
from rest_framework.pagination import PageNumberPagination
import json
from django.db.models import Q, Count
from django.db.models import Count, Q, OuterRef, Subquery, Value, CharField
from django.db.models.functions import Coalesce


class getFabGrnListApi(APIView):
    def post(self, request):

        queryset = MesFabricGrnMas.objects.select_related(
            'style_id', 'party_id', 'fab_type_id',
            'fab_id', 'fab_color_id', 'uom_id', 'mill_id'
        ).order_by('id')

        postdata = request.data

        # Search
        if postdata.get('search'):
            queryset = queryset.filter(
                Q(grn_no__icontains=postdata.get('search'))
            )

        # Subquery to get final_status
        qc_status_subquery = RollInspectionEntryMas.objects.filter(
            fab_grn_id=OuterRef('id')
        ).values('final_status')[:1]

        # Annotate qc_status
        queryset = queryset.annotate(
            roll_count=Count('roll_list'),
            qc_status=Coalesce(
                Subquery(qc_status_subquery, output_field=CharField()),
                Value('not done')
            )
        )

        # Pagination
        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(queryset, request)

        serializer = MesFabricGrnListSerializer(result_page, many=True)

        return api_response(
            'false',
            queryset.count(),
            '',
            '',
            serializer.data,
            '',
            200
        )



class getGrnDetails(APIView) :
  
    @authentication_classes([SessionAuthentication])
    @permission_classes([IsAuthenticated])

    def get(self, request,fab_grn_id):
        
        # gets po information from po table
        
        data = MesFabricGrnMas.objects.filter(pk=fab_grn_id).first()    

        if data:

            s_grn_data = MesFabricGrnMasSerializer(data)

            return_data = s_grn_data.data

            return_data['le'] = len(return_data['roll_list'])

            roll_count = len(return_data['roll_list'])

            if roll_count < return_data['no_of_rolls']:

                for i in range(return_data['no_of_rolls'] - roll_count):
                    return_data['roll_list'].append({
                        "roll_no": str( roll_count + i + 1),
                    })

            
            return api_response('false','', 'success','', return_data,'',200)
        
        else:
           
            return api_response('false','', 'warning','', {},'',200)
        
       

class updateGrnDetails(APIView) :
    
    def post(self, request) :     

        data = request.data

        if isinstance(data, dict) or hasattr(data, 'get'):
            json_string = data.get('value') 

            if isinstance(json_string, list):
                json_string = json_string[0]

            ndata = json.loads(json_string)

            if ndata.get('id'):
                
                grn_id = ndata['id']
                instance = MesFabricGrnMas.objects.get(id=grn_id)
                serializer = MesFabricGrnMasSerializer(instance, data=ndata)

            else :      
                serializer = MesFabricGrnMasSerializer(data=ndata)

            if serializer.is_valid():

                serializer.save()        
                return api_response('false','', 'success','',{ 'grn_id' : serializer.data['id']},'',200)
            
            else :                
                return api_response('false','', 'error','', serializer.errors,'',500)  
        else :            
            return api_response('false','', 'error','','Invalid Data','',500)

class getGrnRolls(APIView) :

    def get(self, request, grn_id) :
        
        RawData = MesFabricGrnDet.objects.select_related(      'grn',
        'grn__style_id',
        'grn__party_id',
        'grn__fab_type_id',
        'grn__fab_id',
        'grn__fab_color_id',
        'grn__uom_id',
        'grn__mill_id').filter(grn_id=grn_id)
        
        serializer = MesFabricGrnDetSerializer(RawData, many=True)
        
        return api_response('false','', 'success','', serializer.data,'',200)



import json
from django.db import transaction, connection
from rest_framework.views import APIView

class saveRackAllocation(APIView):

    def post(self, request):

        data = request.data

        if isinstance(data, dict) or hasattr(data, 'get'):

            json_string = data.get('value')

            if isinstance(json_string, list):
                json_string = json_string[0]

            ndata = json.loads(json_string)

            # Get GRN ID
            grn_id = ndata.get('RollInwardFormData', {}).get('id')

            try:
                with transaction.atomic():

                    for group in ndata.get('allocations', []):

                        rack_id = group.get('rack_id')
                        roll_ids = group.get('roll_ids', [])
                        allotted = group.get('allotted', 0)  # weight from frontend

                        with connection.cursor() as cursor:

                            # Get current allotted and capacity
                            cursor.execute("""
                                SELECT allotted, capacity
                                FROM mes_rack_line_details
                                WHERE id = %s
                            """, [rack_id])

                            row = cursor.fetchone()

                            if not row:
                                return api_response('false','','error','','Invalid Rack','',500)

                            current_allotted = row[0] or 0
                            capacity = row[1]

                            # Optional validation (110% rule if needed)
                            max_allowed = capacity * 1.1

                            if current_allotted + allotted > max_allowed:
                                return api_response(
                                    'false','','error','',
                                    f'Rack {rack_id} capacity exceeded',
                                    '',500
                                )

                        # Save allocations (avoid duplicates)
                        for roll_id in roll_ids:

                            if MesRackAllocation.objects.filter(roll_id=roll_id).exists():
                                continue

                            MesRackAllocation.objects.create(
                                rack_id=rack_id,
                                roll_id=roll_id
                            )

                        # Update allotted and balance correctly
                        with connection.cursor() as cursor:

                            new_allotted = current_allotted + allotted
                            balance = capacity - new_allotted

                            cursor.execute("""
                                UPDATE mes_rack_line_details
                                SET 
                                    allotted = %s,
                                    balance = %s
                                WHERE id = %s
                            """, [new_allotted, balance, rack_id])

                    # Update GRN table
                    if grn_id:
                        MesFabricGrnMas.objects.filter(id=grn_id).update(
                            rack_allocation=1
                        )

                return api_response(
                    'false','',
                    'success','',
                    'Allocation Saved Successfully',
                    {'grn_id': grn_id},
                    200
                )

            except Exception as e:
                return api_response(
                    'false','',
                    'error','',
                    str(e),
                    '',
                    500
                )

        else:
            return api_response(
                'false','',
                'error','',
                'Invalid Data',
                '',
                500
            )
    
class CreateGrn(APIView) :
    
    def post(self, request) :     

        postdata = request.data

        if postdata.get('id'):
            
            instance = MesFabricGrnMas.objects.get(id=postdata.get('id'))
            serializer = MesFabricGrnMasSerializer(instance, data=postdata)

        else :      
            serializer = MesFabricGrnMasSerializer(data=postdata)

        if serializer.is_valid():
            serializer.save()        
            return api_response('false','', 'success','','GRN Saved','',200)
        
        else :                
            return api_response('false','', 'error','', serializer.errors,'',500)  
        

class getGrn(APIView) :

    def get(self, request, grn_id) :
        
        obj = MesFabricGrnMas.objects.prefetch_related('roll_list').get(id=grn_id)
        
        serializer = MesFabricGrnMasSerializer(obj)
        
        return api_response('false','', 'success','', serializer.data,'',200)

class GetRollDetailByQR(APIView):

    def get(self, request, pk):

        try:
            obj = MesFabricGrnDet.objects.select_related(
                'grn',
                'grn__fab_id',
                'grn__fab_color_id'
            ).get(id=pk)

            # Check if already allocated
            already_allocated = MesRackAllocation.objects.filter(roll_id=obj.id).exists()

            if already_allocated:
                return api_response('false', '', 'error', '', 'Roll already allocated to a rack', '', 400)

            data = {
                "id":        obj.id,
                "roll_no":   obj.roll_no,
                "roll_wt":   float(obj.roll_wt),
                "grn_id":    obj.grn_id,
                "than_no":   obj.than_no,
                "fab_name":  obj.grn.fab_id.name       if obj.grn and obj.grn.fab_id       else '',
                "fab_color": obj.grn.fab_color_id.name if obj.grn and obj.grn.fab_color_id else '',
            }

            return api_response('true', 0, 'success', '', data, '', 200)

        except MesFabricGrnDet.DoesNotExist:
            return api_response('false', '', 'error', '', 'Roll not found', '', 404)

        except Exception as e:
            return api_response('false', '', 'error', '', str(e), '', 500)
        

