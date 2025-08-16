from django.contrib import admin

from .models import Room

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'owner', 'price_per_month', 'location_latitude', 'location_longitude','phone_number','description','room_image')
