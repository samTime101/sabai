from django.urls import path
from . import views

urlpatterns = [
    path('', views.room_list, name='room_list'),
    path('add_rooms/', views.add_rooms, name='add_rooms'),
    # path('room_list/', views.room_list, name='room_list'),
    path('room_detail/<int:room_id>/', views.room_detail, name='room_detail'),
    path('payment/success/<int:room_id>/', views.payment_success, name='payment_success'),
    path('signup/', views.user_signup, name='user_signup'),
    path('signin/', views.user_signin, name='user_signin'),
    path('signout/', views.user_signout, name='user_signout'),
]