from django.contrib import admin
from .models import Listing, ListingImage

class ListingImageInline(admin.TabularInline):
    model = ListingImage
    extra = 1

@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'owner', 'price', 'location_latitude', 'location_longitude','phone_number','description','bought', 'buyer','listing_type')
    inlines = [ListingImageInline]

