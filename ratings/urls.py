from django.urls import path
from . import views

app_name = 'ratings'

urlpatterns = [
    path('submit/<int:car_id>/', views.submit_rating, name='submit_rating'),
    path('car/<int:car_id>/', views.car_ratings, name='car_ratings'),
    path('detail/<int:rating_id>/', views.rating_detail, name='rating_detail'),
    path('delete/<int:rating_id>/', views.delete_rating, name='delete_rating'),
] 