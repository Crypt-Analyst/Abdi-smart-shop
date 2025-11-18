"""
Email Notification System for StockFlow Pro
Handles all email alerts and notifications
"""
from django.core.mail import send_mail, EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Product, Sale, StockMovement, Shop
import logging

logger = logging.getLogger(__name__)


class EmailNotificationService:
    """Service class for handling email notifications"""
    
    @staticmethod
    def send_email(subject, html_content, recipient_list, from_email=None):
        """
        Send HTML email with plain text fallback
        """
        if from_email is None:
            from_email = settings.DEFAULT_FROM_EMAIL
        
        plain_message = strip_tags(html_content)
        
        try:
            msg = EmailMultiAlternatives(
                subject=subject,
                body=plain_message,
                from_email=from_email,
                to=recipient_list
            )
            msg.attach_alternative(html_content, "text/html")
            msg.send()
            logger.info(f"Email sent successfully to {recipient_list}")
            return True
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return False
    
    @staticmethod
    def send_low_stock_alert(product):
        """
        Send alert when product stock is low
        """
        subject = f"⚠️ Low Stock Alert: {product.name}"
        
        context = {
            'product': product,
            'shop': product.shop,
            'stock_level': product.quantity_in_stock,
            'minimum_level': product.minimum_stock_level,
        }
        
        html_content = render_to_string('emails/low_stock_alert.html', context)
        
        # Send to shop owner and managers
        recipients = [product.shop.email]
        
        # Add shop owner email
        if product.shop.userprofile_set.filter(role='shop_owner').exists():
            owner = product.shop.userprofile_set.filter(role='shop_owner').first()
            if owner.user.email:
                recipients.append(owner.user.email)
        
        return EmailNotificationService.send_email(subject, html_content, recipients)
    
    @staticmethod
    def send_new_sale_notification(sale):
        """
        Send notification when a new sale is made
        """
        subject = f"💰 New Sale: {sale.product.name}"
        
        context = {
            'sale': sale,
            'product': sale.product,
            'shop': sale.shop,
            'total_amount': sale.total_amount,
        }
        
        html_content = render_to_string('emails/new_sale_notification.html', context)
        
        recipients = [sale.shop.email]
        
        return EmailNotificationService.send_email(subject, html_content, recipients)
    
    @staticmethod
    def send_daily_sales_report(shop, sales_data):
        """
        Send daily sales summary report
        """
        subject = f"📊 Daily Sales Report - {shop.name}"
        
        context = {
            'shop': shop,
            'sales_data': sales_data,
            'total_sales': sales_data.get('total_sales', 0),
            'total_revenue': sales_data.get('total_revenue', 0),
            'top_products': sales_data.get('top_products', []),
        }
        
        html_content = render_to_string('emails/daily_sales_report.html', context)
        
        recipients = [shop.email]
        
        return EmailNotificationService.send_email(subject, html_content, recipients)
    
    @staticmethod
    def send_stock_movement_alert(stock_movement):
        """
        Send alert for significant stock movements
        """
        subject = f"📦 Stock Movement: {stock_movement.product.name}"
        
        context = {
            'stock_movement': stock_movement,
            'product': stock_movement.product,
            'shop': stock_movement.shop,
        }
        
        html_content = render_to_string('emails/stock_movement_alert.html', context)
        
        recipients = [stock_movement.shop.email]
        
        return EmailNotificationService.send_email(subject, html_content, recipients)
    
    @staticmethod
    def send_welcome_email(shop, owner):
        """
        Send welcome email when a new shop is registered
        """
        subject = f"🎉 Welcome to StockFlow Pro, {shop.name}!"
        
        context = {
            'shop': shop,
            'owner': owner,
        }
        
        html_content = render_to_string('emails/welcome_email.html', context)
        
        recipients = [shop.email, owner.email]
        
        return EmailNotificationService.send_email(subject, html_content, recipients)


# Signal handlers for automatic notifications
@receiver(post_save, sender=Product)
def check_low_stock(sender, instance, created, **kwargs):
    """
    Automatically send low stock alert when product stock is low
    """
    if not created and instance.is_low_stock():
        EmailNotificationService.send_low_stock_alert(instance)


@receiver(post_save, sender=Sale)
def notify_new_sale(sender, instance, created, **kwargs):
    """
    Send notification for new sales (optional, can be disabled for high volume)
    """
    # Uncomment to enable new sale notifications
    # if created:
    #     EmailNotificationService.send_new_sale_notification(instance)
    pass


@receiver(post_save, sender=StockMovement)
def notify_stock_movement(sender, instance, created, **kwargs):
    """
    Send notification for stock movements
    """
    # Uncomment to enable stock movement notifications
    # if created and instance.quantity > 100:  # Only for large movements
    #     EmailNotificationService.send_stock_movement_alert(instance)
    pass
