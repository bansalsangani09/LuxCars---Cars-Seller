from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from .models import Car, Message

class EmailNotification:
    """
    A class to handle different types of email notifications in the car dealing website.
    """
    
    @staticmethod
    def send_html_email(subject, template_name, context, to_email):
        """
        Generic method to send HTML emails.
        
        Args:
            subject (str): Email subject
            template_name (str): Name of the template to use
            context (dict): Context data for the template
            to_email (str): Recipient's email address
        """
        # Render HTML content
        html_content = render_to_string(template_name, context)
        # Create plain text content
        text_content = strip_tags(html_content)
        
        # Create email message
        email = EmailMultiAlternatives(
            subject,
            text_content,
            settings.EMAIL_HOST_USER,
            [to_email]
        )
        
        # Attach HTML content
        email.attach_alternative(html_content, "text/html")
        
        # Send email
        email.send()

    @classmethod
    def send_message_notification(cls, message, car, site_url):
        """
        Send a notification when a new message is received about a car.
        
        Args:
            message (Message): The Message instance
            car (Car): The Car instance
            site_url (str): The base URL of the site
        """
        context = {
            'message': message,
            'car': car,
            'site_url': site_url,
        }
        
        subject = f'New message about your car: {car.year} {car.brand} {car.model}'
        template_name = 'cars/email/message_notification.html'
        
        cls.send_html_email(subject, template_name, context, car.seller.email)

    @classmethod
    def send_car_sold_notification(cls, car, buyer, site_url):
        """
        Send a notification when a car is marked as sold.
        
        Args:
            car (Car): The Car instance
            buyer (User): The buyer's user instance
            site_url (str): The base URL of the site
        """
        context = {
            'car': car,
            'buyer': buyer,
            'site_url': site_url,
        }
        
        subject = f'Your car has been marked as sold: {car.year} {car.brand} {car.model}'
        template_name = 'cars/email/car_sold_notification.html'
        
        cls.send_html_email(subject, template_name, context, car.seller.email)

    @classmethod
    def send_price_update_notification(cls, car, old_price, site_url):
        """
        Send a notification to interested users when a car's price is updated.
        
        Args:
            car (Car): The Car instance
            old_price (decimal): The previous price
            site_url (str): The base URL of the site
        """
        # Get all users who have sent messages about this car
        interested_users = Message.objects.filter(car=car).values_list('sender__email', flat=True).distinct()
        
        context = {
            'car': car,
            'old_price': old_price,
            'new_price': car.price,
            'site_url': site_url,
        }
        
        subject = f'Price Update: {car.year} {car.brand} {car.model}'
        template_name = 'cars/email/price_update_notification.html'
        
        for user_email in interested_users:
            cls.send_html_email(subject, template_name, context, user_email) 