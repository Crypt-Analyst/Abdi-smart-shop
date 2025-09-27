@echo off
echo ========================================
echo  StockFlow Pro - Database Setup
echo ========================================
echo.

echo Installing required packages...
python -m pip install -r requirements.txt

echo.
echo Creating database migrations...
python manage.py makemigrations

echo.
echo Applying database migrations...
python manage.py migrate

echo.
echo Creating superuser account...
echo Please create an admin account for your store:
python manage.py createsuperuser

echo.
echo Loading sample data (optional)...
python manage.py shell -c "
from django.contrib.auth.models import User
from inventory.models import Category, Supplier, Product
import decimal

# Create sample categories if they don't exist
if not Category.objects.exists():
    categories = [
        'Electronics', 'Clothing', 'Food & Beverages', 
        'Home & Garden', 'Books', 'Health & Beauty'
    ]
    for cat_name in categories:
        Category.objects.get_or_create(name=cat_name)
    print('Sample categories created!')

# Create sample supplier if it doesn't exist
if not Supplier.objects.exists():
    Supplier.objects.create(
        name='Nairobi Wholesale Suppliers',
        contact_person='John Kamau',
        phone='+254712345678',
        email='info@nairobiwholesale.co.ke',
        address='Industrial Area, Nairobi'
    )
    print('Sample supplier created!')

# Create sample products if they don't exist
if not Product.objects.exists():
    electronics = Category.objects.get(name='Electronics')
    supplier = Supplier.objects.first()
    
    products = [
        {
            'name': 'Samsung Galaxy Phone',
            'category': electronics,
            'supplier': supplier,
            'buying_price': decimal.Decimal('35000'),
            'selling_price': decimal.Decimal('42000'),
            'quantity_in_stock': 15,
            'minimum_stock_level': 5,
            'unit': 'pieces'
        },
        {
            'name': 'HP Laptop',
            'category': electronics,
            'supplier': supplier,
            'buying_price': decimal.Decimal('55000'),
            'selling_price': decimal.Decimal('68000'),
            'quantity_in_stock': 8,
            'minimum_stock_level': 3,
            'unit': 'pieces'
        }
    ]
    
    for product_data in products:
        Product.objects.create(**product_data)
    print('Sample products created!')

print('Database setup complete!')
"

echo.
echo ========================================
echo  Database Setup Complete!
echo ========================================
echo.
echo Your StockFlow Pro system is now ready!
echo Run: python manage.py runserver
echo Then visit: http://127.0.0.1:8000
echo.
pause