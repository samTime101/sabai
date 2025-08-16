from django.contrib import admin
from .models import Room, RoomImage

class RoomImageInline(admin.TabularInline):
    model = RoomImage
    extra = 1 

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'owner', 'price_per_month', 'location_latitude', 'location_longitude','phone_number','description','bought', 'buyer')
    inlines = [RoomImageInline]

