from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal


class Shop(models.Model):
    """Individual shop/business registration"""
    name = models.CharField(max_length=200, help_text="Business name")
    owner_name = models.CharField(max_length=100, help_text="Owner's full name")
    business_type = models.CharField(max_length=100, help_text="Type of business")
    
    # Contact Information
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    website = models.URLField(blank=True, null=True)
    
    # Location
    address = models.TextField(help_text="Physical address")
    city = models.CharField(max_length=100)
    county = models.CharField(max_length=100, help_text="County/State")
    country = models.CharField(max_length=100, default="Kenya")
    postal_code = models.CharField(max_length=20, blank=True)
    
    # Business Details
    business_registration_number = models.CharField(max_length=50, blank=True, help_text="Official registration number")
    tax_number = models.CharField(max_length=50, blank=True, help_text="Tax/VAT number")
    license_number = models.CharField(max_length=50, blank=True, help_text="Business license number")
    
    # Branding
    logo = models.ImageField(upload_to='shop_logos/', blank=True, null=True)
    primary_color = models.CharField(max_length=7, default="#007bff", help_text="Primary brand color (hex)")
    secondary_color = models.CharField(max_length=7, default="#6c757d", help_text="Secondary brand color (hex)")
    
    # Settings
    currency = models.CharField(max_length=10, default="KES")
    timezone = models.CharField(max_length=50, default="Africa/Nairobi")
    is_active = models.BooleanField(default=True)
    
    # Subscription/Plan (for future use)
    plan_type = models.CharField(max_length=50, default="Basic", choices=[
        ('Basic', 'Basic Plan'),
        ('Standard', 'Standard Plan'),
        ('Premium', 'Premium Plan'),
        ('Enterprise', 'Enterprise Plan')
    ])
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = "Shop"
        verbose_name_plural = "Shops"
    
    def __str__(self):
        return f"{self.name} - {self.city}"
    
    @property
    def full_address(self):
        return f"{self.address}, {self.city}, {self.county}, {self.country}"


class UserProfile(models.Model):
    """Extended user profile with shop association and roles"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, null=True, blank=True)
    
    ROLE_CHOICES = [
        ('super_admin', 'Super Administrator'),
        ('shop_owner', 'Shop Owner'),
        ('shop_manager', 'Shop Manager'),
        ('cashier', 'Cashier'),
        ('stock_keeper', 'Stock Keeper'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='cashier')
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='user_avatars/', blank=True, null=True)
    
    # Permissions
    can_view_reports = models.BooleanField(default=False)
    can_manage_inventory = models.BooleanField(default=False)
    can_manage_users = models.BooleanField(default=False)
    can_manage_settings = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"
    
    @property
    def is_super_admin(self):
        return self.role == 'super_admin'
    
    @property
    def is_shop_owner(self):
        return self.role == 'shop_owner'
    
    def has_permission(self, permission):
        """Check if user has specific permission"""
        if self.is_super_admin:
            return True
        return getattr(self, f'can_{permission}', False)


class Category(models.Model):
    """Product categories for organization"""
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']
        unique_together = ['shop', 'name']  # Unique per shop
    
    def __str__(self):
        return f"{self.name} ({self.shop.name})"


class Supplier(models.Model):
    """Suppliers for products"""
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='suppliers')
    name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=100, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    
    # Financial fields
    credit_limit = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    current_balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # Additional fields
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        unique_together = ['shop', 'name']  # Unique per shop
    
    def __str__(self):
        return f"{self.name} ({self.shop.name})"


class Product(models.Model):
    """Main product model for inventory management"""
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    supplier = models.ForeignKey(Supplier, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Pricing
    buying_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Inventory
    quantity_in_stock = models.PositiveIntegerField(default=0)
    minimum_stock_level = models.PositiveIntegerField(default=5)
    
    # Product details
    barcode = models.CharField(max_length=50, unique=True, blank=True, null=True)
    unit = models.CharField(max_length=20, default='pieces')  # pieces, kg, liters, etc.
    
    # Tracking
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['name']
        
    def __str__(self):
        return self.name
    
    @property
    def profit_per_unit(self):
        """Calculate profit per unit"""
        return self.selling_price - self.buying_price
    
    @property
    def profit_margin(self):
        """Calculate profit margin percentage"""
        if self.selling_price > 0:
            return ((self.selling_price - self.buying_price) / self.selling_price) * 100
        return 0
    
    @property
    def is_low_stock(self):
        """Check if product is below minimum stock level"""
        return self.quantity_in_stock <= self.minimum_stock_level
    
    @property
    def total_value(self):
        """Calculate total value of stock"""
        return self.quantity_in_stock * self.buying_price


class Sale(models.Model):
    """Sales transaction model"""
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='sales')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='sales')
    quantity_sold = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    # Customer info (optional)
    customer_name = models.CharField(max_length=100, blank=True)
    customer_phone = models.CharField(max_length=20, blank=True)
    
    # Transaction details
    sale_date = models.DateTimeField(default=timezone.now)
    payment_method = models.CharField(max_length=20, choices=[
        ('cash', 'Cash'),
        ('mpesa', 'M-Pesa'),
        ('card', 'Card'),
        ('credit', 'Credit'),
    ], default='cash')
    
    # Tracking
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    notes = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-sale_date']
    
    def __str__(self):
        return f"{self.product.name} - {self.quantity_sold} units - {self.sale_date.strftime('%Y-%m-%d')}"
    
    @property
    def profit(self):
        """Calculate profit from this sale"""
        return (self.unit_price - self.product.buying_price) * self.quantity_sold
    
    def save(self, *args, **kwargs):
        """Override save to calculate total and update stock"""
        self.total_amount = self.quantity_sold * self.unit_price
        
        # Check if this is a new sale
        is_new = self.pk is None
        
        super().save(*args, **kwargs)
        
        # Update product stock only for new sales
        if is_new:
            self.product.quantity_in_stock -= self.quantity_sold
            self.product.save()


class StockMovement(models.Model):
    """Track all stock movements (additions, sales, adjustments)"""
    MOVEMENT_TYPES = [
        ('purchase', 'Purchase'),
        ('sale', 'Sale'),
        ('adjustment', 'Adjustment'),
        ('return', 'Return'),
    ]
    
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='stock_movements')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stock_movements')
    movement_type = models.CharField(max_length=20, choices=MOVEMENT_TYPES)
    quantity = models.IntegerField()  # Positive for additions, negative for reductions
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    reference = models.CharField(max_length=100, blank=True)  # Invoice number, etc.
    notes = models.TextField(blank=True)
    
    # Tracking
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.product.name} - {self.movement_type} - {self.quantity}"