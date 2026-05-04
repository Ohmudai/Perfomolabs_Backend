import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mes_backend.settings')
django.setup()

from core.models.user.users import User

def fix_hash():
    email = 'developer@gmail.com'
    original_hash = '$2b$12$pRA89trJAK1cli0oiYikjOpEsKVulR5dXswjZmhpbgjGOXpzLKfzW'
    
    user = User.objects.filter(email=email).first()
    if user:
        user.password_hash = original_hash
        user.deleted_at = None
        user.is_active = True
        user.save()
        print(f"Successfully restored hash and status for {email}")
    else:
        print(f"User {email} not found")

if __name__ == "__main__":
    fix_hash()
