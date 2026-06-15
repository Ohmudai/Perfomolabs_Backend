from marshal import version

from core.models.terms_and_conditions import TermsAndCondition
from core.serializers.terms_and_conditions_serializer import TermsAndConditionSerializer
from core.models.admin.admin_users import AdminUser
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import AccessToken
from django.utils import timezone

class TermsAndConditionAPI(APIView):
    authentication_classes = []
    permission_classes = []

    def get_admin_user(self, request):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None, Response({"error": "No token"}, status=401)

        token = auth_header.split(" ")[1]

        try:
            decoded = AccessToken(token)
        except Exception:
            return None, Response({"error": "Invalid token"}, status=401)

        user_id = decoded.get("user_id") or decoded.get("admin_user_id") or decoded.get("id")

        if not user_id:
            return None, Response({"error": "Invalid token"}, status=401)

        admin_user = AdminUser.objects.filter(admin_user_id=user_id).first() or AdminUser.objects.filter(id=user_id).first()

        if not admin_user:
            return None, Response({"error": "User not found"}, status=401)

        if not admin_user.is_super_admin:
            return None, Response({"error": "Forbidden"}, status=403)

        return admin_user, None

    def get(self, request,id=None):
        try:
            _,error_response = self.get_admin_user(request)
            if (error_response):
                return error_response
            queryset = TermsAndCondition.objects.filter(
                 deleted_at__isnull=True 
                ).order_by('-id')
            
            if id:
                queryset = queryset.filter(id=id)
                if not queryset:
                    return Response({"error": "Terms and conditions not found"}, status=404)
                serializer = TermsAndConditionSerializer(queryset,many=True)
                return Response(
                    {
                        "status": "success",
                        "data": serializer.data
                    }
        
                )
            serializer = TermsAndConditionSerializer(queryset,many=True)
            return Response(
                {
                    "status": "success",
                    "data": serializer.data
                }
        
            )
        except Exception as e:
            return Response({"error": str(e)}, status=500)
    
    def post(self, request):
        try:
            admin_user, error_response = self.get_admin_user(request)
            if (error_response):
                return error_response
            company_id = request.data.get("company")
            
            serializer = TermsAndConditionSerializer(data=request.data)
            if serializer.is_valid():
                 # Get latest terms for same company
                last_terms = TermsAndCondition.objects.filter(
                company_id=company_id,
                deleted_at__isnull=True
                 ).order_by('-version').first()
                # base_version = request.data.get("version")
                # version= base_version
                # count = 1
                was_modified = False
                # Check if version already exists for same company
                if last_terms:
                    base_version = last_terms.version +1
                else:
                    base_version = 1
                version= base_version
                while TermsAndCondition.objects.filter(
                     company_id=company_id,
                     version=version,
                    deleted_at__isnull=True
                    ).exists():

                        was_modified=True
            # Make previous terms inactive for same company
                TermsAndCondition.objects.filter(
                company_id=company_id,
                is_active=True,
                deleted_at__isnull=True
                 ).update(is_active=False)
            # Save new record
                serializer.save(
                created_by=admin_user,
                is_active=True,
                version=version
                )
                return Response(
                    {
                        "status": "success",
                        "was_modified": was_modified,
                        "data": serializer.data
                    },
                    status=201
                )
            return Response(serializer.errors, status=400)
        except Exception as e:
            return Response({"error": str(e)}, status=500)
    
    def put(self, request, id):
        try:
            admin_user, error_response = self.get_admin_user(request)
            if (error_response):
                return error_response
            was_modified = False
            
            terms = TermsAndCondition.objects.filter(id=id, deleted_at__isnull=True).first()
            if not terms:
                return Response({"error": "Terms and conditions not found"}, status=404)
            else:
                version=terms.version+1
                was_modified = True
            company_id = terms.company_id
            
            # base_version = request.data.get("version")
            # version= base_version
            # count = 1
            
                # Check if version already exists for same company
            # while TermsAndCondition.objects.filter(
            #          company_id=company_id,
            #          version=terms.version,
            #         deleted_at__isnull=True,
            #         is_active=True
            #         ).exists():
            #             version = f"{base_version}.{count}"
            #             count += 1
            #             version = terms.version + 1
            #             was_modified=True
        
            
            serializer = TermsAndConditionSerializer(terms, data=request.data, partial=True)
            if serializer.is_valid():
                was_modified=True
                serializer.save(updated_by=admin_user, version=version, updated_at=timezone.now())
                return Response(
                    {
                        "status": "success",
                        "was_modified": was_modified,
                        "data": serializer.data
                    }
                )
            return Response(serializer.errors, status=400)
        except Exception as e:
            return Response({"error": str(e)}, status=500)
    
    def delete(self, request):
        try:
            _, error_response = self.get_admin_user(request)
            if error_response:
                return error_response

            ids = request.data.get("ids", [])
            if not ids:
                return Response({"error": "No terms and conditions IDs provided"}, status=400)

            terms = TermsAndCondition.objects.filter(id__in=ids, deleted_at__isnull=True)
            terms_count = terms.count()
            if terms is None or terms_count == 0:
                return Response({"error": "No valid terms and conditions found to delete"}, status=404)
            terms.update(deleted_at = timezone.now(), is_active=False)

            return Response({"status": "success", "message": f"{terms_count} Terms and conditions deleted successfully"})
        except Exception as e:
            return Response({"status": "error", "message": str(e)}, status=500)
