from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from .models import Shop, UserProfile, Category, Supplier, Product, Sale, StockMovement


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description', 'get_product_count', 'created_at']
    search_fields = ['name', 'description']
    list_filter = ['created_at']
    readonly_fields = ['created_at']
    
    def get_product_count(self, obj):
        return obj.product_set.count()
    get_product_count.short_description = 'Products'


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['name', 'contact_person', 'phone', 'email', 'get_product_count', 'current_balance', 'created_at']
    search_fields = ['name', 'contact_person', 'phone', 'email']
    list_filter = ['created_at']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'contact_person', 'phone', 'email')
        }),
        ('Address', {
            'fields': ('address',)
        }),
        ('Financial', {
            'fields': ('credit_limit', 'current_balance')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def get_product_count(self, obj):
        return obj.product_set.count()
    get_product_count.short_description = 'Products Supplied'


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'supplier', 'get_selling_price', 'quantity_in_stock', 'get_stock_status', 'is_active', 'created_at']
    list_filter = ['category', 'supplier', 'is_active', 'created_at']
    search_fields = ['name', 'description', 'barcode']
    readonly_fields = ['created_at', 'updated_at', 'get_profit_margin', 'get_stock_value']
    list_editable = ['is_active']
    autocomplete_fields = ['category', 'supplier']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'category', 'supplier', 'barcode', 'unit')
        }),
        ('Pricing', {
            'fields': ('buying_price', 'selling_price', 'get_profit_margin')
        }),
        ('Inventory', {
            'fields': ('quantity_in_stock', 'minimum_stock_level', 'get_stock_value')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Tracking', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def get_selling_price(self, obj):
        return f"KES {obj.selling_price:,.2f}"
    get_selling_price.short_description = 'Selling Price'
    get_selling_price.admin_order_field = 'selling_price'

    def get_stock_status(self, obj):
        if obj.is_low_stock():
            return format_html('<span style="color: red; font-weight: bold;">Low Stock</span>')
        elif obj.quantity_in_stock == 0:
            return format_html('<span style="color: red; font-weight: bold;">Out of Stock</span>')
        else:
            return format_html('<span style="color: green;">In Stock</span>')
    get_stock_status.short_description = 'Stock Status'

    def get_profit_margin(self, obj):
        if obj.buying_price and obj.selling_price and obj.buying_price > 0:
            margin = ((obj.selling_price - obj.buying_price) / obj.buying_price) * 100
            return f"{margin:.1f}%"
        return "N/A"
    get_profit_margin.short_description = 'Profit Margin'

    def get_stock_value(self, obj):
        value = obj.quantity_in_stock * (obj.buying_price or 0)
        return f"KES {value:,.2f}"
    get_stock_value.short_description = 'Stock Value'

    actions = ['mark_as_active', 'mark_as_inactive', 'adjust_low_stock']

    def mark_as_active(self, request, queryset):
        queryset.update(is_active=True)
        self.message_user(request, f'{queryset.count()} products marked as active.')
    mark_as_active.short_description = "Mark selected products as active"

    def mark_as_inactive(self, request, queryset):
        queryset.update(is_active=False)
        self.message_user(request, f'{queryset.count()} products marked as inactive.')
    mark_as_inactive.short_description = "Mark selected products as inactive"


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ['product', 'customer_name', 'quantity_sold', 'get_unit_price', 'get_total_amount', 'payment_method', 'sale_date', 'created_by']
    list_filter = ['payment_method', 'sale_date', 'created_by', 'product__category']
    search_fields = ['product__name', 'customer_name', 'customer_phone', 'receipt_number']
    date_hierarchy = 'sale_date'
    readonly_fields = ['total_amount']
    autocomplete_fields = ['product']
    
    fieldsets = (
        ('Sale Information', {
            'fields': ('product', 'quantity_sold', 'unit_price', 'total_amount')
        }),
        ('Customer Information', {
            'fields': ('customer_name', 'customer_phone')
        }),
        ('Payment & Receipt', {
            'fields': ('payment_method', 'receipt_number', 'sale_date')
        }),
        ('Additional Information', {
            'fields': ('notes', 'created_by'),
            'classes': ('collapse',)
        })
    )

    def get_unit_price(self, obj):
        return f"KES {obj.unit_price:,.2f}"
    get_unit_price.short_description = 'Unit Price'
    get_unit_price.admin_order_field = 'unit_price'

    def get_total_amount(self, obj):
        return f"KES {obj.total_amount:,.2f}"
    get_total_amount.short_description = 'Total Amount'
    get_total_amount.admin_order_field = 'total_amount'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('product', 'created_by')


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ['product', 'movement_type', 'quantity', 'get_unit_cost', 'get_total_value', 'reference', 'created_at', 'created_by']
    list_filter = ['movement_type', 'created_at', 'created_by', 'product__category']
    search_fields = ['product__name', 'reference', 'notes']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']
    autocomplete_fields = ['product']
    
    fieldsets = (
        ('Movement Information', {
            'fields': ('product', 'movement_type', 'quantity', 'unit_cost')
        }),
        ('Reference & Notes', {
            'fields': ('reference', 'notes')
        }),
        ('Tracking', {
            'fields': ('created_by', 'created_at'),
            'classes': ('collapse',)
        })
    )

    def get_unit_cost(self, obj):
        if obj.unit_cost:
            return f"KES {obj.unit_cost:,.2f}"
        return "N/A"
    get_unit_cost.short_description = 'Unit Cost'
    get_unit_cost.admin_order_field = 'unit_cost'

    def get_total_value(self, obj):
        if obj.unit_cost:
            total = obj.quantity * obj.unit_cost
            return f"KES {total:,.2f}"
        return "N/A"
    get_total_value.short_description = 'Total Value'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('product', 'created_by')


# Shop Administration
@admin.register(Shop)
class ShopAdmin(admin.ModelAdmin):
    list_display = ['name', 'owner_name', 'city', 'county', 'phone', 'plan_type', 'is_active', 'created_at']
    list_filter = ['is_active', 'plan_type', 'county', 'country', 'created_at']
    search_fields = ['name', 'owner_name', 'phone', 'email', 'city']
    readonly_fields = ['created_at', 'updated_at']
    list_editable = ['is_active', 'plan_type']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'owner_name', 'business_type')
        }),
        ('Contact Information', {
            'fields': ('phone', 'email', 'website')
        }),
        ('Location', {
            'fields': ('address', 'city', 'county', 'country', 'postal_code')
        }),
        ('Business Registration', {
            'fields': ('business_registration_number', 'tax_number', 'license_number'),
            'classes': ('collapse',)
        }),
        ('Branding & Settings', {
            'fields': ('logo', 'primary_color', 'secondary_color', 'currency', 'timezone')
        }),
        ('Plan & Status', {
            'fields': ('plan_type', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related()


# User Profile Administration
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'get_user_email', 'shop', 'role', 'phone', 'get_permissions', 'created_at']
    list_filter = ['role', 'shop', 'can_view_reports', 'can_manage_inventory', 'can_manage_users', 'created_at']
    search_fields = ['user__username', 'user__email', 'user__first_name', 'user__last_name', 'phone', 'shop__name']
    readonly_fields = ['created_at', 'updated_at']
    autocomplete_fields = ['user', 'shop']
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'shop', 'role', 'phone', 'avatar')
        }),
        ('Permissions', {
            'fields': ('can_view_reports', 'can_manage_inventory', 'can_manage_users', 'can_manage_settings'),
            'description': 'Super administrators automatically have all permissions.'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    def get_user_email(self, obj):
        return obj.user.email
    get_user_email.short_description = 'Email'
    get_user_email.admin_order_field = 'user__email'

    def get_permissions(self, obj):
        permissions = []
        if obj.can_view_reports: permissions.append('Reports')
        if obj.can_manage_inventory: permissions.append('Inventory')
        if obj.can_manage_users: permissions.append('Users')
        if obj.can_manage_settings: permissions.append('Settings')
        if obj.is_super_admin: permissions = ['All (Super Admin)']
        return ', '.join(permissions) if permissions else 'None'
    get_permissions.short_description = 'Permissions'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'shop')


# Extend User Admin to show profile information
class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    fields = ('shop', 'role', 'phone', 'avatar', 'can_view_reports', 'can_manage_inventory', 'can_manage_users', 'can_manage_settings')


class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_shop', 'get_role', 'is_staff', 'is_active', 'date_joined')
    list_filter = BaseUserAdmin.list_filter + ('userprofile__role', 'userprofile__shop')

    def get_shop(self, obj):
        try:
            return obj.userprofile.shop.name if obj.userprofile.shop else 'No Shop'
        except UserProfile.DoesNotExist:
            return 'No Profile'
    get_shop.short_description = 'Shop'

    def get_role(self, obj):
        try:
            return obj.userprofile.get_role_display()
        except UserProfile.DoesNotExist:
            return 'No Profile'
    get_role.short_description = 'Role'


# Re-register UserAdmin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)


# Custom Admin Site Configuration
admin.site.site_header = "StockFlow Pro Administration"
admin.site.site_title = "StockFlow Pro Admin"
admin.site.index_title = "Welcome to StockFlow Pro Administration"