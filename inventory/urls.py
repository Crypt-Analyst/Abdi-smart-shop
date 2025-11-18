from django.urls import path, include
from django.contrib.auth import views as auth_views
from . import views

app_name = 'inventory'

urlpatterns = [
    # Dashboard
    path('', views.dashboard, name='dashboard'),
    
    # Authentication
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # Products
    path('products/', views.product_list, name='product_list'),
    path('products/create/', views.product_create, name='product_create'),
    path('products/<int:pk>/', views.product_detail, name='product_detail'),
    path('products/<int:pk>/edit/', views.product_update, name='product_update'),
    path('products/<int:pk>/delete/', views.product_delete, name='product_delete'),
    
    # Sales
    path('sales/', views.sale_list, name='sale_list'),
    path('sales/create/', views.sale_create, name='sale_create'),
    
    # Reports
    path('reports/', views.reports, name='reports'),
    path('export/', views.export_data, name='export_data'),
    
    # Multi-tenant Views
    path('register-shop/', views.shop_registration, name='shop_registration'),
    path('super-admin/', views.super_admin_dashboard, name='super_admin_dashboard'),
    path('shop-details/<int:shop_id>/', views.shop_details, name='shop_details'),
    
    # Categories
    path('categories/', views.category_list, name='category_list'),
    path('categories/create/', views.category_create, name='category_create'),
    path('categories/<int:pk>/edit/', views.category_update, name='category_update'),
    path('categories/<int:pk>/delete/', views.category_delete, name='category_delete'),
    
    # Suppliers
    path('suppliers/', views.supplier_list, name='supplier_list'),
    path('suppliers/create/', views.supplier_create, name='supplier_create'),
    path('suppliers/<int:pk>/edit/', views.supplier_update, name='supplier_update'),
    path('suppliers/<int:pk>/delete/', views.supplier_delete, name='supplier_delete'),
    
    # Stock Movements
    path('stock-movements/', views.stock_movement_list, name='stock_movement_list'),
    path('stock-adjustment/', views.stock_adjustment_create, name='stock_adjustment_create'),
    
    # User Profile
    path('profile/', views.user_profile, name='user_profile'),
    path('profile/edit/', views.user_profile_edit, name='user_profile_edit'),
    
    # Advanced Analytics
    path('analytics/', views.advanced_analytics, name='advanced_analytics'),
    path('api/analytics-data/', views.api_analytics_data, name='api_analytics_data'),
    
    # API endpoints
    path('api/low-stock-check/', views.api_low_stock_check, name='api_low_stock_check'),
    path('api/dashboard-data/', views.api_dashboard_data, name='api_dashboard_data'),
]