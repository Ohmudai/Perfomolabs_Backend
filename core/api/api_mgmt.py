

from core.services.api_response  import api_response
from rest_framework.views import APIView
from rest_framework.response import Response
from core.models import Company
from rest_framework.exceptions import ParseError

from core.serializers.api_mgmt import  ApiSerializer, ApiListSerializer,ConnectionAuthSerializer, ApiParamsSerializer,JsonTestSerializer

from rest_framework.pagination import PageNumberPagination
from django.db.models import Q

import requests
import json
import jwt
from core.models.api_management import ConnectionAuthModel, ApiConfigModel,ApiParamConfigModel,ApiJsonUserConfig

from core.serializers.company_serializer import CompanySerializer

class getActiveCompanyList(APIView):

    def post(self, request):

        queryset = Company.objects.all()

        search = request.data.get('search')

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
            )

        total_count = queryset.count()

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(
            queryset,
            request
        )

        serializer = CompanySerializer(result_page,many=True)

        return api_response('false',total_count,'','',serializer.data,'',200)


class SaveConnectionAuth(APIView):

    def post(self, request):

        cmp_id = request.data.get('company_id')
        authdetails = request.data.get('authdetails', [])


        duplicates = []

        for row in authdetails:

            is_exists = ConnectionAuthModel.objects.filter(
                company_id=cmp_id,
                name=row.get('name'),
                auth_type=row.get('auth_type')
            ).exists()

            if is_exists:
                duplicates.append(row.get('name'))
                continue

            ConnectionAuthModel.objects.create(
                company_id=cmp_id,
                s_no=row.get('s_no'),
                name=row.get('name'),
                auth_type=row.get('auth_type')
            )

        return api_response(
            'true',
            0,
            'success',
            f'Saved Successfully. Duplicate Records: {", ".join(duplicates)}',
            [],
            200
        )
        
class getCompanyConnList(APIView):

    def post(self, request):

        company_id = request.data.get('company_id')

        queryset = ConnectionAuthModel.objects.filter(
            company_id=company_id
        )
        search = request.data.get('search')

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
            )

        total_count = queryset.count()

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(
            queryset,
            request
        )

        serializer = ConnectionAuthSerializer(result_page, many=True)

        auth_type_map = {
            'no_auth': 'No Auth',
            'api_key': 'API Key',
            'bearer_token': 'Bearer Token',
            'jwt_bearer': 'JWT Bearer',
            'basic_auth': 'Basic Auth'
        }

        for dt in serializer.data:
            dt['auth_det'] = dt['auth_type']
            dt['auth_type'] = auth_type_map.get(dt['auth_type'],dt['auth_type'])

        return api_response('false',queryset.count(), '','', serializer.data,'',200)
            
class DeleteConnection(APIView):

    def post(self, request, pk):

        deleted_count, _ = ConnectionAuthModel.objects.filter(id=pk).delete()

        if deleted_count:
            return api_response(
                toast='true',
                rowCount=1,
                msg_type='success',
                msg='Connection deleted successfully',
                data=[],
                errors='',
                http_status=200
            )

        return api_response(
            toast='true',
            rowCount=0,
            msg_type='error',
            msg='Record not found',
            data=[],
            errors='',
            http_status=404
        )

    
class SaveConnectionAuthDetails(APIView):

    def post(self, request):

        connection_id = request.data.get('connection_id')

        instance = ConnectionAuthModel.objects.filter(
            id=connection_id
        ).first()

        if not instance:
            return api_response(
                'true',
                0,
                'error',
                'Connection not found',
                [],
                404
            )

        serializer = ConnectionAuthSerializer(
            instance,
            data=request.data,
            partial=True
        )

        if not serializer.is_valid():
            return api_response(
                'true',
                0,
                'error',
                'Validation Error',
                serializer.errors,
                400
            )

        serializer.save()

        return api_response(
            'true',
            0,
            'success',
            'Updated Successfully',
            serializer.data,
            200
        )
    
class getAuthApiDet(APIView):

    def post(self, request):

        connection_id = request.data.get('connection_id')

        queryset = ConnectionAuthModel.objects.filter(
            id=connection_id
        )
        search = request.data.get('search')

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
            )

        total_count = queryset.count()

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(
            queryset,
            request
        )

        serializer = ConnectionAuthSerializer(result_page, many=True)

        auth_type_map = {
                'no_auth': 'No Auth',
                'api_key': 'API Key',
                'bearer_token': 'Bearer Token',
                'jwt_bearer': 'JWT Bearer',
                'basic_auth': 'Basic Auth'
        }

        for dt in serializer.data:
            dt['auth_det'] = dt['auth_type']
            dt['auth_type'] = auth_type_map.get(dt['auth_type'],dt['auth_type'])

        return api_response('false',queryset.count(), '','', serializer.data,'',200)
    
