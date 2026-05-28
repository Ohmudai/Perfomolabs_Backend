import hashlib
from datetime import timedelta
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken
from django.db.models import Prefetch
import bcrypt
from django.forms.models import model_to_dict

from core.models.user.users import User
from core.models.auth.refresh_token import AuthRefreshToken
from core.services.audit_log_service import AuditLogService
from core.models.auth.user_session import UserSession
from django.db.models import Q

from core.models.user_menu_group import UserMenuGroupModel
from core.models.user_menu_sub_group import UserMenuSubGroupModel
from core.models.user_menu import UserMenuModel
from core.serializers.menu_user import UserMenuGroupSerializer


MAX_LOGIN_ATTEMPTS = 5
LOCK_TIME_MINUTES = 15


class UserAuthService:

    @staticmethod
    def user_login(identifier, password, request=None):
        identifier = identifier.strip()
        if "@" in identifier:
            user_filter = Q(email__iexact=identifier)
        elif identifier.isdigit():
            user_filter = Q(phone_number__iexact=identifier)
        else:
            user_filter = Q(username__iexact=identifier)
        user = User.objects.filter(
            user_filter,
            deleted_at__isnull=True
        ).first() 
        # print(model_to_dict(user.company.logo))
        if not user:
            if request:
                AuditLogService.log_login_attempt(
                    user_type="USER",
                    user_id=None,
                    identifier=identifier,
                    request=request,
                    success=False,
                    failure_reason="Invalid credentials"
                )
            return None, "Invalid credentials"

        if user.locked_until:
            if user.locked_until > timezone.now():
                if request:
                    AuditLogService.log_login_attempt(
                        user_type="USER",
                        user_id=user.user_id,
                        identifier=identifier,
                        request=request,
                        success=False,
                        failure_reason="Rate limited"
                    )
                return None, {
                    "code": "RATE_LIMITED",
                    "message": f"Too many failed login attempts. Try again after {LOCK_TIME_MINUTES} minutes."
                }
            else:
                user.locked_until = None
                user.failed_login_attempts = 0
                user.save()
        if not user.password_hash:
            return None, "Invalid credentials"

        # if not check_password(password, user.password_hash):
        # print("Entered:", password)
        # print(user.password_hash)
        stored_hash = user.password_hash.encode("utf-8") if isinstance(user.password_hash, str) else user.password_hash
        # print(stored_hash)
        if not bcrypt.checkpw(password.encode("utf-8"), stored_hash):
            user.failed_login_attempts += 1

            if user.failed_login_attempts >= MAX_LOGIN_ATTEMPTS:
                user.locked_until = timezone.now() + timedelta(minutes=LOCK_TIME_MINUTES)

            user.save()

            if request:
                AuditLogService.log_login_attempt(
                    user_type="USER",
                    user_id=user.user_id,
                    identifier=identifier,
                    request=request,
                    success=False,
                    failure_reason="Invalid credentials"
                )

            return None, "Invalid credentials"

        user.failed_login_attempts = 0
        user.locked_until = None
        user.last_login = timezone.now()
        user.save()

        if request:
            AuditLogService.log_login_attempt(
                user_type="USER",
                user_id=user.user_id,
                identifier=identifier,
                request=request,
                success=True
            )

        refresh = RefreshToken.for_user(user)
        refresh["user_id"] = user.user_id

        access_token = str(refresh.access_token)
        session_token_hash = hashlib.sha256(access_token.encode()).hexdigest()

        ip_address = request.META.get("REMOTE_ADDR") if request else None
        user_agent = request.META.get("HTTP_USER_AGENT") if request else None

        UserSession.objects.filter(
            user_id=user.user_id,
            is_active=True
        ).update(is_active=False)

        UserSession.objects.create(
            user_id=user.user_id,
            session_token=session_token_hash,
            ip_address=ip_address,
            user_agent=user_agent,
            expires_at=timezone.now() + timedelta(hours=8),
            is_active=True
        )

        AuthRefreshToken.objects.filter(
            user_id=user.user_id,
            user_type="user"
        ).delete()

        token_hash = hashlib.sha256(str(refresh).encode()).hexdigest()

        AuthRefreshToken.objects.create(
            token_hash=token_hash,
            user_type="user",
            user_id=user.user_id,
            expires_at=timezone.now() + timedelta(days=7)
        )

        menu_q = UserMenuGroupModel.objects.filter(role_id = user.role_id).prefetch_related(
    Prefetch(
        'usb_user_menu_group',
        queryset=UserMenuSubGroupModel.objects.order_by('sub_group__s_no')
    ),
    Prefetch(
        'usb_user_menu_group__um_user_menu_sub_group',
        queryset=UserMenuModel.objects.order_by('menu_id__s_no')
    )
).order_by('group__s_no')

        menu_serializer = UserMenuGroupSerializer(menu_q,many=True)

        menu_list = []

        for  group in menu_serializer.data :

            for child in group['children'] :

                for menu in child['children'] :

                    menu_list.append(menu) 



        return {
            "token": access_token,
            "refresh_token": str(refresh),
            "user": {
                "id": user.user_id,
                "email": user.email,
                "username": str(user.username) if user.username else None,
                "logo": str(user.company.logo) if user.company else None,
                "favicon": str(user.company.favicon) if user.company else None,
                "role": str(user.role.type).lower() if user.role else None,
                "is_active": str(user.is_active).lower() if user.is_active else None,
                "company_id": user.company_id,
                "role_id" : user.role_id,
                "menu_rights" : menu_serializer.data,
                "menu_list" : menu_list
            }
        }, None

    @staticmethod
    def user_refresh_token(refresh_token, request=None):
        try:
            refresh = RefreshToken(refresh_token)
            user_id = refresh.get("user_id")

            if not user_id:
                return None, "Invalid refresh token"

            user = User.objects.filter(
                user_id=user_id,
                deleted_at__isnull=True
            ).first()

            if not user:
                return None, "User not found"

            refresh["user_id"] = user.user_id
            access_token = str(refresh.access_token)
            session_token_hash = hashlib.sha256(access_token.encode()).hexdigest()

            ip_address = request.META.get("REMOTE_ADDR") if request else None
            user_agent = request.META.get("HTTP_USER_AGENT") if request else None

            UserSession.objects.filter(
                user_id=user.user_id,
                is_active=True
            ).update(is_active=False)

            UserSession.objects.create(
                user_id=user.user_id,
                session_token=session_token_hash,
                ip_address=ip_address,
                user_agent=user_agent,
                expires_at=timezone.now() + timedelta(hours=8),
                is_active=True
            )

            return {
                "token": access_token,
                "refresh_token": str(refresh)
            }, None

        except Exception as e:
            return None, str(e)