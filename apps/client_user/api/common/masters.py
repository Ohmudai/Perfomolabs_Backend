from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.utils.decorators import method_decorator
from django.utils import timezone
import json

from apps.client_user.models.Common.company import CompanyMas
from apps.client_user.serializers.common.company_serializer import CompanySerializer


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
        data = {}
        for key in request.POST:
            data[key] = request.POST[key]
        return data


@method_decorator(csrf_exempt, name='dispatch')
class CompanyListCreateAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        """
        List all companies
        """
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

    def post(self, request):
        """
        Create new company
        """
        try:
            data = parse_request_data(request)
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

            else:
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


@method_decorator(csrf_exempt, name='dispatch')
class CompanyDetailAPI(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def get_object(self, pk):
        try:
            return CompanyMas.objects.get(pk=pk)
        except CompanyMas.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve company
        """
        company = self.get_object(pk)

        if not company:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Company not found'
            }, status=404)

        serializer = CompanySerializer(company)

        return JsonResponse({
            'result': serializer.data,
            'status': True,
            'message': 'Company retrieved successfully'
        }, status=200)

    def put(self, request, pk):
        """
        Update company
        """
        company = self.get_object(pk)

        if not company:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Company not found'
            }, status=404)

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

    def delete(self, request, pk):
        """
        Delete company
        """
        company = self.get_object(pk)

        if not company:
            return JsonResponse({
                'result': None,
                'status': False,
                'message': 'Company not found'
            }, status=404)

        company.delete()

        return JsonResponse({
            'result': None,
            'status': True,
            'message': 'Company deleted successfully'
        }, status=200)