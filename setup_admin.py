#!/usr/bin/env python
"""
Script to update existing admin user with UserProfile
"""
import os
import sys
import django

# Add the project directory to Python path
project_path = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_path)

# Set Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'abdi_smart_shop.settings')

# Setup Django
django.setup()

from django.contrib.auth.models import User
from inventory.models import UserProfile, Shop

# Get or update existing admin user
try:
    admin_user = User.objects.get(username='admin')
    
    # Check if profile exists
    try:
        profile = admin_user.userprofile
        print(f"✅ User profile already exists with role: {profile.role}")
    except UserProfile.DoesNotExist:
        # Create UserProfile for super admin
        admin_profile = UserProfile.objects.create(
            user=admin_user,
            role='super_admin'
        )
        print("✅ Super admin profile created successfully!")
    
    print(f"Username: {admin_user.username}")
    print(f"Email: {admin_user.email}")
    print(f"Is Superuser: {admin_user.is_superuser}")
    
except User.DoesNotExist:
    print("❌ Admin user not found. Please create one first.")
except Exception as e:
    print(f"❌ Error: {e}")

print("\nSetup completed!")