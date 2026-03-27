from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings

def send_message_notification(message, car, site_url):
    """
    Send a custom email notification about a new message.
    
    Args:
        message: The Message instance
        car: The Car instance
        site_url: The base URL of the site
    """
    context = {
        'message': message,
        'car': car,
        'site_url': site_url,
    }
    
    # Render HTML content
    html_content = render_to_string('cars/email/message_notification.html', context)
    # Create plain text content
    text_content = strip_tags(html_content)
    
    subject = f'New message about your car: {car.year} {car.brand} {car.model}'
    from_email = settings.EMAIL_HOST_USER
    to_email = car.seller.email
    
    # Create email message
    email = EmailMultiAlternatives(
        subject,
        text_content,
        from_email,
        [to_email]
    )
    
    # Attach HTML content
    email.attach_alternative(html_content, "text/html")
    
    # Send email
    email.send() 