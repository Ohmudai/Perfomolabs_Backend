import re
import uuid
import bcrypt
from datetime import timedelta
from django.utils import timezone

from core.models.auth.password_reset_token import PasswordResetToken
from core.models.auth.refresh_token import AuthRefreshToken
from core.models.admin.admin_users import AdminUser
from core.models.user.users import User
from django.utils import timezone
import os
from django.core.mail import send_mail
from django.conf import settings
from core.tasks import send_email_task

class PasswordService:
    RESET_TOKEN_EXPIRY_MINUTES = 15

    # PASSWORD VALIDATION
    @staticmethod
    def validate_password(password: str):
        if len(password) < 8:
            return "Password must be at least 8 characters long"

        if not re.search(r"[A-Z]", password):
            return "Password must contain at least one uppercase letter"

        if not re.search(r"[a-z]", password):
            return "Password must contain at least one lowercase letter"

        if not re.search(r"[0-9]", password):
            return "Password must contain at least one number"

        if not re.search(r"[^A-Za-z0-9]", password):
            return "Password must contain at least one special character"

        return None


    # FORGOT PASSWORD
    @staticmethod
    def request_reset(user_type: str, email: str, is_new_user=False):
        PasswordService.cleanup_expired_tokens() 
        user = None

        if user_type == "admin":
            user = AdminUser.objects.filter(email=email, is_active=True).first()
            print("DEBUG forgot-password user:", user)
        else:
            user = User.objects.filter(email=email, is_active=True).first()

        # Always return success (prevent email enumeration)
        if not user:
            return {
                "status": "success",
                "message": "If the email exists, a reset link has been sent."
            }

        reset_token = str(uuid.uuid4())

        PasswordResetToken.objects.create(
            user_id=user.admin_user_id if user_type == "admin" else user.user_id,
            token=reset_token,
            expires_at=timezone.now() + timedelta(minutes=PasswordService.RESET_TOKEN_EXPIRY_MINUTES),
            is_used=False,
              email = user.email,
              user_type = user_type
             
          

        )
     
        reset_pass_link = f"{os.getenv('RESET_PASS_URL').rstrip('/')}/set-password?token={reset_token}&email={user.email}&userType={user_type}"

        try:
            
            if is_new_user:
                subject = "Set Your Password"
                message = f"""
        Hi {user.first_name or 'User'},

        Your account has been created.

        Please set your password using the link below:
        {reset_pass_link}

        This link will expire in 15 minutes.

        If you did not expect this email, please ignore it.

        Thanks,
        Your Team
        """
            else:
                subject = "Password Reset Request"
                message = f"Hi {user.email},\n\nClick the link below to reset your password:\n{reset_pass_link}\n\nIf you didn't request this, please ignore this email."

            # send_mail(
            #     subject=subject,
            #     message=message,
            #     from_email=settings.DEFAULT_FROM_EMAIL,
            #     recipient_list=[user.email],
            #     fail_silently=False,
            # )
            send_email_task.delay(
                subject,
                message,
                [user.email]
            )

        except Exception as e:
            print("Error sending password reset email:", e)  
        


        # DEV MODE: return token for testing
        return {
            "status": "success",
            "message": "Password reset token generated",
            "reset_token": reset_token,
            "reset_pass_link": reset_pass_link

        }

    #CLEANUP EXPIRED TOKENS LOGIC
    @staticmethod
    def cleanup_expired_tokens():
        # This deletes the entire row where token is expired
        PasswordResetToken.objects.filter(
            expires_at__lt=timezone.now()
        ).delete()

    #CLEANUP USED TOKEN
    @staticmethod
    def cleanup_used_tokens():
        """
        Delete all password reset tokens that have been used.
        """
        # Deletes all rows where is_used=True
        PasswordResetToken.objects.filter(is_used=True).delete()

    # RESET PASSWORD
    @staticmethod
    def reset_password(user_type: str, token: str, new_password: str, confirm_password: str):
        if new_password != confirm_password:
            return None, "Passwords do not match"

        error = PasswordService.validate_password(new_password)
        if error:
            return None, error

        reset_record = PasswordResetToken.objects.filter(
            token=token,
            is_used=False,
            expires_at__gt=timezone.now()
        ).first()

        if not reset_record:
            return None, "Invalid or expired reset token"

        hashed_password = bcrypt.hashpw(
            new_password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        if user_type == "admin":
            AdminUser.objects.filter(admin_user_id=reset_record.user_id).update(
                password_hash=hashed_password
            )
        else:
            User.objects.filter(user_id=reset_record.user_id).update(
                password_hash=hashed_password
            )

        # Invalidate reset token
        reset_record.is_used = True
        reset_record.save()
        print("TOKEN RECEIVED:", token)
        print("USER TYPE:", user_type)
        
        PasswordService.cleanup_used_tokens()

        # Invalidate refresh tokens
        AuthRefreshToken.objects.filter(
            user_type=user_type,
            user_id=reset_record.user_id
        ).update(is_revoked=True)

        return {
            "status": "success",
            "message": "Password reset successful. Please login again."
        }, None

    # CHANGE PASSWORD
    @staticmethod
    def change_password(user_type: str, user_id: int, old_password: str, new_password: str, confirm_password: str):
        if new_password != confirm_password:
            return None, "Passwords do not match"

        error = PasswordService.validate_password(new_password)
        if error:
            return None, error

        user = None
        if user_type == "admin":
            user = AdminUser.objects.filter(admin_user_id=user_id).first()
        else:
            user = User.objects.filter(user_id=user_id).first()

        if not user:
            return None, "User not found"

        if not bcrypt.checkpw(
            old_password.encode("utf-8"),
            user.password_hash.encode("utf-8")
        ):
            return None, "Old password is incorrect"

        user.password_hash = bcrypt.hashpw(
            new_password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")
        user.save()

        # Revoke all refresh tokens
        AuthRefreshToken.objects.filter(
            user_type=user_type,
            user_id=user_id
        ).update(is_revoked=True)

        return {
            "status": "success",
            "message": "Password changed successfully. Please login again."
        }, None