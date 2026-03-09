from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from rest_framework.parsers import JSONParser
from apps.client_user.models.Common.company import CompanyMas
from apps.client_user.serializers.common.company_serializer import CompanySerializer
from django.utils import timezone
import json


def parse_request_data(request):
    """
    Parse request data whether it's JSON or FormData
    """
    if request.content_type and 'application/json' in request.content_type:
        try:
            return json.loads(request.body)
        except:
            return {}
    else:
        # Handle FormData
        data = {}
        for key in request.POST:
            data[key] = request.POST[key]
        return data


@csrf_exempt
@require_http_methods(["GET", "POST"])
def company_list_create(request):
    """
    Handle GET (list all companies) and POST (create new company)
    """
    if request.method == 'GET':
        try:
            companies = CompanyMas.objects.all().order_by('-id')
            serializer = CompanySerializer(companies, many=True)
            return JsonResponse({
                'result': serializer.data,
                'status': True,
                'message': 'Companies fetched successfully'
            }, status=200)
        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e)
            }, status=400)
    
    elif request.method == 'POST':
        try:
            data = parse_request_data(request)
            serializer = CompanySerializer(data=data)
            
            if serializer.is_valid():
                # Set timestamps and default values
                company = serializer.save(
                    created_time=timezone.now(),
                    updated_time=timezone.now(),
                    created_by=data.get('created_by', 'admin'),
                    updated_by=data.get('updated_by', 'admin')
                )
                return JsonResponse({
                    'result': CompanySerializer(company).data,
                    'status': True,
                    'message': 'Company created successfully'
                }, status=201)
            else:
                # Format validation errors into clear messages
                error_messages = []
                for field, errors in serializer.errors.items():
                    for error in errors:
                        error_messages.append(str(error))
                
                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': ' | '.join(error_messages) if error_messages else 'Validation failed'
                }, status=400)
        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e)
            }, status=400)


@csrf_exempt
@require_http_methods(["GET", "PUT", "DELETE"])
def company_detail(request, pk):
    """
    Handle GET (retrieve), PUT (update), DELETE (delete) for a single company
    """
    try:
        company = CompanyMas.objects.get(pk=pk)
    except CompanyMas.DoesNotExist:
        return JsonResponse({
            'result': None,
            'status': False,
            'message': 'Company not found'
        }, status=404)
    
    if request.method == 'GET':
        serializer = CompanySerializer(company)
        return JsonResponse({
            'result': serializer.data,
            'status': True,
            'message': 'Company retrieved successfully'
        }, status=200)
    
    elif request.method == 'PUT':
        try:
            data = parse_request_data(request)
            serializer = CompanySerializer(company, data=data, partial=True)
            if serializer.is_valid():
                company = serializer.save(updated_time=timezone.now())
                return JsonResponse({
                    'result': CompanySerializer(company).data,
                    'status': True,
                    'message': 'Company updated successfully'
                }, status=200)
            else:
                return JsonResponse({
                    'result': None,
                    'status': False,
                    'message': str(serializer.errors)
                }, status=400)
        except Exception as e:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': str(e)
            }, status=400)
    
    elif request.method == 'DELETE':
        company.delete()
        return JsonResponse({
            'result': None,
            'status': True,
            'message': 'Company deleted successfully'
        }, status=200)

