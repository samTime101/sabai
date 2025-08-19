from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_listing_page, name='home_listing_page'),
    path('add_listings/', views.add_listings, name='add_listings'),
    path('listing_detail/<int:listing_id>/', views.listing_detail, name='listing_detail'),
    path('payment/success/<int:listing_id>/', views.payment_success, name='payment_success'),
    path('signup/', views.user_signup, name='user_signup'),
    path('signin/', views.user_signin, name='user_signin'),
    path('signout/', views.user_signout, name='user_signout'),
    path('user_dashboard/<str:section>/', views.user_dashboard, name='user_dashboard'),
    path('user_dashboard/', views.user_dashboard, name='user_dashboard'),
    path('listing_list/', views.listing_list, name='listing_list'),
    path('delete_listing/<int:listing_id>/', views.delete_listing, name='delete_listing'),
    path('listing/<int:listing_id>/confirm-received/', views.confirm_received_listing, name='confirm_received'),
    path('listing/<int:listing_id>/confirm-delivery/', views.confirm_delivery, name='confirm_delivery'),
]