from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import views as auth_views, login
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Sum, Count, F
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.contrib.auth.models import User
from django.db import transaction
from datetime import datetime, timedelta
from decimal import Decimal
import json
import xlsxwriter
from io import BytesIO

from .models import Product, Category, Sale, StockMovement, Supplier, Shop, UserProfile
from .forms import ProductForm, SaleForm, StockMovementForm, ShopRegistrationForm, ShopOwnerRegistrationForm, UserProfileForm
from .additional_forms import CategoryForm, SupplierForm, UserUpdateForm, StockAdjustmentForm
from .notifications import EmailNotificationService

# Utility Functions
def is_super_admin(user):
    """Check if user is super admin"""
    return hasattr(user, 'userprofile') and user.userprofile.is_super_admin

def get_user_shop(user):
    """Get the shop associated with the user"""
    if hasattr(user, 'userprofile') and user.userprofile.shop:
        return user.userprofile.shop
    return None


# Shop Registration Views
def shop_registration(request):
    """Combined shop and owner registration"""
    if request.method == 'POST':
        shop_form = ShopRegistrationForm(request.POST)
        user_form = ShopOwnerRegistrationForm(request.POST)
        
        if shop_form.is_valid() and user_form.is_valid():
            try:
                with transaction.atomic():
                    # Create user first
                    user = user_form.save()
                    
                    # Create shop
                    shop = shop_form.save()
                    
                    # Create user profile
                    profile = UserProfile.objects.create(
                        user=user,
                        shop=shop,
                        role='shop_owner',
                        phone=user_form.cleaned_data.get('phone', ''),
                        can_view_reports=True,
                        can_manage_inventory=True,
                        can_manage_users=True,
                        can_manage_settings=True
                    )
                    
                    # Create default categories for the shop
                    default_categories = [
                        'Electronics', 'Clothing', 'Food & Beverages',
                        'Home & Garden', 'Books', 'Health & Beauty'
                    ]
                    for cat_name in default_categories:
                        Category.objects.create(shop=shop, name=cat_name)
                    
                    # Log in the user immediately
                    login(request, user)
                    
                    # Send welcome email
                    try:
                        EmailNotificationService.send_welcome_email(shop, user)
                    except Exception as email_error:
                        # Log error but don't fail registration
                        messages.warning(request, f'Shop created successfully but welcome email could not be sent.')
                    
                    # Add success message for the dashboard
                    messages.success(
                        request, 
                        f'🎉 Welcome to StockFlow Pro! Your shop "{shop.name}" has been successfully registered and you are now logged in. Start by adding your first products!'
                    )
                    
                    # Redirect to dashboard
                    return redirect('inventory:dashboard')
                    
            except Exception as e:
                messages.error(request, f'Registration failed: {str(e)}. Please try again or contact support.')
        else:
            # Collect all form errors for display
            all_errors = []
            for field, errors in shop_form.errors.items():
                all_errors.extend([f"Shop {field}: {error}" for error in errors])
            for field, errors in user_form.errors.items():
                all_errors.extend([f"User {field}: {error}" for error in errors])
            
            if all_errors:
                messages.error(request, f'Please fix the following errors: {", ".join(all_errors)}')
            else:
                messages.error(request, 'Please fill in all required fields correctly.')
    else:
        shop_form = ShopRegistrationForm()
        user_form = ShopOwnerRegistrationForm()
    
    context = {
        'shop_form': shop_form,
        'user_form': user_form,
    }
    return render(request, 'inventory/shop_registration.html', context)


# Super Admin Views
@login_required
@user_passes_test(is_super_admin)
def super_admin_dashboard(request):
    """Dashboard for super admin to oversee all shops"""
    shops = Shop.objects.all().order_by('-created_at')
    
    # Statistics
    total_shops = shops.count()
    active_shops = shops.filter(is_active=True).count()
    total_products = Product.objects.count()
    total_sales = Sale.objects.count()
    
    # Recent activity
    recent_shops = shops[:10]
    recent_sales = Sale.objects.select_related('shop', 'product').order_by('-sale_date')[:20]
    
    # Shop performance
    shop_stats = []
    for shop in shops:
        stats = {
            'shop': shop,
            'total_products': shop.products.count(),
            'total_sales': shop.sales.count(),
            'total_revenue': shop.sales.aggregate(
                total=Sum('total_amount')
            )['total'] or 0,
            'users_count': UserProfile.objects.filter(shop=shop).count()
        }
        shop_stats.append(stats)
    
    context = {
        'total_shops': total_shops,
        'active_shops': active_shops,
        'total_products': total_products,
        'total_sales': total_sales,
        'recent_shops': recent_shops,
        'recent_sales': recent_sales,
        'shop_stats': shop_stats,
    }
    return render(request, 'inventory/super_admin_dashboard.html', context)


