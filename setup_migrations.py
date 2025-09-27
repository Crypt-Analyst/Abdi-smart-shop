#!/usr/bin/env python
"""
Test script to validate Django setup and create migrations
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

# Now import Django models and management
from django.core.management import call_command
from inventory.models import Shop, UserProfile

print("Django setup successful!")
print("Available models:")
print("- Shop model:", Shop)
print("- UserProfile model:", UserProfile)

# Create migrations
print("\nCreating migrations...")
try:
    call_command('makemigrations', 'inventory')
    print("✅ Migrations created successfully!")
except Exception as e:
    print(f"❌ Error creating migrations: {e}")

print("\nScript completed.")