class getAuthDet(APIView):

    def get(self, request, pk):

        instance = ConnectionAuthModel.objects.get(pk=pk)

        serializer = ConnectionAuthSerializer(instance)

        return api_response('false',0,'','', serializer.data, 200)  
    
## santhosh end
    

class getApiList(APIView):

    def post(self, request):

        company_id = request.data.get('company_id')
        connection_id = request.data.get('connection_id')

        queryset = ApiConfigModel.objects.filter(
            company_id=company_id, connection_id = connection_id
        )
        search = request.data.get('search')

        if search:
            queryset = queryset.filter(
                Q(name__icontains=search)
            )

        paginator = PageNumberPagination()
        paginator.page_size = request.GET.get('page_size', 10)

        result_page = paginator.paginate_queryset(
            queryset,
            request
        )

        serializer = ApiListSerializer(result_page, many=True)

        return api_response('false',queryset.count(), '','', serializer.data,'',200)
    

class SaveApi(APIView) :
    
    def post(self, request) :     

        data = request.data

        obj_id = data.get('id')
        company_id = data.get('company_id')
        connection_id = data.get('connection_id')
        api_name = data.get('api_name')

        if obj_id : 

            PreCheck = ApiConfigModel.objects.filter(company_id = company_id, connection_id = connection_id).exclude(id=obj_id)

            if PreCheck :
                
                return api_response('true',0,'warning','API Already Exist', '', 200)

            else  :

                preDt = ApiConfigModel.objects.get(id=obj_id)
                
                if preDt : 
                    serializer = ApiSerializer(preDt, data=request.data)
                    if serializer.is_valid():
                        serializer.save()                
                        return api_response('true',0,'success','Updated', serializer.data, 200)  
                    else :                
                        return api_response('true',0,'error','Error ', serializer.errors, 500)  

        else : 
            preDt = ApiConfigModel.objects.filter(company_id = company_id, connection_id = connection_id, api_name = api_name)

            if preDt : 
                return api_response('true',0,'warning','API Already Exist', '', 200)
            else : 
                serializer = ApiSerializer(data=request.data)
                if serializer.is_valid():
                    serializer.save()                
                    return api_response('true',0,'success','Saved ', serializer.data, 200)  
                else :
                    return api_response('false','', 'error','Saved', '',serializer.errors, 500)  
            
class getApi(APIView):

    def get(self, request, pk):

        instance = ApiConfigModel.objects.get(pk=pk)

        serializer = ApiSerializer(instance)

        return api_response('false',0,'','', serializer.data, 200)  
    
class getApiParams(APIView):

    def get(self, request, api_id):

        instances = ApiParamConfigModel.objects.filter(api_id=api_id)

        serializer = ApiParamsSerializer(instances, many=True)        

        return api_response('false',0,'','', serializer.data, 200)      

class SaveParamConfig(APIView):

    def post(self, request):

        cmp_id = request.data.get('company_id')
        api_id = request.data.get('api_id')
        connection_id = request.data.get('connection_id')
        param_details = request.data.get('param_details', [])

        duplicates = []

        # Existing ids in DB
        existing_ids = list(ApiParamConfigModel.objects.filter(company_id=cmp_id,api_id=api_id,connection_id=connection_id).values_list('id', flat=True)
        )

        # Ids received from frontend
        received_ids = [
            row.get('id')
            for row in param_details
            if row.get('id')
        ]

        # Delete removed rows
        delete_ids = set(existing_ids) - set(received_ids)

        if delete_ids:
            ApiParamConfigModel.objects.filter(id__in=delete_ids).delete()

        for row in param_details:

            field_name = row.get('field_name')
            location = row.get('location')
            data_type = row.get('data_type')
            default_value = row.get('default_value')
            row_id = row.get('id')

            # Skip empty rows
            if not field_name:
                continue

            # Update existing record
            if row_id:

                duplicate_exists = ApiParamConfigModel.objects.filter(
                    company_id=cmp_id,
                    api_id=api_id,
                    connection_id=connection_id,
                    field_name=field_name,
                    data_type=data_type
                ).exclude(id=row_id).exists()

                if duplicate_exists:
                    duplicates.append(field_name)
                    continue

                ApiParamConfigModel.objects.filter(
                    id=row_id
                ).update(
                    field_name=field_name,
                    location=location,
                    data_type=data_type
                )

            # Create new record
            else:

                duplicate_exists = ApiParamConfigModel.objects.filter(
                    company_id=cmp_id,
                    api_id=api_id,
                    connection_id=connection_id,
                    field_name=field_name,
                    data_type=data_type
                ).exists()

                if duplicate_exists:
                    duplicates.append(field_name)
                    continue

                ApiParamConfigModel.objects.create(
                    company_id=cmp_id,
                    api_id=api_id,
                    connection_id=connection_id,
                    field_name=field_name,
                    location=location,
                    default_value = default_value,
                    data_type=data_type
                )

        message = "Saved Successfully"

        if duplicates:
            message += f". Duplicate Records: {', '.join(map(str, duplicates))}"

        return api_response(
            'true',
            0,
            'success',
            message,
            [],
            200
        )