@login_required
@user_passes_test(is_super_admin)
def shop_details(request, shop_id):
    """Detailed view of a specific shop for super admin"""
    shop = get_object_or_404(Shop, id=shop_id)
    
    # Shop statistics
    stats = {
        'total_products': shop.products.count(),
        'low_stock_products': shop.products.filter(
            quantity_in_stock__lte=F('minimum_stock_level')
        ).count(),
        'total_categories': shop.categories.count(),
        'total_suppliers': shop.suppliers.count(),
        'total_users': UserProfile.objects.filter(shop=shop).count(),
    }
    
    # Sales data
    sales_data = {
        'total_sales': shop.sales.count(),
        'total_revenue': shop.sales.aggregate(
            total=Sum('total_amount')
        )['total'] or 0,
        'recent_sales': shop.sales.select_related('product').order_by('-sale_date')[:10],
    }
    
    # Users
    users = UserProfile.objects.filter(shop=shop).select_related('user')
    
    context = {
        'shop': shop,
        'stats': stats,
        'sales_data': sales_data,
        'users': users,
    }
    return render(request, 'inventory/shop_details.html', context)


# Dashboard View
@login_required
def dashboard(request):
    """Main dashboard with key metrics and charts - shop-specific or super admin"""
    user_shop = get_user_shop(request.user)
    
    # Redirect to super admin dashboard if super admin
    if is_super_admin(request.user):
        return redirect('inventory:super_admin_dashboard')
    
    # Redirect to registration if no shop associated
    if not user_shop:
        messages.info(request, 'Please register your shop to continue.')
        return redirect('inventory:shop_registration')
    
    # Shop-specific metrics
    total_products = user_shop.products.filter(is_active=True).count()
    low_stock_products = user_shop.products.filter(
        quantity_in_stock__lte=F('minimum_stock_level'),
        is_active=True
    )
    low_stock_count = low_stock_products.count()
    
    # Today's sales
    today = timezone.now().date()
    today_sales = user_shop.sales.filter(sale_date__date=today).aggregate(
        total=Sum('total_amount')
    )['total'] or 0
    
    # Total stock value
    total_stock_value = user_shop.products.filter(is_active=True).aggregate(
        total=Sum(F('quantity_in_stock') * F('buying_price'))
    )['total'] or 0
    
    # Recent sales (last 5)
    recent_sales = user_shop.sales.select_related('product').order_by('-sale_date')[:5]
    
    # Sales chart data (last 7 days)
    sales_chart_data = get_sales_chart_data(user_shop)
    
    # Category distribution
    category_chart_data = get_category_chart_data(user_shop)
    
    context = {
        'shop': user_shop,
        'total_products': total_products,
        'today_sales': today_sales,
        'low_stock_count': low_stock_count,
        'total_stock_value': total_stock_value,
        'recent_sales': recent_sales,
        'low_stock_products': low_stock_products[:5],
        'sales_chart_data': json.dumps(sales_chart_data),
        'category_chart_data': json.dumps(category_chart_data),
    }
    
    return render(request, 'inventory/dashboard.html', context)


def get_sales_chart_data(shop=None):
    """Generate data for sales chart (last 7 days)"""
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=6)
    
    # Get daily sales for the last 7 days
    daily_sales = []
    labels = []
    
    for i in range(7):
        date = start_date + timedelta(days=i)
        if shop:
            day_sales = shop.sales.filter(sale_date__date=date).aggregate(
                total=Sum('total_amount')
            )['total'] or 0
        else:
            day_sales = Sale.objects.filter(sale_date__date=date).aggregate(
                total=Sum('total_amount')
        )['total'] or 0
        
        daily_sales.append(float(day_sales))
        labels.append(date.strftime('%m/%d'))
    
    return {
        'labels': labels,
        'data': daily_sales
    }


