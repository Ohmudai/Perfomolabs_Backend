import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mes_backend.settings')
django.setup()

from core.services.user_auth_service import UserAuthService

def test_login():
    email = 'developer@gmail.com'
    password = 'User@123'
    
    result, error = UserAuthService.user_login(email, password)
    print(f"Result: {'Success' if result else 'Fail'}")
    print(f"Error: {error}")

if __name__ == "__main__":
    test_login()
