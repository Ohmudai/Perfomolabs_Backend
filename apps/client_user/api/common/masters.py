from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from core.models.auth.session_authentication import SessionAuthentication
from rest_framework.response import Response
from rest_framework import status
from django.http import JsonResponse
from django.utils import timezone
import json

from apps.client_user.models.Common.company import CompanyMas
from apps.client_user.serializers.common.company_serializer import CompanySerializer


def parse_request_data(request):
    if request.content_type and 'application/json' in request.content_type:
        try:
            return json.loads(request.body)
        except:
            return {}
    else:
        data = {}
        for key in request.POST:
            data[key] = request.POST[key]
        return data


#  IMPORTANT: DRF decorators
@api_view(["GET", "POST"])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def company_list_create(request):

    if request.method == 'GET':
        companies = CompanyMas.objects.all().order_by('-id')
        serializer = CompanySerializer(companies, many=True)
        return JsonResponse({
            'result': serializer.data,
            'status': True,
            'message': 'Companies fetched successfully'
        }, status=200)

    elif request.method == 'POST':
        data = request.data
        serializer = CompanySerializer(data=data)

        if serializer.is_valid():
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

        return JsonResponse({
            'result': None,
            'status': False,
            'message': str(serializer.errors)
        }, status=400)


@api_view(["GET", "PUT", "DELETE"])
@authentication_classes([SessionAuthentication])
@permission_classes([IsAuthenticated])
def company_detail(request, pk):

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
        data = request.data
        serializer = CompanySerializer(company, data=data, partial=True)

        if serializer.is_valid():
            company = serializer.save(updated_time=timezone.now())
            return JsonResponse({
                'result': CompanySerializer(company).data,
                'status': True,
                'message': 'Company updated successfully'
            }, status=200)

        return JsonResponse({
            'result': None,
            'status': False,
            'message': str(serializer.errors)
        }, status=400)

    elif request.method == 'DELETE':
        company.delete()
        return JsonResponse({
            'result': None,
            'status': True,
            'message': 'Company deleted successfully'
        }, status=200)