def get_category_chart_data(shop=None):
    """Generate data for category distribution chart"""
    if shop:
        categories = shop.categories.annotate(
            product_count=Count('products', filter=Q(products__is_active=True))
        ).filter(product_count__gt=0)
    else:
        categories = Category.objects.annotate(
            product_count=Count('products', filter=Q(products__is_active=True))
        ).filter(product_count__gt=0)
    
    labels = []
    data = []
    
    for category in categories:
        labels.append(category.name)
        data.append(category.product_count)
    
    return {
        'labels': labels,
        'data': data
    }


# Product Views
@login_required
def product_list(request):
    """Display list of all products with search and filter"""
    products = Product.objects.filter(is_active=True).select_related('category', 'supplier')
    categories = Category.objects.all()
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(barcode__icontains=search_query)
        )
    
    # Category filter
    category_filter = request.GET.get('category', '')
    if category_filter:
        products = products.filter(category_id=category_filter)
    
    # Pagination
    paginator = Paginator(products, 20)
    page_number = request.GET.get('page')
    products = paginator.get_page(page_number)
    
    context = {
        'products': products,
        'categories': categories,
        'search_query': search_query,
        'category_filter': category_filter,
    }
    
    return render(request, 'inventory/product_list.html', context)


@login_required
def product_detail(request, pk):
    """Display detailed view of a product"""
    product = get_object_or_404(Product, pk=pk)
    
    # Get recent stock movements
    stock_movements = StockMovement.objects.filter(product=product).order_by('-created_at')[:10]
    
    # Get recent sales
    recent_sales = Sale.objects.filter(product=product).order_by('-sale_date')[:10]
    
    # Sales summary
    total_sales = Sale.objects.filter(product=product).aggregate(
        quantity=Sum('quantity_sold'),
        revenue=Sum('total_amount')
    )
    
    context = {
        'product': product,
        'stock_movements': stock_movements,
        'recent_sales': recent_sales,
        'total_sales': total_sales,
    }
    
    return render(request, 'inventory/product_detail.html', context)


@login_required
def product_create(request):
    """Create a new product"""
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save(commit=False)
            product.created_by = request.user
            product.save()
            
            # Create initial stock movement if quantity > 0
            if product.quantity_in_stock > 0:
                StockMovement.objects.create(
                    product=product,
                    movement_type='purchase',
                    quantity=product.quantity_in_stock,
                    unit_cost=product.buying_price,
                    reference='Initial Stock',
                    created_by=request.user
                )
            
            messages.success(request, f'Product "{product.name}" created successfully.')
            return redirect('product_detail', pk=product.pk)
    else:
        form = ProductForm()
    
    return render(request, 'inventory/product_form.html', {'form': form, 'title': 'Add New Product'})


@login_required
def product_update(request, pk):
    """Update an existing product"""
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f'Product "{product.name}" updated successfully.')
            return redirect('product_detail', pk=product.pk)
    else:
        form = ProductForm(instance=product)
    
    return render(request, 'inventory/product_form.html', {
        'form': form, 
        'product': product,
        'title': f'Edit {product.name}'
    })


@login_required
def product_delete(request, pk):
    """Soft delete a product"""
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        product.is_active = False
        product.save()
        messages.success(request, f'Product "{product.name}" deleted successfully.')
        return redirect('product_list')
    
    return render(request, 'inventory/product_confirm_delete.html', {'product': product})


# Sales Views
@login_required
def sale_list(request):
    """Display list of all sales"""
    sales = Sale.objects.select_related('product', 'created_by').order_by('-sale_date')
    
    # Date filter
    date_filter = request.GET.get('date', '')
    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
            sales = sales.filter(sale_date__date=filter_date)
        except ValueError:
            pass
    
    # Pagination
    paginator = Paginator(sales, 25)
    page_number = request.GET.get('page')
    sales = paginator.get_page(page_number)
    
    # Summary stats
    total_sales = Sale.objects.aggregate(
        total_quantity=Sum('quantity_sold'),
        total_revenue=Sum('total_amount')
    )
    
    context = {
        'sales': sales,
        'total_sales': total_sales,
        'date_filter': date_filter,
    }
    
    return render(request, 'inventory/sale_list.html', context)


