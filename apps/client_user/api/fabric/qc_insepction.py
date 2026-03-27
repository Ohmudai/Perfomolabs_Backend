from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from django.db import transaction

from core.services.api_response import api_response
from core.services.auth_service import AuthService

from apps.client_user.models.fabric.roll_inspection import RollInspection
from apps.client_user.serializers.fabric.roll_inspection_serializer import RollInspectionSerializer


class SaveRollInspection(APIView):

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):

        # 🔹 Auth check
        token, error = AuthService.get_bearer_token(request)

        if error:
            return error

        try:
            with transaction.atomic():

                data = request.data.copy()

                # 🔹 Add common fields (same like your system)
                data['created_by'] = token.get('user_id', 'admin')
                data['updated_by'] = token.get('user_id', 'admin')

                serializer = RollInspectionSerializer(data=data)

                if serializer.is_valid():
                    serializer.save()

                    return api_response(
                        'true',
                        'Saved successfully',
                        serializer.data,
                        ''
                    )

                return api_response(
                    'false',
                    'Validation error',
                    '',
                    serializer.errors
                )

        except Exception as e:
            return api_response(
                'false',
                'Exception occurred',
                '',
                str(e)
            )