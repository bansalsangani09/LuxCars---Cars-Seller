from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.core.paginator import Paginator
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q
from .models import Car, CarPhoto, Message, User
from .forms import CarForm, MessageForm, UserContactForm
from .utils import send_message_notification
from .email import EmailNotification

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created successfully! You can now login.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

from django.db.models import Count

def home(request):
    cars = Car.objects.filter(is_sold=False).order_by('-created_at')
    
    # Base query for counts (unfiltered by the criteria being counted)
    fuel_type_counts = Car.objects.filter(is_sold=False).values('fuel_type').annotate(count=Count('id'))
    fuel_counts_dict = {item['fuel_type']: item['count'] for item in fuel_type_counts}
    
    # Get unique values for other dropdowns
    brands = Car.objects.filter(is_sold=False).values_list('brand', flat=True).distinct().order_by('brand')
    locations = Car.objects.filter(is_sold=False).values_list('location', flat=True).distinct().order_by('location')
    transmissions = Car.objects.filter(is_sold=False).values_list('transmission', flat=True).distinct().order_by('transmission')
    
    # Get min/max for ranges to initialize sliders if needed
    all_years = Car.objects.filter(is_sold=False).values_list('year', flat=True)
    min_db_year = min(all_years) if all_years else 2000
    max_db_year = max(all_years) if all_years else 2024
    
    all_mileages = Car.objects.filter(is_sold=False).values_list('mileage', flat=True)
    max_db_mileage = max(all_mileages) if all_mileages else 200000

    all_prices = Car.objects.filter(is_sold=False).values_list('price', flat=True)
    max_db_price = max(all_prices) if all_prices else 1000000

    # Apply filters
    brand = request.GET.get('brand')
    location = request.GET.get('location')
    transmission = request.GET.get('transmission')
    
    selected_fuel_types = request.GET.getlist('fuel_type')
    
    # Helper to get numeric values safely
    def get_num(key, default):
        val = request.GET.get(key)
        if val and val.strip():
            try:
                return int(val)
            except ValueError:
                return default
        return default

    min_year = get_num('min_year', min_db_year)
    max_year = get_num('max_year', max_db_year)
    
    min_mileage = get_num('min_mileage', 0)
    max_mileage = get_num('max_mileage', max_db_mileage)
    
    min_price = get_num('min_price', 0)
    max_price = get_num('max_price', max_db_price)
    
    min_rating = request.GET.get('min_rating')
    
    if brand:
        cars = cars.filter(brand=brand)
    if location:
        cars = cars.filter(location=location)
    if transmission:
        cars = cars.filter(transmission=transmission)
    if selected_fuel_types:
        cars = cars.filter(fuel_type__in=selected_fuel_types)
    
    # Range filters
    cars = cars.filter(year__gte=min_year, year__lte=max_year)
    cars = cars.filter(mileage__gte=min_mileage, mileage__lte=max_mileage)
    cars = cars.filter(price__gte=min_price, price__lte=max_price)
    
    if min_rating:
        cars = cars.filter(average_rating__gte=min_rating)
    
    paginator = Paginator(cars, 9)
    page = request.GET.get('page')
    cars = paginator.get_page(page)
    
    return render(request, 'cars/home.html', {
        'cars': cars,
        'brands': brands,
        'locations': locations,
        'transmissions': transmissions,
        'fuel_counts': fuel_counts_dict,
        'min_db_year': min_db_year,
        'max_db_year': max_db_year,
        'max_db_mileage': max_db_mileage,
        'max_db_price': max_db_price,
        'selected_fuel_types': selected_fuel_types,
        'fuel_choices': Car.FUEL_CHOICES
    })

@login_required
def car_create(request):
    if request.method == 'POST':
        car_form = CarForm(request.POST, request.FILES)
        if car_form.is_valid():
            car = car_form.save(commit=False)
            car.seller = request.user
            car.save()
            
            # Handle additional photos
            for photo in request.FILES.getlist('additional_photos'):
                CarPhoto.objects.create(car=car, photo=photo)
            
            messages.success(request, 'Your car has been listed successfully!')
            return redirect('cars:car_detail', pk=car.pk)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        car_form = CarForm()
    
    return render(request, 'cars/car_form.html', {
        'form': car_form,
        'car': None  # Explicitly set to None for new car creation
    })

