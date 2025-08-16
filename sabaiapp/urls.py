from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('room_list/', views.room_list, name='room_list'),
    path('room_detail/<int:room_id>/', views.room_detail, name='room_detail'),
    path('payment/success/<int:room_id>/', views.payment_success, name='payment_success'),
]