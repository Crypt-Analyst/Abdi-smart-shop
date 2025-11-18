from django import forms
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Product, Sale, Category, Supplier, StockMovement, Shop, UserProfile


class ShopRegistrationForm(forms.ModelForm):
    """Form for registering a new shop/business"""
    
    class Meta:
        model = Shop
        fields = [
            'name', 'owner_name', 'business_type', 'phone', 'email', 'website',
            'address', 'city', 'county', 'country', 'postal_code',
            'business_registration_number', 'tax_number', 'license_number',
            'primary_color', 'secondary_color', 'currency', 'timezone'
        ]
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set default values for required fields
        if not self.initial.get('secondary_color'):
            self.initial['secondary_color'] = '#6c757d'
        if not self.initial.get('timezone'):
            self.initial['timezone'] = 'Africa/Nairobi'
        if not self.initial.get('currency'):
            self.initial['currency'] = 'KES'
        if not self.initial.get('primary_color'):
            self.initial['primary_color'] = '#007bff'
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your business name'
            }),
            'owner_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Full name of business owner'
            }),
            'business_type': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Electronics Store, Supermarket, Pharmacy'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+254712345678'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'business@example.com'
            }),
            'website': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'https://yourbusiness.com (optional)'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Physical address of your business'
            }),
            'city': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'City name'
            }),
            'county': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'County/State'
            }),
            'country': forms.TextInput(attrs={
                'class': 'form-control',
                'value': 'Kenya'
            }),
            'postal_code': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Postal code (optional)'
            }),
            'business_registration_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Official registration number (optional)'
            }),
            'tax_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'KRA PIN or VAT number (optional)'
            }),
            'license_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Business license number (optional)'
            }),
            'primary_color': forms.TextInput(attrs={
                'class': 'form-control',
                'type': 'color',
                'value': '#007bff'
            }),
            'secondary_color': forms.TextInput(attrs={
                'class': 'form-control',
                'type': 'color',
                'value': '#6c757d'
            }),
            'currency': forms.Select(attrs={'class': 'form-select'}, choices=[
                ('KES', 'Kenyan Shilling (KES)'),
                ('USD', 'US Dollar (USD)'),
                ('EUR', 'Euro (EUR)'),
                ('GBP', 'British Pound (GBP)'),
            ]),
            'timezone': forms.Select(attrs={'class': 'form-select'}, choices=[
                ('Africa/Nairobi', 'East Africa Time'),
                ('UTC', 'UTC'),
                ('Africa/Lagos', 'West Africa Time'),
            ])
        }


class ShopOwnerRegistrationForm(UserCreationForm):
    """Form for registering the shop owner user account"""
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=20, required=False)
    
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
            
        self.fields['username'].widget.attrs['placeholder'] = 'Choose a username'
        self.fields['first_name'].widget.attrs['placeholder'] = 'First name'
        self.fields['last_name'].widget.attrs['placeholder'] = 'Last name'
        self.fields['email'].widget.attrs['placeholder'] = 'your.email@example.com'
        self.fields['phone'].widget.attrs['placeholder'] = '+254712345678'
        self.fields['password1'].widget.attrs['placeholder'] = 'Create a strong password (min 8 characters)'
        self.fields['password2'].widget.attrs['placeholder'] = 'Confirm your password'
        
        # Add help text for password requirements
        self.fields['password1'].help_text = 'Your password must contain at least 8 characters.'
        
    def clean_password1(self):
        password1 = self.cleaned_data.get('password1')
        if password1 and len(password1) < 8:
            raise ValidationError('This password is too short. It must contain at least 8 characters.')
        return password1
    
    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        
        if password2 and len(password2) < 8:
            raise ValidationError('This password is too short. It must contain at least 8 characters.')
            
        if password1 and password2 and password1 != password2:
            raise ValidationError('The two password fields didn\'t match.')
            
        return password2


class UserProfileForm(forms.ModelForm):
    """Form for managing user profiles and permissions"""
    
    class Meta:
        model = UserProfile
        fields = [
            'role', 'phone', 'can_view_reports', 'can_manage_inventory',
            'can_manage_users', 'can_manage_settings'
        ]
        widgets = {
            'role': forms.Select(attrs={'class': 'form-select'}),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Phone number'
            }),
        }


