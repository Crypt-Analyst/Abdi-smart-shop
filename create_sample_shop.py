#!/usr/bin/env python
"""
Script to create a sample shop called "Danjul" with owner details.
"""
import os
import sys
import django

# Add the project directory to the Python path
project_path = os.path.dirname(os.path.abspath(__file__))
sys.path.append(project_path)

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abdi_smart_shop.settings')
django.setup()

from django.contrib.auth.models import User
from inventory.models import Shop, UserProfile

def create_sample_shop():
    """Create a sample shop called Danjul with owner details."""
    
    # Check if user already exists
    username = 'danjul_owner'
    email = 'danjul@example.com'
    
    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            'email': email,
            'first_name': 'Danjul',
            'last_name': 'Owner',
        }
    )
    
    if created:
        user.set_password('danjul123')
        user.save()
        print(f"Created user: {user.username}")
    else:
        print(f"User already exists: {user.username}")
    
    # Check if shop already exists
    shop, created = Shop.objects.get_or_create(
        name='Danjul Shop',
        defaults={
            'address': '123 Main Street, Mogadishu',
            'phone': '+252-61-1234567',
            'email': 'info@danjul.com',
            'description': 'A premium electronics and household items shop',
            'primary_color': '#2563eb',
            'secondary_color': '#1e40af',
            'timezone': 'Africa/Mogadishu'
        }
    )
    
    if created:
        print(f"Created shop: {shop.name}")
    else:
        print(f"Shop already exists: {shop.name}")
    
    # Check if user profile already exists
    profile, created = UserProfile.objects.get_or_create(
        user=user,
        defaults={
            'shop': shop,
            'role': 'owner'
        }
    )
    
    if created:
        print(f"Created user profile for: {user.username} as {profile.role}")
    else:
        print(f"User profile already exists for: {user.username}")
    
    print("\n=== Sample Shop Creation Complete ===")
    print(f"Shop: {shop.name}")
    print(f"Owner: {user.first_name} {user.last_name} ({user.username})")
    print(f"Email: {user.email}")
    print(f"Password: danjul123")
    print(f"Role: {profile.role}")
    print("=====================================")

if __name__ == '__main__':
    create_sample_shop()