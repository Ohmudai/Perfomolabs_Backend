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
from core.mixins.user_mixin import UserMixin


class getFabGrnListApi(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        queryset = MesFabricGrnMas.objects.select_related(
            'style_id',
            'party_id',
            'fab_type_id',
            'fab_id',
            'fab_color_id',
            'uom_id',
            'mill_id'
        ).filter(
            tenant_id=tenant_id
        ).order_by('id')

        postdata = request.data

        if postdata.get('search'):

            queryset = queryset.filter(
                Q(
                    grn_no__icontains=postdata.get('search')
                )
            )

        qc_status_subquery = RollInspectionEntryMas.objects.filter(
            fab_grn_id=OuterRef('id'),
            tenant_id=tenant_id
        ).values('final_status')[:1]

        queryset = queryset.annotate(
            roll_count=Count('roll_list'),
            qc_status=Coalesce(
                Subquery(
                    qc_status_subquery,
                    output_field=CharField()
                ),
                Value('not done')
            )
        )

        paginator = PageNumberPagination()

        paginator.page_size = request.GET.get(
            'page_size',
            10
        )

        result_page = paginator.paginate_queryset(
            queryset,
            request
        )

        serializer = MesFabricGrnListSerializer(
            result_page,
            many=True
        )

        return api_response(
            'false',
            queryset.count(),
            '',
            '',
            serializer.data,
            '',
            200
        )


class getGrnDetails(APIView, UserMixin):

    @authentication_classes([SessionAuthentication])
    @permission_classes([IsAuthenticated])

    def get(self, request, fab_grn_id):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        data = MesFabricGrnMas.objects.filter(
            pk=fab_grn_id,
            tenant_id=tenant_id
        ).first()

        if data:

            s_grn_data = MesFabricGrnMasSerializer(data)

            return_data = s_grn_data.data

            return_data['le'] = len(
                return_data['roll_list']
            )

            roll_count = len(
                return_data['roll_list']
            )

            if roll_count < return_data['no_of_rolls']:

                for i in range(
                    return_data['no_of_rolls'] - roll_count
                ):

                    return_data['roll_list'].append({
                        "roll_no": str(
                            roll_count + i + 1
                        ),
                    })

            return api_response(
                'false',
                '',
                'success',
                '',
                return_data,
                '',
                200
            )

        else:

            return api_response(
                'false',
                '',
                'warning',
                '',
                {},
                '',
                200
            )


class updateGrnDetails(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        data = request.data

        if isinstance(data, dict) or hasattr(data, 'get'):

            json_string = data.get('value')

            if isinstance(json_string, list):
                json_string = json_string[0]

            ndata = json.loads(json_string)

            ndata['tenant_id'] = tenant_id

            if ndata.get('id'):

                grn_id = ndata['id']

                instance = MesFabricGrnMas.objects.get(
                    id=grn_id,
                    tenant_id=tenant_id
                )

                serializer = MesFabricGrnMasSerializer(
                    instance,
                    data=ndata
                )

            else:

                serializer = MesFabricGrnMasSerializer(
                    data=ndata
                )

            if serializer.is_valid():

                serializer.save(
                    tenant_id=tenant_id
                )

                return api_response(
                    'false',
                    '',
                    'success',
                    '',
                    {
                        'grn_id': serializer.data['id']
                    },
                    '',
                    200
                )

            else:

                return api_response(
                    'false',
                    '',
                    'error',
                    '',
                    serializer.errors,
                    '',
                    500
                )

        else:

            return api_response(
                'false',
                '',
                'error',
                '',
                'Invalid Data',
                '',
                500
            )


class getGrnRolls(APIView, UserMixin):

    def get(self, request, grn_id):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        RawData = MesFabricGrnDet.objects.select_related(
            'grn',
            'grn__style_id',
            'grn__party_id',
            'grn__fab_type_id',
            'grn__fab_id',
            'grn__fab_color_id',
            'grn__uom_id',
            'grn__mill_id'
        ).filter(
            grn_id=grn_id,
            tenant_id=tenant_id
        )

        serializer = MesFabricGrnDetSerializer(
            RawData,
            many=True
        )

        return api_response(
            'false',
            '',
            'success',
            '',
            serializer.data,
            '',
            200
        )


import json
from django.db import transaction, connection
from rest_framework.views import APIView


class saveRackAllocation(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        data = request.data

        if isinstance(data, dict) or hasattr(data, 'get'):

            json_string = data.get('value')

            if isinstance(json_string, list):
                json_string = json_string[0]

            ndata = json.loads(json_string)

            grn_id = ndata.get(
                'RollInwardFormData',
                {}
            ).get('id')

            try:

                with transaction.atomic():

                    for group in ndata.get(
                        'allocations',
                        []
                    ):

                        rack_id = group.get('rack_id')

                        roll_ids = group.get(
                            'roll_ids',
                            []
                        )

                        allotted = group.get(
                            'allotted',
                            0
                        )

                        with connection.cursor() as cursor:

                            cursor.execute("""
                                SELECT allotted, capacity
                                FROM mes_rack_line_details
                                WHERE id = %s
                                AND tenant_id = %s
                            """, [
                                rack_id,
                                tenant_id
                            ])

                            row = cursor.fetchone()

                            if not row:

                                return api_response(
                                    'false',
                                    '',
                                    'error',
                                    '',
                                    'Invalid Rack',
                                    '',
                                    500
                                )

                            current_allotted = row[0] or 0

                            capacity = row[1]

                            max_allowed = capacity * 1.1

                            if current_allotted + allotted > max_allowed:

                                return api_response(
                                    'false',
                                    '',
                                    'error',
                                    '',
                                    f'Rack {rack_id} capacity exceeded',
                                    '',
                                    500
                                )

                        for roll_id in roll_ids:

                            if MesRackAllocation.objects.filter(
                                roll_id=roll_id,
                                tenant_id=tenant_id
                            ).exists():

                                continue

                            MesRackAllocation.objects.create(
                                rack_id=rack_id,
                                roll_id=roll_id,
                                tenant_id=tenant_id
                            )

                        with connection.cursor() as cursor:

                            new_allotted = (
                                current_allotted + allotted
                            )

                            balance = (
                                capacity - new_allotted
                            )

                            cursor.execute("""
                                UPDATE mes_rack_line_details
                                SET 
                                    allotted = %s,
                                    balance = %s
                                WHERE id = %s
                                AND tenant_id = %s
                            """, [
                                new_allotted,
                                balance,
                                rack_id,
                                tenant_id
                            ])

                    if grn_id:

                        MesFabricGrnMas.objects.filter(
                            id=grn_id,
                            tenant_id=tenant_id
                        ).update(
                            rack_allocation=1
                        )

                return api_response(
                    'false',
                    '',
                    'success',
                    '',
                    'Allocation Saved Successfully',
                    {'grn_id': grn_id},
                    200
                )

            except Exception as e:

                return api_response(
                    'false',
                    '',
                    'error',
                    '',
                    str(e),
                    '',
                    500
                )

        else:

            return api_response(
                'false',
                '',
                'error',
                '',
                'Invalid Data',
                '',
                500
            )


class CreateGrn(APIView, UserMixin):

    def post(self, request):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        postdata = request.data

        postdata['tenant_id'] = tenant_id

        if postdata.get('id'):

            instance = MesFabricGrnMas.objects.get(
                id=postdata.get('id'),
                tenant_id=tenant_id
            )

            serializer = MesFabricGrnMasSerializer(
                instance,
                data=postdata
            )

        else:

            serializer = MesFabricGrnMasSerializer(
                data=postdata
            )

        if serializer.is_valid():

            serializer.save(
                tenant_id=tenant_id
            )

            return api_response(
                'false',
                '',
                'success',
                '',
                'GRN Saved',
                '',
                200
            )

        else:

            return api_response(
                'false',
                '',
                'error',
                '',
                serializer.errors,
                '',
                500
            )


class getGrn(APIView, UserMixin):

    def get(self, request, grn_id):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        obj = MesFabricGrnMas.objects.prefetch_related(
            'roll_list'
        ).get(
            id=grn_id,
            tenant_id=tenant_id
        )

        serializer = MesFabricGrnMasSerializer(obj)

        return api_response(
            'false',
            '',
            'success',
            '',
            serializer.data,
            '',
            200
        )


class GetRollDetailByQR(APIView, UserMixin):

    def get(self, request, pk):

        tenant_id, error = self.get_user_tenat_id(request)

        if error:
            return error

        try:

            obj = MesFabricGrnDet.objects.select_related(
                'grn',
                'grn__fab_id',
                'grn__fab_color_id'
            ).get(
                id=pk,
                tenant_id=tenant_id
            )

            already_allocated = MesRackAllocation.objects.filter(
                roll_id=obj.id,
                tenant_id=tenant_id
            ).exists()

            if already_allocated:

                return api_response(
                    'false',
                    '',
                    'error',
                    '',
                    'Roll already allocated to a rack',
                    '',
                    400
                )

            data = {
                "id": obj.id,
                "roll_no": obj.roll_no,
                "roll_wt": float(obj.roll_wt),
                "grn_id": obj.grn_id,
                "than_no": obj.than_no,
                "fab_name": obj.grn.fab_id.name
                if obj.grn and obj.grn.fab_id else '',
                "fab_color": obj.grn.fab_color_id.name
                if obj.grn and obj.grn.fab_color_id else '',
            }

            return api_response(
                'true',
                0,
                'success',
                '',
                data,
                '',
                200
            )

        except MesFabricGrnDet.DoesNotExist:

            return api_response(
                'false',
                '',
                'error',
                '',
                'Roll not found',
                '',
                404
            )

        except Exception as e:

            return api_response(
                'false',
                '',
                'error',
                '',
                str(e),
                '',
                500
            )