class ProductForm(forms.ModelForm):
    """Form for creating and updating products"""
    
    class Meta:
        model = Product
        fields = [
            'name', 'description', 'category', 'supplier',
            'buying_price', 'selling_price', 'quantity_in_stock',
            'minimum_stock_level', 'barcode', 'unit', 'is_active'
        ]
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter product name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Product description (optional)'
            }),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'supplier': forms.Select(attrs={'class': 'form-select'}),
            'buying_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'selling_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'quantity_in_stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            }),
            'minimum_stock_level': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'value': '5'
            }),
            'barcode': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Barcode (optional)'
            }),
            'unit': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., pieces, kg, liters',
                'value': 'pieces'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }
    
    def clean(self):
        cleaned_data = super().clean()
        buying_price = cleaned_data.get('buying_price')
        selling_price = cleaned_data.get('selling_price')
        
        if buying_price and selling_price:
            if selling_price < buying_price:
                raise ValidationError(
                    "Selling price cannot be less than buying price."
                )
        
        return cleaned_data
    
    def clean_barcode(self):
        barcode = self.cleaned_data.get('barcode')
        if barcode:
            # Check if barcode already exists (excluding current instance)
            existing = Product.objects.filter(barcode=barcode)
            if self.instance.pk:
                existing = existing.exclude(pk=self.instance.pk)
            
            if existing.exists():
                raise ValidationError("A product with this barcode already exists.")
        
        return barcode


class SaleForm(forms.ModelForm):
    """Form for recording sales"""
    
    class Meta:
        model = Sale
        fields = [
            'product', 'quantity_sold', 'unit_price',
            'customer_name', 'customer_phone', 'payment_method', 'notes'
        ]
        widgets = {
            'product': forms.Select(attrs={
                'class': 'form-select',
                'onchange': 'updateProductInfo(this.value)'
            }),
            'quantity_sold': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'onchange': 'calculateTotal()'
            }),
            'unit_price': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'onchange': 'calculateTotal()'
            }),
            'customer_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Customer name (optional)'
            }),
            'customer_phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Phone number (optional)'
            }),
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Additional notes (optional)'
            })
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show active products
        self.fields['product'].queryset = Product.objects.filter(
            is_active=True, 
            quantity_in_stock__gt=0
        ).order_by('name')
        
        # Set default unit price if product is selected
        if self.initial.get('product'):
            product = Product.objects.get(pk=self.initial['product'])
            self.initial['unit_price'] = product.selling_price
    
    def clean(self):
        cleaned_data = super().clean()
        product = cleaned_data.get('product')
        quantity_sold = cleaned_data.get('quantity_sold')
        
        if product and quantity_sold:
            if quantity_sold > product.quantity_in_stock:
                raise ValidationError(
                    f"Insufficient stock. Available quantity: {product.quantity_in_stock} {product.unit}"
                )
        
        return cleaned_data


class StockMovementForm(forms.ModelForm):
    """Form for recording stock movements"""
    
    class Meta:
        model = StockMovement
        fields = [
            'product', 'movement_type', 'quantity', 'unit_cost',
            'reference', 'notes'
        ]
        widgets = {
            'product': forms.Select(attrs={'class': 'form-select'}),
            'movement_type': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter quantity (positive for additions, negative for reductions)'
            }),
            'unit_cost': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'reference': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Invoice/Reference number'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Additional notes'
            })
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['product'].queryset = Product.objects.filter(is_active=True).order_by('name')
    
    def clean_quantity(self):
        quantity = self.cleaned_data.get('quantity')
        movement_type = self.cleaned_data.get('movement_type')
        
        if movement_type in ['sale', 'adjustment'] and quantity > 0:
            # For sales and negative adjustments, quantity should be negative
            return -abs(quantity)
        elif movement_type in ['purchase', 'return'] and quantity < 0:
            # For purchases and returns, quantity should be positive
            return abs(quantity)
        
        return quantity


class CategoryForm(forms.ModelForm):
    """Form for creating and updating categories"""
    
    class Meta:
        model = Category
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Category name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Category description (optional)'
            })
        }


class SupplierForm(forms.ModelForm):
    """Form for creating and updating suppliers"""
    
    class Meta:
        model = Supplier
        fields = ['name', 'contact_person', 'phone', 'email', 'address']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Supplier name'
            }),
            'contact_person': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Contact person name'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Phone number'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email address'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Supplier address'
            })
        }


class SearchForm(forms.Form):
    """Form for search and filtering"""
    
    search = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search products, categories, or barcodes...',
            'type': 'search'
        })
    )
    
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        empty_label="All Categories",
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )


class ReportForm(forms.Form):
    """Form for generating reports"""
    
    REPORT_TYPES = [
        ('sales', 'Sales Report'),
        ('inventory', 'Inventory Report'),
        ('profit', 'Profit Analysis'),
        ('low_stock', 'Low Stock Report'),
    ]
    
    report_type = forms.ChoiceField(
        choices=REPORT_TYPES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    
    start_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    end_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        })
    )
    
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        empty_label="All Categories",
        widget=forms.Select(attrs={'class': 'form-select'})
    )