class ExecuteAPI(APIView):

    

    def get(self, request, api_id):
        return self.execute_api(request, api_id)

    def post(self, request, api_id):
        return self.execute_api(request, api_id)
    
    
      
    def execute_api(self, request, api_id):

        print("RAW BODY:")
        print(request.body)

        print("CONTENT TYPE:")
        print(request.content_type)

        print("REQUEST DATA:")
        print(request.data)

        
        api = ApiConfigModel.objects.get(id=api_id)

        auth = ConnectionAuthModel.objects.get(id = api.connection_id)

        params = ApiParamConfigModel.objects.filter(api_id=api_id)

        url = f"{api.base_url}{api.endpoint}"

        headers = {}
        query_params = {}
        body = {}
        basic_auth = None
        # Authentication

        if auth.auth_type == "no_auth":
           pass

        elif auth.auth_type == "api_key":

            if auth.add_to == "header":
                headers[auth.key] = auth.value
            else:
                query_params[auth.key] = auth.value

        elif auth.auth_type == "bearer_token":

            headers["Authorization"] = (
                f"Bearer {auth.bearer_token}"
            )

        elif auth.auth_type == "basic_auth":

            basic_auth = (
                auth.username,
                auth.password
            )

        elif auth.auth_type == "jwt_bearer":

            token = jwt.encode(json.loads(auth.payload),auth.secret,algorithm=auth.algorithm)

            print("Generated Token:", token)


            headers["Authorization"] = (f"Bearer {token}")

        # Dynamic parameters
        # Dynamic parameters
        for p in params:

            # body[p.field_name] = p.field_name

            value = request.data.get(p.field_name)

            if value is None:
                value = p.default_value

            if p.location == "QUERY":
                query_params[p.field_name] = value

            elif p.location in ["BODY", "FORM_DATA"]:
                body[p.field_name] = value


        # API Call

        response = requests.request(
            method=api.http_method,
            url=url,
            headers=headers,
            params=query_params,
            json=body,
            auth=basic_auth
        )
        print("Auth Type:", auth.auth_type)
        print("URL:", url)
        print("Method:", api.http_method)
        print("Headers:", headers)
        print("Query Params:", query_params)
        print("Body:", body)
        print("Status:", response.status_code)
        print("Response:", response.text)
       

        try:
            data = response.json()
        except Exception:
            data = response.text

        print("Body:", json.dumps(body, indent=2))
        return Response({
            "status_code": response.status_code,
            "response": data
        })
    

class JWTTest(APIView):

    def get(self, request):

        print("Authorization Header:", request.headers.get("Authorization"))

        auth = request.headers.get("Authorization")

        if not auth:
            return Response({"error": "No token"}, status=401)

        token = auth.replace("Bearer ", "")

        try:
            data = jwt.decode(
                token,
                "mysecret123",
                algorithms=["HS256"]
            )

            return Response({
                "success": True,
                "payload": data
            })

        except Exception as e:
            return Response({
                "error": str(e)
            }, status=401)


class SaveApiDetInfoJson(APIView):

    def post(self, request):

        records = request.data

        if not isinstance(records, list):
            return api_response('false','','error','JSON should be an array','',400)

        expected_fields = {
            'id',
            'name',
            'company',
            'username',
            'email',
            'address',
            'zip',
            'state',
            'country',
            'phone',
            'photo'
        }

        validation_errors = []

        for row_no, row in enumerate(records, start=1):

            # Field Mapping Validation
            actual_fields = set(row.keys())

            missing = expected_fields - actual_fields
            extra = actual_fields - expected_fields

            if missing or extra:
                validation_errors.append({
                    'row': row_no,
                    'error': 'Field Mapping Mismatch',
                    'missing_fields': list(missing),
                    'extra_fields': list(extra)
                })

        if validation_errors:
            return api_response(
                'false',
                '',
                'error',
                'Field Mapping mismatch',
                validation_errors,
                400
            )

        serializer = JsonTestSerializer(
            data=records,
            many=True
        )

        if serializer.is_valid():

            serializer.save()

            return api_response(
                'true',
                0,
                'success',
                'Field Mapping Valid, Data Type Validation Passed, Records Ready For Insertion',
                serializer.data,
                200
            )

        return api_response(
            'false',
            '',
            'error',
            'Data Type Validation Failed',
            serializer.errors,
            400
        )