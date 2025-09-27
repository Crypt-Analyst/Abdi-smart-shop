#!/usr/bin/env python
"""
Script to create a superuser and set up initial data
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

# Create superuser
try:
    admin_user = User.objects.create_superuser(
        username='admin',
        email='admin@stockflowpro.com',
        password='StockFlow2025!'
    )
    
    # Create UserProfile for super admin
    admin_profile = UserProfile.objects.create(
        user=admin_user,
        role='super_admin'
    )
    
    print("✅ Super admin created successfully!")
    print(f"Username: admin")
    print(f"Email: admin@stockflowpro.com")
    print(f"Password: StockFlow2025!")
    
except Exception as e:
    print(f"❌ Error creating superuser: {e}")

print("\nSetup completed successfully!")