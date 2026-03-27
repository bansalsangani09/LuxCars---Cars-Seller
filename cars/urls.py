from django.urls import path
from . import views

app_name = 'cars'

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('car/new/', views.car_create, name='car_create'),
    path('car/<int:pk>/', views.car_detail, name='car_detail'),
    path('car/<int:pk>/edit/', views.car_edit, name='car_edit'),
    path('car/<int:pk>/delete/', views.car_delete, name='car_delete'),
    path('car/<int:pk>/mark-as-sold/', views.mark_as_sold, name='mark_as_sold'),
    path('my-listings/', views.my_listings, name='my_listings'),
    path('messages/', views.my_messages, name='messages'),
    path('messages/send/<str:username>/', views.send_message, name='send_message'),
    path('search/', views.search, name='search'),
] 