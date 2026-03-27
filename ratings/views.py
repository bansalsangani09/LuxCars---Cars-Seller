from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.urls import reverse
from .models import Rating
from .forms import RatingForm
from cars.models import Car

@login_required
def submit_rating(request, car_id):
    car = get_object_or_404(Car, id=car_id)
    
    # Prevent sellers from rating their own cars
    if request.user == car.seller:
        messages.error(request, "You cannot rate your own car!")
        return redirect('cars:car_detail', pk=car_id)
    
    # Check if user has already rated this car
    existing_rating = Rating.objects.filter(user=request.user, car=car).first()
    
    if request.method == 'POST':
        form = RatingForm(request.POST, instance=existing_rating)
        if form.is_valid():
            rating = form.save(commit=False)
            rating.user = request.user
            rating.car = car
            rating.save()
            
            messages.success(request, f'Your rating for {car.brand} {car.model} has been submitted!')
            return redirect('cars:car_detail', pk=car_id)
    else:
        form = RatingForm(instance=existing_rating)
    
    return render(request, 'ratings/submit_rating.html', {
        'form': form,
        'car': car,
        'existing_rating': existing_rating
    })

@login_required
def car_ratings(request, car_id):
    car = get_object_or_404(Car, id=car_id)
    ratings = Rating.objects.filter(car=car).order_by('-created_at')
    
    return render(request, 'ratings/car_ratings.html', {
        'car': car,
        'ratings': ratings
    })

@login_required
def rating_detail(request, rating_id):
    rating = get_object_or_404(Rating, id=rating_id)
    return render(request, 'ratings/rating_detail.html', {'rating': rating})

@login_required
def delete_rating(request, rating_id):
    rating = get_object_or_404(Rating, id=rating_id)
    if request.user == rating.user:
        car = rating.car
        rating.delete()
        messages.success(request, 'Your rating has been deleted successfully.')
        return redirect('cars:car_detail', pk=car.id)
    else:
        messages.error(request, 'You can only delete your own ratings!')
        return redirect('ratings:rating_detail', rating_id=rating_id)