@login_required
def sale_create(request):
    """Create a new sale"""
    if request.method == 'POST':
        form = SaleForm(request.POST)
        if form.is_valid():
            sale = form.save(commit=False)
            sale.created_by = request.user
            
            # Check stock availability
            if sale.quantity_sold > sale.product.quantity_in_stock:
                messages.error(request, f'Insufficient stock. Available: {sale.product.quantity_in_stock}')
                return render(request, 'inventory/sale_form.html', {'form': form})
            
            sale.save()  # This will automatically update stock in the model's save method
            
            messages.success(request, f'Sale recorded successfully. Total: KES {sale.total_amount}')
            return redirect('sale_list')
    else:
        form = SaleForm()
    
    return render(request, 'inventory/sale_form.html', {'form': form, 'title': 'Record New Sale'})


# Reports View
@login_required
def reports(request):
    """Generate various reports"""
    # Date range
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=30)
    
    # Override with user selection
    if request.GET.get('start_date'):
        start_date = datetime.strptime(request.GET.get('start_date'), '%Y-%m-%d').date()
    if request.GET.get('end_date'):
        end_date = datetime.strptime(request.GET.get('end_date'), '%Y-%m-%d').date()
    
    # Sales report
    sales_data = Sale.objects.filter(
        sale_date__date__range=[start_date, end_date]
    ).aggregate(
        total_sales=Sum('total_amount'),
        total_quantity=Sum('quantity_sold'),
        total_profit=Sum(F('quantity_sold') * (F('unit_price') - F('product__buying_price')))
    )
    
    # Top selling products
    top_products = Sale.objects.filter(
        sale_date__date__range=[start_date, end_date]
    ).values('product__name').annotate(
        total_sold=Sum('quantity_sold'),
        total_revenue=Sum('total_amount')
    ).order_by('-total_sold')[:10]
    
    # Low stock products
    low_stock_products = Product.objects.filter(
        quantity_in_stock__lte=F('minimum_stock_level'),
        is_active=True
    )
    
    context = {
        'start_date': start_date,
        'end_date': end_date,
        'sales_data': sales_data,
        'top_products': top_products,
        'low_stock_products': low_stock_products,
    }
    
    return render(request, 'inventory/reports.html', context)


