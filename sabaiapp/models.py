from django.contrib.auth.models import User
from django.db import models
import uuid

# CODE FORMATTED ON AUGUST 17


def listing_image_path(instance, filename):
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return f"owner_{instance.listing.owner.id}/listing_{instance.listing.id}/{filename}"


class Listing(models.Model):
    class Listing_Type(models.TextChoices):
        BOOKS = 'books'
        ROOMS = 'rooms'
    location_latitude = models.FloatField()
    location_longitude = models.FloatField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    title = models.CharField(max_length=255)
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='listings_owned',
    )
    phone_number = models.CharField(max_length=15)
    bought = models.BooleanField(default=False)
    allowed_to_pay = models.ManyToManyField(
        User,
        related_name='allowed_to_pay_listings',
        blank=True
    )
    buyer = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='bought_listings'
    )
    listing_type = models.CharField(
        max_length=10,
        choices=Listing_Type.choices,
        null=False,
        blank=False,
    )
    def __str__(self):
        return str(self.id)
    
# ALLOW MULTIPLE IMAGES OF SAME ROOM
class ListingImage(models.Model):
    listing = models.ForeignKey(Listing, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to=listing_image_path)

    def __str__(self):
        return f"{self.listing.id}"
