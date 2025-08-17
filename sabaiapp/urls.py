from django.urls import path
from . import views

urlpatterns = [
    path('', views.listing_list, name='listing_list'),
    path('add_listings/', views.add_listings, name='add_listings'),
    path('listing_detail/<int:listing_id>/', views.listing_detail, name='listing_detail'),
    path('payment/success/<int:listing_id>/', views.payment_success, name='payment_success'),
    path('signup/', views.user_signup, name='user_signup'),
    path('signin/', views.user_signin, name='user_signin'),
    path('signout/', views.user_signout, name='user_signout'),
    path('user_listings/', views.user_listings, name='user_listings'),
    path('user_payments/', views.user_payments, name='user_payments'),
    path('user_profile/', views.user_profile, name='user_profile'),
]