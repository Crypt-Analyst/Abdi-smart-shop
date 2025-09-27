#!/bin/bash

# Abdi Smart Shop - Setup Script
# This script automates the setup process for the inventory management system

echo "🏪 Welcome to Abdi Smart Shop Setup!"
echo "=================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✅ Python found: $(python3 --version)"

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔄 Activating virtual environment..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Database migrations
echo "🗄️  Setting up database..."
python manage.py makemigrations
python manage.py migrate

# Create superuser
echo "👤 Creating admin user..."
echo "Please create an admin account:"
python manage.py createsuperuser

# Collect static files (for production)
echo "📁 Collecting static files..."
python manage.py collectstatic --noinput

# Load sample data (optional)
read -p "🎯 Would you like to load sample data? (y/n): " load_sample
if [[ $load_sample =~ ^[Yy]$ ]]; then
    if [ -f "fixtures/sample_data.json" ]; then
        python manage.py loaddata fixtures/sample_data.json
        echo "✅ Sample data loaded successfully!"
    else
        echo "⚠️  Sample data file not found, skipping..."
    fi
fi

# Run tests
echo "🧪 Running tests..."
python manage.py test

echo ""
echo "🎉 Setup completed successfully!"
echo "================================"
echo "To start the development server, run:"
echo "  python manage.py runserver"
echo ""
echo "Then visit: http://127.0.0.1:8000/"
echo "Admin panel: http://127.0.0.1:8000/admin/"
echo ""
echo "Happy inventory managing! 📊"