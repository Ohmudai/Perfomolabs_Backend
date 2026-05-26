from rest_framework.views import APIView
from rest_framework.response import Response

from core.models import TermsAndCondition
from core.models.user_terms_acceptance import UserTermsAcceptance
from core.models.user.users import User
from rest_framework_simplejwt.tokens import AccessToken

class TermsPopupCheckAPIView(APIView):
    def get_admin_user(self, request):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return None, Response({"error": "No token"}, status=401)

        token = auth_header.split(" ")[1]
       

        try:
            decoded = AccessToken(token)
            print("Decoded token:", decoded)  # Debugging line
        except Exception:
            return None, Response({"error": "Invalid token"}, status=401)

        user_id = decoded.get("user_id") or decoded.get("admin_user_id") or decoded.get("id")

        if not user_id:
            return None, Response({"error": "Invalid token"}, status=401)

        user = User.objects.filter(user_id=user_id).first() or User.objects.filter(id=user_id).first()
      

        if not user:
            return None, Response({"error": "User not found"}, status=401)


        return user, None
    # def get(self, request):

    #     try:
    #         user, error_response = self.get_admin_user(request)
    #         if error_response:
    #             return error_response

    #         # 1. Get user's company (adjust if your user-company relation is different)
    #         company_id = user.company_id
    #         print("User's company:", company_id)  # Debugging line

    #         # 2. Get latest active terms for that company
    #         latest_terms = TermsAndCondition.objects.filter(
    #             company=company_id,
    #             is_active=True,
    #             deleted_at__isnull=True
    #         ).first()

    #         if not latest_terms:
    #             Global_terms = TermsAndCondition.objects.filter(terms_type="GLOBAL", is_active=True, deleted_at__isnull=True).first()
    #             return Response({
    #                     "show_popup": True,
    #                     "terms": {
    #                         "id": Global_terms.id,
    #                         "title": Global_terms.title,
    #                         "content": Global_terms.content,
    #                         "version": Global_terms.version,
                        
    #                     }
    #                 })
    #         if not Global_terms:
    #                 return Response({"error": "No active terms found"}, status=404)
           
             

    #         # 3. Check if user already accepted latest terms
    #         already_accepted = UserTermsAcceptance.objects.filter(
    #             user=user,
    #             terms=latest_terms,
    #             version=latest_terms.version,
    #             company=company_id
    #         ).exists()
    #         already_accepted_global = UserTermsAcceptance.objects.filter(
    #             user=user,
    #             terms=Global_terms,
    #             version=Global_terms.version
    #         ).exists()

    #         # 4. Response logic
    #         if already_accepted:
    #             return Response({
    #                 "show_popup": False,
    #                 "version": latest_terms.version
    #             })
    #         if already_accepted_global:
    #             return Response({
    #                 "show_popup": False,
    #                 "version": Global_terms.version
    #             })

    #         return Response({
    #             "show_popup": True,
    #             "terms": {
    #                 "id": latest_terms.id,
    #                 "title": latest_terms.title,
    #                 "content": latest_terms.content,
    #                 "version": latest_terms.version,
                  
    #             }
    #         })

    #     except Exception as e:
    #         return Response({"error": str(e)}, status=500)
    def get(self, request):

        try:
            user, error_response = self.get_admin_user(request)
            if error_response:
                return error_response

            company_id = user.company_id

            # =========================
            # 1. GET COMPANY TERMS
            # =========================
            latest_terms = TermsAndCondition.objects.filter(
                company_id=company_id,
                is_active=True,
                deleted_at__isnull=True
            ).first()

            # =========================
            # 2. FALLBACK GLOBAL TERMS
            # =========================
            if not latest_terms:
                latest_terms = TermsAndCondition.objects.filter(
                    terms_type="GLOBAL",
                    company_id=None,
                    is_active=True,
                    deleted_at__isnull=True
                ).first()

            if not latest_terms:
                return Response({
                "show_popup": False,
                "updated_terms": False,
                "terms": None,
                "message": "No active terms available"
            }, status=200)
            
            existing_acceptance = UserTermsAcceptance.objects.filter(
                 user=user,
                company_id=None if latest_terms.terms_type == "GLOBAL" else company_id
                ).first()

            updated_terms = False

            if existing_acceptance:
                if existing_acceptance.version != latest_terms.version:
                    updated_terms = True

            # =========================
            # 3. CHECK ACCEPTANCE (UNIFIED)
            # =========================
            already_accepted = UserTermsAcceptance.objects.filter(
                user=user,
                terms=latest_terms,
                version=latest_terms.version,
                company_id=None if latest_terms.terms_type == "GLOBAL" else company_id
            ).exists()

            # =========================
            # 4. RESPONSE LOGIC
            # =========================
            if already_accepted:
                return Response({
                    "show_popup": False,
                    "version": latest_terms.version,
                    "updated_terms": False
                })

            return Response({
                "show_popup": True,
                "updated_terms": updated_terms,
                "terms": {
                    "id": latest_terms.id,
                    "title": latest_terms.title,
                    "content": latest_terms.content,
                    "version": latest_terms.version,
                    "type": latest_terms.terms_type
                }
            })

        except Exception as e:
            return Response({"error": str(e)}, status=500)
   
    def post(self, request):
        try:
            user, error_response = self.get_admin_user(request)
            if error_response:
                return error_response

            terms_id = request.data.get("terms_id")
            company_id = user.company_id

            if not terms_id:
                return Response({"error": "Terms ID is required"}, status=400)

            # ==========================
            # 1. COMPANY TERMS FIRST
            # ==========================
            terms = TermsAndCondition.objects.filter(
                id=terms_id,
                company_id=company_id,
                deleted_at__isnull=True
            ).first()

            # ==========================
            # 2. FALLBACK GLOBAL TERMS
            # ==========================
            if not terms:
                terms = TermsAndCondition.objects.filter(
                    id=terms_id,
                    terms_type="GLOBAL",
                    deleted_at__isnull=True
                ).first()

            if not terms:
                return Response({"error": "Terms not found"}, status=404)

            # ==========================
            # 3. CHECK EXISTING RECORD (UNIFIED)
            # ==========================
            existing_record = UserTermsAcceptance.objects.filter(
                user=user,
                terms=terms
            ).first()

            # ==========================
            # 4. CREATE NEW IF NOT EXISTS
            # ==========================
            if not existing_record:
                UserTermsAcceptance.objects.create(
                    user=user,
                    terms=terms,
                    company_id=None if terms.terms_type == "GLOBAL" else company_id,
                    version=terms.version
                )

                return Response({
                    "message": "Terms accepted successfully"
                })

            # ==========================
            # 5. SAME VERSION CHECK
            # ==========================
            if existing_record.version == terms.version:
                return Response({
                    "message": "User already accepted latest terms"
                })

            # ==========================
            # 6. UPDATE EXISTING RECORD
            # ==========================
            existing_record.terms = terms
            existing_record.version = terms.version
            existing_record.save()

            return Response({
                "message": "Terms updated successfully"
            })

        except Exception as e:
            return Response({"error": str(e)}, status=500)