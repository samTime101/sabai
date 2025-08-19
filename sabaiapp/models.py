from django.contrib.auth.models import User
from django.db import models
import uuid
from django.core.validators import MinValueValidator, MaxValueValidator
# CODE FORMATTED ON AUGUST 19
# I FORMATTED PAYMENT MODEL
# ADDED REFUND MODEL THAT'S IT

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
    # MIN PRICE 10 , MAX PRICE 10k
    price = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[MinValueValidator(10), MaxValueValidator(10000)],
    )
    description = models.TextField()
    title = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='listings_owned',
    )
    phone_number = models.CharField(max_length=15)
    bought = models.BooleanField(default=False)
    # --------------------------- DELIVERY INFO ---------------------------
    received = models.BooleanField(default=False)
    delivered = models.BooleanField(default=False)
    received_at = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    # -------------------DELETED INFO-------------------
    deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    # ------------------------------------------------------------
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

# -------------------------------------OLD PAYMENT MODEL-----------------------------------
# class Payment(models.Model):
#     id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

#     listing = models.ForeignKey(Listing, related_name="payments_listings", on_delete=models.CASCADE)
#     sender = models.ForeignKey(User, related_name="payments_sender", on_delete=models.CASCADE)

#     amount = models.DecimalField(max_digits=10, decimal_places=2)

#     # Gateway info
#     provider = models.CharField(max_length=50)  # 'esewa', 'khalti', 'stripe', etc.
#     signature = models.TextField(null=False, blank=False, unique=True)  #hased and converted to base64, rn just hashed
#     payload = models.JSONField(null=True, blank=True)  # full JSON from eSewa/Stripe (very useful!)
#     created_at = models.DateTimeField(auto_now_add=True)
#     def __str__(self):
#         return f"{self.sender.username} → {self.listing.title}({self.provider}))"
    

class Payment(models.Model):
    class PaymentStatus(models.TextChoices):
        PENDING = "pending"
        VERIFIED = "verified"
        RELEASED = "released"
        REFUNDED = "refunded"
        FAILED = "failed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    listing = models.ForeignKey(Listing, related_name="payments", on_delete=models.CASCADE)
    sender = models.ForeignKey(User, related_name="payments_sent", on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status =  models.CharField(max_length=10, choices=PaymentStatus.choices, default=PaymentStatus.PENDING)
    provider = models.CharField(max_length=50)  
    signature = models.TextField(unique=True)
    payload = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender.username} → {self.listing.title} ({self.status})"


class Refund(models.Model):
    payment = models.ForeignKey(Payment, related_name='refunds', on_delete=models.CASCADE)
    reason = models.TextField(null=True, blank=True) 
    refund_requested = models.BooleanField(default=True)
    refund_approved = models.BooleanField(default=False)
    refund_done = models.BooleanField(default=False)
    user_refund_confirmation = models.BooleanField(default=False)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Refund {self.amount} for {self.payment.sender.username} ({self.payment.listing.title})"