from django.contrib.auth.models import User
from django.db import models
import uuid

def room_image_path(instance, filename):
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return f"owner_{instance.room.owner}/room_{instance.room.id}/{filename}"

class Room(models.Model):
    location_latitude = models.FloatField()
    location_longitude = models.FloatField()
    price_per_month = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    title = models.CharField(max_length=255)
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='rooms_owned',
    )
    phone_number = models.CharField(max_length=15)
    bought = models.BooleanField(default=False)
    buyer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='bought_rooms'
    )
    def __str__(self):
        return str(self.id)
    
# ALLOW MULTIPLE IMAGES OF SAME ROOM
class RoomImage(models.Model):
    room = models.ForeignKey(Room, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to=room_image_path)

    def __str__(self):
        return f"Image for Room {self.room.id}"
    

# RIDER CLASS TO DELIVER PEOPLE WHO BOUGHT TO THE ROOM
# TODO