from django.contrib import admin
from .models import Listing, ListingImage

class ListingImageInline(admin.TabularInline):
    model = ListingImage
    extra = 1

@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'title', 'owner', 'price', 'location_latitude', 'location_longitude',
        'phone_number', 'description', 'bought', 'buyer', 'listing_type',
        'created_at','received', 'delivered', 'received_at', 'delivered_at',
    )
    inlines = [ListingImageInline]

    def payment_enabled_users(self, obj):
        return ", ".join([user.username for user in obj.allowed_to_pay.all()])
    payment_enabled_users.short_description = "Payment Enabled Users"