def car_detail(request, pk):
    car = get_object_or_404(Car, pk=pk)
    is_owner = request.user.is_authenticated and request.user == car.seller
    
    if request.method == 'POST' and request.user.is_authenticated and not is_owner:
        contact_form = UserContactForm(request.POST)
        if contact_form.is_valid():
            # Create a message with the contact form data
            message = Message.objects.create(
                sender=request.user,
                receiver=car.seller,
                car=car,
                subject=f"Inquiry about {car.year} {car.brand} {car.model}",
                message=f"""
                Name: {contact_form.cleaned_data['name']}
                Email: {contact_form.cleaned_data['email']}
                Phone: {contact_form.cleaned_data['phone']}
                
                Message:
                {contact_form.cleaned_data['message']}
                """
            )
            
            # Get the site URL
            site_url = request.build_absolute_uri('/').rstrip('/')
            
            # Send email notification
            try:
                EmailNotification.send_message_notification(message, car, site_url)
                messages.success(request, 'Your message has been sent! The seller will contact you soon.')
            except Exception as e:
                messages.warning(request, 'Your message was sent but email notification failed.')
            
            return redirect('cars:car_detail', pk=pk)
    else:
        contact_form = UserContactForm()
        if request.user.is_authenticated:
            # Pre-fill the form with user's information
            contact_form.initial = {
                'name': request.user.get_full_name() or request.user.username,
                'email': request.user.email
            }
    
    return render(request, 'cars/car_detail.html', {
        'car': car,
        'contact_form': contact_form,
        'is_owner': is_owner
    })

@login_required
def my_listings(request):
    cars = Car.objects.filter(seller=request.user).order_by('-created_at')
    return render(request, 'cars/my_listings.html', {'cars': cars})

@login_required
def my_messages(request):
    # Get received messages
    received_messages = Message.objects.filter(receiver=request.user).order_by('-created_at')
    
    # Get sent messages
    sent_messages = Message.objects.filter(sender=request.user).order_by('-created_at')
    
    # Mark received messages as read
    received_messages.filter(is_read=False).update(is_read=True)
    
    context = {
        'received_messages': received_messages,
        'sent_messages': sent_messages,
    }
    
    return render(request, 'cars/messages.html', context)

@login_required
def car_edit(request, pk):
    car = get_object_or_404(Car, pk=pk, seller=request.user)
    old_price = car.price  # Store old price for notification
    
    if request.method == 'POST':
        form = CarForm(request.POST, request.FILES, instance=car)
        if form.is_valid():
            car = form.save()
            
            # Handle main photo if provided
            if 'main_photo' in request.FILES:
                car.main_photo = request.FILES['main_photo']
                car.save()
            
            # Send price update notification if price changed
            if car.price != old_price:
                site_url = request.build_absolute_uri('/').rstrip('/')
                try:
                    EmailNotification.send_price_update_notification(car, old_price, site_url)
                except Exception as e:
                    messages.warning(request, 'Car updated but price update notification failed.')
            
            messages.success(request, 'Your car listing has been updated!')
            return redirect('cars:car_detail', pk=pk)
    else:
        form = CarForm(instance=car)
    
    return render(request, 'cars/car_form.html', {
        'form': form,
        'car': car
    })

@login_required
def car_delete(request, pk):
    car = get_object_or_404(Car, pk=pk, seller=request.user)
    if request.method == 'POST':
        car.delete()
        messages.success(request, 'Your car listing has been deleted.')
        return redirect('cars:my_listings')
    return redirect('cars:car_detail', pk=pk)

@login_required
def mark_as_sold(request, pk):
    car = get_object_or_404(Car, pk=pk, seller=request.user)
    buyer = request.user  # You might want to modify this based on your requirements
    
    if request.method == 'POST':
        car.is_sold = True
        car.save()
        
        # Send sold notification
        site_url = request.build_absolute_uri('/').rstrip('/')
        try:
            EmailNotification.send_car_sold_notification(car, buyer, site_url)
            messages.success(request, 'Car has been marked as sold!')
        except Exception as e:
            messages.warning(request, 'Car marked as sold but notification failed.')
        
        return redirect('cars:my_listings')
    
    return redirect('cars:car_detail', pk=pk)

@login_required
def send_message(request, username):
    receiver = get_object_or_404(User, username=username)
    
    # Don't allow sending messages to yourself
    if receiver == request.user:
        messages.error(request, "You cannot send messages to yourself.")
        return redirect('cars:messages')
    
    if request.method == 'POST':
        subject = request.POST.get('subject')
        message_text = request.POST.get('message')
        
        if subject and message_text:
            # Create the message
            message = Message.objects.create(
                sender=request.user,
                receiver=receiver,
                subject=subject,
                message=message_text
            )
            
            messages.success(request, f'Message sent to {receiver.username} successfully!')
            return redirect('cars:messages')
        else:
            messages.error(request, 'Please fill in both subject and message.')
    
    return render(request, 'cars/send_message.html', {
        'receiver': receiver
    })

def search(request):
    query = request.GET.get('q', '')
    if query:
        cars = Car.objects.filter(
            Q(brand__icontains=query) |
            Q(model__icontains=query) |
            Q(description__icontains=query) |
            Q(location__icontains=query) |
            Q(fuel_type__icontains=query) |
            Q(transmission__icontains=query)
        ).filter(is_sold=False).order_by('-created_at')
    else:
        cars = Car.objects.filter(is_sold=False).order_by('-created_at')
    
    paginator = Paginator(cars, 9)
    page = request.GET.get('page')
    cars = paginator.get_page(page)
    
    return render(request, 'cars/search_results.html', {
        'cars': cars,
        'query': query
    })

