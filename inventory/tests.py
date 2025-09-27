from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from decimal import Decimal
from .models import Category, Supplier, Product, Sale, StockMovement


class InventoryTestCase(TestCase):
    """Base test case with common setup"""
    
    def setUp(self):
        # Create test user
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        # Create test category
        self.category = Category.objects.create(
            name='Test Category',
            description='A test category'
        )
        
        # Create test supplier
        self.supplier = Supplier.objects.create(
            name='Test Supplier',
            contact_person='John Doe',
            phone='+254700000000',
            email='supplier@example.com'
        )
        
        # Create test product
        self.product = Product.objects.create(
            name='Test Product',
            description='A test product',
            category=self.category,
            supplier=self.supplier,
            buying_price=Decimal('10.00'),
            selling_price=Decimal('15.00'),
            quantity_in_stock=100,
            minimum_stock_level=10,
            unit='pieces',
            created_by=self.user
        )


class ProductModelTest(InventoryTestCase):
    """Test Product model functionality"""
    
    def test_product_creation(self):
        """Test product is created correctly"""
        self.assertEqual(self.product.name, 'Test Product')
        self.assertEqual(self.product.category, self.category)
        self.assertEqual(self.product.supplier, self.supplier)
        self.assertTrue(self.product.is_active)
    
    def test_profit_calculation(self):
        """Test profit calculations"""
        self.assertEqual(self.product.profit_per_unit, Decimal('5.00'))
        self.assertEqual(round(self.product.profit_margin, 2), 33.33)
    
    def test_low_stock_detection(self):
        """Test low stock detection"""
        self.assertFalse(self.product.is_low_stock)
        
        self.product.quantity_in_stock = 5
        self.product.save()
        self.assertTrue(self.product.is_low_stock)
    
    def test_total_value_calculation(self):
        """Test total stock value calculation"""
        expected_value = self.product.quantity_in_stock * self.product.buying_price
        self.assertEqual(self.product.total_value, expected_value)


class SaleModelTest(InventoryTestCase):
    """Test Sale model functionality"""
    
    def test_sale_creation(self):
        """Test sale is created and stock is updated"""
        initial_stock = self.product.quantity_in_stock
        
        sale = Sale.objects.create(
            product=self.product,
            quantity_sold=5,
            unit_price=Decimal('15.00'),
            payment_method='cash',
            created_by=self.user
        )
        
        # Refresh product from database
        self.product.refresh_from_db()
        
        # Check sale details
        self.assertEqual(sale.total_amount, Decimal('75.00'))
        self.assertEqual(sale.profit, Decimal('25.00'))  # (15-10) * 5
        
        # Check stock was reduced
        self.assertEqual(self.product.quantity_in_stock, initial_stock - 5)
    
    def test_sale_string_representation(self):
        """Test sale string representation"""
        sale = Sale.objects.create(
            product=self.product,
            quantity_sold=2,
            unit_price=Decimal('15.00'),
            payment_method='cash',
            created_by=self.user
        )
        
        expected_str = f"{self.product.name} - 2 units - {sale.sale_date.strftime('%Y-%m-%d')}"
        self.assertEqual(str(sale), expected_str)


class ViewsTest(InventoryTestCase):
    """Test views functionality"""
    
    def test_dashboard_view_requires_login(self):
        """Test dashboard requires authentication"""
        response = self.client.get(reverse('inventory:dashboard'))
        self.assertEqual(response.status_code, 302)  # Redirect to login
    
    def test_dashboard_view_authenticated(self):
        """Test dashboard view for authenticated user"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('inventory:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Dashboard Overview')
    
    def test_product_list_view(self):
        """Test product list view"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('inventory:product_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.product.name)
    
    def test_product_detail_view(self):
        """Test product detail view"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('inventory:product_detail', kwargs={'pk': self.product.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.product.name)
    
    def test_product_create_view(self):
        """Test product creation via view"""
        self.client.login(username='testuser', password='testpass123')
        
        product_data = {
            'name': 'New Product',
            'category': self.category.pk,
            'buying_price': '8.00',
            'selling_price': '12.00',
            'quantity_in_stock': '50',
            'minimum_stock_level': '5',
            'unit': 'pieces',
            'is_active': True
        }
        
        response = self.client.post(reverse('inventory:product_create'), data=product_data)
        self.assertEqual(response.status_code, 302)  # Redirect after creation
        
        # Check product was created
        self.assertTrue(Product.objects.filter(name='New Product').exists())


class APIViewsTest(InventoryTestCase):
    """Test API endpoints"""
    
    def test_low_stock_check_api(self):
        """Test low stock check API"""
        self.client.login(username='testuser', password='testpass123')
        
        # Set product to low stock
        self.product.quantity_in_stock = 5
        self.product.save()
        
        response = self.client.get(reverse('inventory:api_low_stock_check'))
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data['low_stock_count'], 1)
    
    def test_dashboard_data_api(self):
        """Test dashboard data API"""
        self.client.login(username='testuser', password='testpass123')
        
        response = self.client.get(reverse('inventory:api_dashboard_data'))
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertIn('total_products', data)
        self.assertIn('today_sales', data)
        self.assertIn('low_stock_count', data)
        self.assertIn('total_stock_value', data)


class FormsTest(InventoryTestCase):
    """Test form functionality"""
    
    def test_product_form_valid(self):
        """Test valid product form"""
        from .forms import ProductForm
        
        form_data = {
            'name': 'Test Product 2',
            'category': self.category.pk,
            'buying_price': '5.00',
            'selling_price': '10.00',
            'quantity_in_stock': '25',
            'minimum_stock_level': '5',
            'unit': 'pieces',
            'is_active': True
        }
        
        form = ProductForm(data=form_data)
        self.assertTrue(form.is_valid())
    
    def test_product_form_selling_price_validation(self):
        """Test product form validates selling price >= buying price"""
        from .forms import ProductForm
        
        form_data = {
            'name': 'Test Product 3',
            'category': self.category.pk,
            'buying_price': '15.00',
            'selling_price': '10.00',  # Less than buying price
            'quantity_in_stock': '25',
            'minimum_stock_level': '5',
            'unit': 'pieces',
            'is_active': True
        }
        
        form = ProductForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('Selling price cannot be less than buying price', str(form.errors))
    
    def test_sale_form_stock_validation(self):
        """Test sale form validates available stock"""
        from .forms import SaleForm
        
        form_data = {
            'product': self.product.pk,
            'quantity_sold': 150,  # More than available stock (100)
            'unit_price': '15.00',
            'payment_method': 'cash'
        }
        
        form = SaleForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('Insufficient stock', str(form.errors))