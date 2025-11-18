"""
Advanced Analytics Module for StockFlow Pro
Provides predictive analytics, trend analysis, and visual insights
"""
from django.db.models import Sum, Count, Avg, F, Q, FloatField, ExpressionWrapper
from django.db.models.functions import TruncDate, TruncMonth, TruncWeek
from django.utils import timezone
from datetime import timedelta, datetime
from decimal import Decimal
import json


class AdvancedAnalytics:
    """Advanced analytics service for data insights"""
    
    @staticmethod
    def get_sales_trend(shop, days=30):
        """
        Calculate sales trend over specified days
        Returns: List of daily sales data
        """
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)
        
        from .models import Sale
        
        daily_sales = Sale.objects.filter(
            shop=shop,
            sale_date__gte=start_date,
            sale_date__lte=end_date
        ).annotate(
            date=TruncDate('sale_date')
        ).values('date').annotate(
            total_sales=Count('id'),
            total_revenue=Sum('total_amount')
        ).order_by('date')
        
        # Fill in missing dates with zeros
        date_range = []
        current_date = start_date.date()
        while current_date <= end_date.date():
            date_range.append(current_date)
            current_date += timedelta(days=1)
        
        sales_dict = {item['date']: item for item in daily_sales}
        
        result = []
        for date in date_range:
            if date in sales_dict:
                result.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'sales': sales_dict[date]['total_sales'],
                    'revenue': float(sales_dict[date]['total_revenue'] or 0)
                })
            else:
                result.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'sales': 0,
                    'revenue': 0
                })
        
        return result
    
    @staticmethod
    def get_product_performance(shop, days=30):
        """
        Analyze product performance metrics
        Returns: Top and bottom performing products
        """
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)
        
        from .models import Sale
        
        products = Sale.objects.filter(
            shop=shop,
            sale_date__gte=start_date,
            sale_date__lte=end_date
        ).values(
            'product__id',
            'product__name',
            'product__category__name'
        ).annotate(
            total_quantity=Sum('quantity_sold'),
            total_revenue=Sum('total_amount'),
            sale_count=Count('id')
        ).order_by('-total_revenue')
        
        return {
            'top_products': list(products[:10]),
            'all_products': list(products)
        }
    
    @staticmethod
    def get_inventory_turnover(shop, days=90):
        """
        Calculate inventory turnover ratio
        Formula: Cost of Goods Sold / Average Inventory Value
        """
        from .models import Product, Sale
        
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)
        
        # Get total sales value (COGS approximation)
        total_sales = Sale.objects.filter(
            shop=shop,
            sale_date__gte=start_date,
            sale_date__lte=end_date
        ).aggregate(
            total=Sum('total_amount')
        )['total'] or 0
        
        # Get average inventory value
        products = Product.objects.filter(shop=shop, is_active=True)
        avg_inventory_value = sum(
            float(p.quantity_in_stock * p.selling_price) for p in products
        )
        
        if avg_inventory_value > 0:
            turnover_ratio = float(total_sales) / avg_inventory_value
        else:
            turnover_ratio = 0
        
        return {
            'turnover_ratio': round(turnover_ratio, 2),
            'total_sales': float(total_sales),
            'avg_inventory_value': avg_inventory_value,
            'days': days
        }
    
    @staticmethod
    def get_category_distribution(shop):
        """
        Get product and sales distribution by category
        """
        from .models import Product, Sale
        
        # Products by category
        products_by_category = Product.objects.filter(
            shop=shop,
            is_active=True
        ).values('category__name').annotate(
            count=Count('id'),
            total_stock=Sum('quantity_in_stock'),
            total_value=Sum(
                ExpressionWrapper(
                    F('quantity_in_stock') * F('selling_price'),
                    output_field=FloatField()
                )
            )
        ).order_by('-count')
        
        # Sales by category (last 30 days)
        end_date = timezone.now()
        start_date = end_date - timedelta(days=30)
        
        sales_by_category = Sale.objects.filter(
            shop=shop,
            sale_date__gte=start_date
        ).values('product__category__name').annotate(
            sales_count=Count('id'),
            revenue=Sum('total_amount')
        ).order_by('-revenue')
        
        return {
            'products': list(products_by_category),
            'sales': list(sales_by_category)
        }
    
    @staticmethod
    def predict_reorder_needs(shop, days_forecast=14):
        """
        Predict which products will need reordering
        Based on average daily sales and current stock
        """
        from .models import Product, Sale
        
        end_date = timezone.now()
        start_date = end_date - timedelta(days=30)
        
        # Calculate average daily sales per product
        daily_sales = Sale.objects.filter(
            shop=shop,
            sale_date__gte=start_date,
            sale_date__lte=end_date
        ).values('product__id', 'product__name').annotate(
            total_sold=Sum('quantity_sold')
        )
        
        reorder_predictions = []
        
        for sale_data in daily_sales:
            product_id = sale_data['product__id']
            try:
                product = Product.objects.get(id=product_id, shop=shop)
                avg_daily_sales = float(sale_data['total_sold']) / 30
                
                # Predict days until stockout
                if avg_daily_sales > 0:
                    days_until_stockout = product.quantity_in_stock / avg_daily_sales
                else:
                    days_until_stockout = 999  # No sales, won't stockout
                
                # If will run out within forecast period, add to reorder list
                if days_until_stockout < days_forecast:
                    reorder_predictions.append({
                        'product_id': product.id,
                        'product_name': product.name,
                        'current_stock': float(product.quantity_in_stock),
                        'avg_daily_sales': round(avg_daily_sales, 2),
                        'days_until_stockout': round(days_until_stockout, 1),
                        'priority': 'high' if days_until_stockout < 7 else 'medium'
                    })
            except Product.DoesNotExist:
                continue
        
        # Sort by priority (soonest stockout first)
        reorder_predictions.sort(key=lambda x: x['days_until_stockout'])
        
        return reorder_predictions
    
    @staticmethod
    def get_sales_heatmap(shop, weeks=12):
        """
        Generate sales heatmap data (day of week vs hour)
        """
        from .models import Sale
        
        end_date = timezone.now()
        start_date = end_date - timedelta(weeks=weeks)
        
        sales = Sale.objects.filter(
            shop=shop,
            sale_date__gte=start_date,
            sale_date__lte=end_date
        ).extra(
            select={
                'hour': 'EXTRACT(HOUR FROM sale_date)',
                'dow': 'EXTRACT(DOW FROM sale_date)'
            }
        ).values('hour', 'dow').annotate(
            count=Count('id')
        )
        
        # Initialize heatmap matrix (7 days x 24 hours)
        heatmap = [[0 for _ in range(24)] for _ in range(7)]
        
        for sale in sales:
            dow = int(sale['dow'])  # 0=Sunday, 6=Saturday
            hour = int(sale['hour'])
            heatmap[dow][hour] = sale['count']
        
        return heatmap
    
    @staticmethod
    def get_supplier_performance(shop):
        """
        Analyze supplier performance metrics
        """
        from .models import Supplier, Product, Sale
        
        suppliers = Supplier.objects.filter(shop=shop, is_active=True)
        performance = []
        
        for supplier in suppliers:
            products = Product.objects.filter(supplier=supplier, is_active=True)
            product_count = products.count()
            
            # Get sales for supplier's products (last 30 days)
            end_date = timezone.now()
            start_date = end_date - timedelta(days=30)
            
            sales_data = Sale.objects.filter(
                product__supplier=supplier,
                sale_date__gte=start_date
            ).aggregate(
                total_revenue=Sum('total_amount'),
                total_sales=Count('id')
            )
            
            performance.append({
                'supplier_name': supplier.name,
                'product_count': product_count,
                'total_revenue': float(sales_data['total_revenue'] or 0),
                'total_sales': sales_data['total_sales'] or 0,
                'avg_revenue_per_product': float(sales_data['total_revenue'] or 0) / product_count if product_count > 0 else 0
            })
        
        performance.sort(key=lambda x: x['total_revenue'], reverse=True)
        return performance
    
    @staticmethod
    def get_profit_margins(shop, days=30):
        """
        Calculate profit margins by product and category
        """
        from .models import Sale
        
        end_date = timezone.now()
        start_date = end_date - timedelta(days=days)
        
        sales = Sale.objects.filter(
            shop=shop,
            sale_date__gte=start_date
        ).select_related('product').all()
        
        product_margins = {}
        
        for sale in sales:
            product = sale.product
            cost = product.cost_price * sale.quantity_sold
            revenue = sale.total_amount
            profit = revenue - cost
            margin = (profit / revenue * 100) if revenue > 0 else 0
            
            if product.id not in product_margins:
                product_margins[product.id] = {
                    'product_name': product.name,
                    'category': product.category.name,
                    'total_revenue': 0,
                    'total_cost': 0,
                    'total_profit': 0
                }
            
            product_margins[product.id]['total_revenue'] += float(revenue)
            product_margins[product.id]['total_cost'] += float(cost)
            product_margins[product.id]['total_profit'] += float(profit)
        
        # Calculate margins
        for product_id, data in product_margins.items():
            if data['total_revenue'] > 0:
                data['profit_margin'] = round(
                    (data['total_profit'] / data['total_revenue']) * 100, 2
                )
            else:
                data['profit_margin'] = 0
        
        return sorted(
            product_margins.values(),
            key=lambda x: x['profit_margin'],
            reverse=True
        )
