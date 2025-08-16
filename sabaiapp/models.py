from django.db import models
import uuid
# USER WILL ADD ROOM DETAILS HERE
# PLAN 
# LOCATION LATITUDE 
# LOCATION LONGITUDE
# PRICE PER MONTH
# IMAGES MIN 1 IMAGE MAX 6 IMAGES
# DESCRIPTION
# TITLE
# OWNER
# PHONE NUMBER
# IMAGE SAVING FORMAT : 
# owner_name_id/room_id/image_name_1.jpg

def room_image_path(instance, filename):
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return f"owner_{instance.room.owner}/room_{instance.room.id}/{filename}"

class Room(models.Model):
    location_latitude = models.FloatField()
    location_longitude = models.FloatField()
    price_per_month = models.DecimalField(max_digits=10, decimal_places=2)
    # room_image = models.ImageField(upload_to=room_image_path)
    description = models.TextField()
    title = models.CharField(max_length=255)
    owner = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15)

    def __str__(self):
        return str(self.id)
    
# ALLOW MULTIPLE IMAGES OF SAME ROOM
class RoomImage(models.Model):
    room = models.ForeignKey(Room, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to=room_image_path)

    def __str__(self):
        return f"Image for Room {self.room.id}"