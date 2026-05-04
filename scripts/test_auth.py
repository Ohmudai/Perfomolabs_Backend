import os
import django
import bcrypt

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mes_backend.settings')
django.setup()

from core.models.user.users import User

def test_auth():
    email = 'developer@gmail.com'
    password = 'developer@123'
    user = User.objects.filter(email=email).first()
    if not user:
        print(f"User {email} not found")
        return
    
    print(f"User: {user.email}")
    print(f"Hash in DB: {user.password_hash}")
    
    try:
        match = bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8'))
        print(f"Password 'developer@123' check: {match}")
    except Exception as e:
        print(f"Error checking password: {e}")

if __name__ == "__main__":
    test_auth()
