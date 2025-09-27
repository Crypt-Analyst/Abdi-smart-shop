from django.contrib import admin
from .models import Category, Supplier, Product, Sale, StockMovement


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'created_at']
    search_fields = ['name']


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['name', 'contact_person', 'phone', 'email', 'created_at']
    search_fields = ['name', 'contact_person']
    list_filter = ['created_at']


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'selling_price', 'quantity_in_stock', 'is_low_stock', 'is_active', 'created_at']
    list_filter = ['category', 'supplier', 'is_active', 'created_at']
    search_fields = ['name', 'description', 'barcode']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'category', 'supplier', 'barcode', 'unit')
        }),
        ('Pricing', {
            'fields': ('buying_price', 'selling_price')
        }),
        ('Inventory', {
            'fields': ('quantity_in_stock', 'minimum_stock_level')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Tracking', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ['product', 'quantity_sold', 'unit_price', 'total_amount', 'payment_method', 'sale_date', 'created_by']
    list_filter = ['payment_method', 'sale_date', 'created_by']
    search_fields = ['product__name', 'customer_name', 'customer_phone']
    date_hierarchy = 'sale_date'
    readonly_fields = ['total_amount']


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ['product', 'movement_type', 'quantity', 'unit_cost', 'reference', 'created_at', 'created_by']
    list_filter = ['movement_type', 'created_at', 'created_by']
    search_fields = ['product__name', 'reference']
    date_hierarchy = 'created_at'