# Export Data
@login_required
def export_data(request):
    """Export data to Excel file"""
    # Create workbook
    output = BytesIO()
    workbook = xlsxwriter.Workbook(output)
    
    # Products worksheet
    products_sheet = workbook.add_worksheet('Products')
    products_header = ['Name', 'Category', 'Buying Price', 'Selling Price', 'Stock', 'Min Level', 'Status']
    
    for col, header in enumerate(products_header):
        products_sheet.write(0, col, header)
    
    products = Product.objects.select_related('category')
    for row, product in enumerate(products, 1):
        products_sheet.write(row, 0, product.name)
        products_sheet.write(row, 1, product.category.name)
        products_sheet.write(row, 2, float(product.buying_price))
        products_sheet.write(row, 3, float(product.selling_price))
        products_sheet.write(row, 4, product.quantity_in_stock)
        products_sheet.write(row, 5, product.minimum_stock_level)
        products_sheet.write(row, 6, 'Active' if product.is_active else 'Inactive')
    
    # Sales worksheet
    sales_sheet = workbook.add_worksheet('Sales')
    sales_header = ['Date', 'Product', 'Quantity', 'Unit Price', 'Total', 'Payment Method']
    
    for col, header in enumerate(sales_header):
        sales_sheet.write(0, col, header)
    
    sales = Sale.objects.select_related('product').order_by('-sale_date')[:1000]  # Last 1000 sales
    for row, sale in enumerate(sales, 1):
        sales_sheet.write(row, 0, sale.sale_date.strftime('%Y-%m-%d %H:%M'))
        sales_sheet.write(row, 1, sale.product.name)
        sales_sheet.write(row, 2, sale.quantity_sold)
        sales_sheet.write(row, 3, float(sale.unit_price))
        sales_sheet.write(row, 4, float(sale.total_amount))
        sales_sheet.write(row, 5, sale.get_payment_method_display())
    
    workbook.close()
    
    # Create response
    output.seek(0)
    response = HttpResponse(output.read(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename=abdi_smart_shop_export_{timezone.now().date()}.xlsx'
    
    return response


# API Views for AJAX calls
@login_required
def api_low_stock_check(request):
    """API endpoint to check low stock products"""
    low_stock_count = Product.objects.filter(
        quantity_in_stock__lte=F('minimum_stock_level'),
        is_active=True
    ).count()
    
    return JsonResponse({'low_stock_count': low_stock_count})


@login_required
def api_dashboard_data(request):
    """API endpoint to refresh dashboard data"""
    total_products = Product.objects.filter(is_active=True).count()
    
    today = timezone.now().date()
    today_sales = Sale.objects.filter(sale_date__date=today).aggregate(
        total=Sum('total_amount')
    )['total'] or 0
    
    low_stock_count = Product.objects.filter(
        quantity_in_stock__lte=F('minimum_stock_level'),
        is_active=True
    ).count()
    
    total_stock_value = Product.objects.filter(is_active=True).aggregate(
        total=Sum(F('quantity_in_stock') * F('buying_price'))
    )['total'] or 0
    
    return JsonResponse({
        'total_products': total_products,
        'today_sales': float(today_sales),
        'low_stock_count': low_stock_count,
        'total_stock_value': float(total_stock_value or 0),
    })


# Category Management Views
@login_required
def category_list(request):
    """List all categories for the user's shop"""
    user_shop = get_user_shop(request.user)
    
    if not user_shop:
        messages.error(request, 'Please register your shop first.')
        return redirect('inventory:shop_registration')
    
    categories = user_shop.categories.all().order_by('name')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        categories = categories.filter(name__icontains=search_query)
    
    context = {
        'shop': user_shop,
        'categories': categories,
        'search_query': search_query,
    }
    return render(request, 'inventory/category_list.html', context)


@login_required
def category_create(request):
    """Create a new category"""
    user_shop = get_user_shop(request.user)
    
    if not user_shop:
        messages.error(request, 'Please register your shop first.')
        return redirect('inventory:shop_registration')
    
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.shop = user_shop
            category.save()
            messages.success(request, f'Category "{category.name}" created successfully.')
            return redirect('inventory:category_list')
    else:
        form = CategoryForm()
    
    context = {
        'shop': user_shop,
        'form': form,
        'title': 'Create New Category'
    }
    return render(request, 'inventory/category_form.html', context)


@login_required
def category_update(request, pk):
    """Update an existing category"""
    user_shop = get_user_shop(request.user)
    
    if not user_shop:
        messages.error(request, 'Please register your shop first.')
        return redirect('inventory:shop_registration')
    
    category = get_object_or_404(Category, pk=pk, shop=user_shop)
    
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, f'Category "{category.name}" updated successfully.')
            return redirect('inventory:category_list')
    else:
        form = CategoryForm(instance=category)
    
    context = {
        'shop': user_shop,
        'form': form,
        'category': category,
        'title': 'Edit Category'
    }
    return render(request, 'inventory/category_form.html', context)


@login_required
def category_delete(request, pk):
    """Delete a category"""
    user_shop = get_user_shop(request.user)
    
    if not user_shop:
        messages.error(request, 'Please register your shop first.')
        return redirect('inventory:shop_registration')
    
    category = get_object_or_404(Category, pk=pk, shop=user_shop)
    
    # Check if category has products
    product_count = category.products.filter(is_active=True).count()
    
    if request.method == 'POST':
        if product_count > 0:
            messages.error(request, f'Cannot delete category "{category.name}" because it has {product_count} active products.')
        else:
            category_name = category.name
            category.delete()
            messages.success(request, f'Category "{category_name}" deleted successfully.')
        return redirect('inventory:category_list')
    
    context = {
        'shop': user_shop,
        'category': category,
        'product_count': product_count,
    }
    return render(request, 'inventory/category_confirm_delete.html', context)


# Supplier Management Views
@login_required
def supplier_list(request):
    """List all suppliers for the user's shop"""
    user_shop = get_user_shop(request.user)
    
    if not user_shop:
        messages.error(request, 'Please register your shop first.')
        return redirect('inventory:shop_registration')
    
    suppliers = user_shop.suppliers.all().order_by('name')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        suppliers = suppliers.filter(
            Q(name__icontains=search_query) | 
            Q(contact_person__icontains=search_query)
        )
    
    context = {
        'shop': user_shop,
        'suppliers': suppliers,
        'search_query': search_query,
    }
    return render(request, 'inventory/supplier_list.html', context)


@login_required
def supplier_create(request):
    """Create a new supplier"""
    user_shop = get_user_shop(request.user)
    
    if not user_shop:
        messages.error(request, 'Please register your shop first.')
        return redirect('inventory:shop_registration')
    
    if request.method == 'POST':
        form = SupplierForm(request.POST)
        if form.is_valid():
            supplier = form.save(commit=False)
            supplier.shop = user_shop
            supplier.save()
            messages.success(request, f'Supplier "{supplier.name}" created successfully.')
            return redirect('inventory:supplier_list')
    else:
        form = SupplierForm()
    
    context = {
        'shop': user_shop,
        'form': form,
        'title': 'Add New Supplier'
    }
    return render(request, 'inventory/supplier_form.html', context)


@login_required
def supplier_update(request, pk):
    """Update an existing supplier"""
    user_shop = get_user_shop(request.user)
    
    if not user_shop:
        messages.error(request, 'Please register your shop first.')
        return redirect('inventory:shop_registration')
    
    supplier = get_object_or_404(Supplier, pk=pk, shop=user_shop)
    
    if request.method == 'POST':
        form = SupplierForm(request.POST, instance=supplier)
        if form.is_valid():
            form.save()
            messages.success(request, f'Supplier "{supplier.name}" updated successfully.')
            return redirect('inventory:supplier_list')
    else:
        form = SupplierForm(instance=supplier)
    
    context = {
        'shop': user_shop,
        'form': form,
        'supplier': supplier,
        'title': 'Edit Supplier'
    }
    return render(request, 'inventory/supplier_form.html', context)


@login_required
def supplier_delete(request, pk):
    """Delete a supplier"""
    user_shop = get_user_shop(request.user)
    
    if not user_shop:
        messages.error(request, 'Please register your shop first.')
        return redirect('inventory:shop_registration')
    
    supplier = get_object_or_404(Supplier, pk=pk, shop=user_shop)
    
    # Check if supplier has products
    product_count = supplier.products.filter(is_active=True).count()
    
    if request.method == 'POST':
        if product_count > 0:
            messages.error(request, f'Cannot delete supplier "{supplier.name}" because it has {product_count} active products.')
        else:
            supplier_name = supplier.name
            supplier.delete()
            messages.success(request, f'Supplier "{supplier_name}" deleted successfully.')
        return redirect('inventory:supplier_list')
    
    context = {
        'shop': user_shop,
        'supplier': supplier,
        'product_count': product_count,
    }
    return render(request, 'inventory/supplier_confirm_delete.html', context)


# Stock Movement Views
@login_required
def stock_movement_list(request):
    """List all stock movements for the user's shop"""
    user_shop = get_user_shop(request.user)
    
    if not user_shop:
        messages.error(request, 'Please register your shop first.')
        return redirect('inventory:shop_registration')
    
    movements = user_shop.stock_movements.all().order_by('-created_at')
    
    # Filter by movement type
    movement_type = request.GET.get('type', '')
    if movement_type:
        movements = movements.filter(movement_type=movement_type)
    
    # Filter by product
    product_id = request.GET.get('product', '')
    if product_id:
        movements = movements.filter(product_id=product_id)
    
    # Pagination
    paginator = Paginator(movements, 20)
    page = request.GET.get('page')
    movements = paginator.get_page(page)
    
    # Get products for filter dropdown
    products = user_shop.products.filter(is_active=True).order_by('name')
    
    context = {
        'shop': user_shop,
        'movements': movements,
        'products': products,
        'movement_type': movement_type,
        'selected_product': product_id,
    }
    return render(request, 'inventory/stock_movement_list.html', context)


@login_required
def stock_adjustment_create(request):
    """Create a new stock adjustment (add or remove stock)"""
    user_shop = get_user_shop(request.user)
    
    if not user_shop:
        messages.error(request, 'Please register your shop first.')
        return redirect('inventory:shop_registration')
    
    if request.method == 'POST':
        form = StockAdjustmentForm(request.POST, shop=user_shop)
        if form.is_valid():
            movement = form.save(commit=False)
            movement.shop = user_shop
            movement.created_by = request.user
            
            # Update product stock
            product = movement.product
            if movement.movement_type == 'stock_in':
                product.quantity_in_stock += movement.quantity
            else:  # stock_out
                if product.quantity_in_stock >= movement.quantity:
                    product.quantity_in_stock -= movement.quantity
                else:
                    form.add_error('quantity', f'Insufficient stock. Available: {product.quantity_in_stock}')
                    context = {
                        'shop': user_shop,
                        'form': form,
                        'products': user_shop.products.filter(is_active=True).order_by('name'),
                    }
                    return render(request, 'inventory/stock_adjustment_form.html', context)
            
            product.save()
            movement.save()
            
            messages.success(request, f'Stock adjustment recorded successfully. {product.name} stock updated.')
            return redirect('inventory:stock_movement_list')
    else:
        form = StockAdjustmentForm(shop=user_shop)
    
    context = {
        'shop': user_shop,
        'form': form,
        'products': user_shop.products.filter(is_active=True).order_by('name'),
    }
    return render(request, 'inventory/stock_adjustment_form.html', context)


# User Profile Management Views
@login_required
def user_profile(request):
    """View user profile"""
    try:
        profile = request.user.userprofile
    except:
        # Create profile if it doesn't exist
        from .models import UserProfile
        profile = UserProfile.objects.create(user=request.user)
    
    user_shop = get_user_shop(request.user)
    
    context = {
        'profile': profile,
        'shop': user_shop,
        'user': request.user,
    }
    return render(request, 'inventory/user_profile.html', context)


@login_required
def user_profile_edit(request):
    """Edit user profile"""
    try:
        profile = request.user.userprofile
    except:
        # Create profile if it doesn't exist
        from .models import UserProfile
        profile = UserProfile.objects.create(user=request.user)
    
    user_shop = get_user_shop(request.user)
    
    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = UserProfileForm(request.POST, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated successfully.')
            return redirect('inventory:user_profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = UserProfileForm(instance=profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'profile': profile,
        'shop': user_shop,
    }
    return render(request, 'inventory/user_profile_edit.html', context)


# Advanced Analytics Views
@login_required
def advanced_analytics(request):
    """Advanced analytics dashboard with predictive insights"""
    from .analytics import AdvancedAnalytics
    
    user_shop = get_user_shop(request.user)
    if not user_shop:
        messages.error(request, 'You must be associated with a shop to view analytics.')
        return redirect('inventory:shop_registration')
    
    # Get analytics data
    context = {
        'shop': user_shop,
        'page_title': 'Advanced Analytics',
    }
    
    return render(request, 'inventory/advanced_analytics.html', context)


@login_required
def api_analytics_data(request):
    """API endpoint for analytics data"""
    from .analytics import AdvancedAnalytics
    
    user_shop = get_user_shop(request.user)
    if not user_shop:
        return JsonResponse({'error': 'No shop associated'}, status=400)
    
    data_type = request.GET.get('type', 'sales_trend')
    days = int(request.GET.get('days', 30))
    
    try:
        if data_type == 'sales_trend':
            data = AdvancedAnalytics.get_sales_trend(user_shop, days)
        elif data_type == 'product_performance':
            data = AdvancedAnalytics.get_product_performance(user_shop, days)
        elif data_type == 'inventory_turnover':
            data = AdvancedAnalytics.get_inventory_turnover(user_shop, days)
        elif data_type == 'category_distribution':
            data = AdvancedAnalytics.get_category_distribution(user_shop)
        elif data_type == 'reorder_predictions':
            data = AdvancedAnalytics.predict_reorder_needs(user_shop, days)
        elif data_type == 'sales_heatmap':
            weeks = int(request.GET.get('weeks', 12))
            data = AdvancedAnalytics.get_sales_heatmap(user_shop, weeks)
        elif data_type == 'supplier_performance':
            data = AdvancedAnalytics.get_supplier_performance(user_shop)
        elif data_type == 'profit_margins':
            data = AdvancedAnalytics.get_profit_margins(user_shop, days)
        else:
            return JsonResponse({'error': 'Invalid data type'}, status=400)
        
        return JsonResponse(data, safe=False)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# Custom Login View
class CustomLoginView(auth_views.LoginView):
    template_name = 'registration/login.html'
    
    def get_success_url(self):
        return '/'