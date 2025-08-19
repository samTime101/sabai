from decimal import Decimal
from django.shortcuts import render , get_object_or_404 , redirect
from .models import Listing, ListingImage, Payment
from django.contrib import messages
import base64, json
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login , logout
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.utils import timezone
from django.http import HttpResponseForbidden
from django.views.decorators.http import require_POST

@csrf_exempt
def payment_success(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id)

    b64_data = request.GET.get("data")
    if not b64_data:
        messages.error(request, "No payment data received")
        return redirect("listing_detail", listing_id=listing.id)

    try:
        decoded = base64.b64decode(b64_data).decode("utf-8")
        data = json.loads(decoded)
    except Exception as e:
        messages.error(request, f"Payment response error: {e}")
        return redirect("listing_detail", listing_id=listing.id)

    if request.user.is_authenticated:
        try:
            status = Payment.PaymentStatus.VERIFIED if data.get("status") == "COMPLETE" else Payment.PaymentStatus.FAILED

            payment = Payment.objects.create(
                listing=listing,
                sender=request.user,
                amount=data.get("total_amount"),
                provider="esewa",
                signature=data.get("signature") or data.get("transaction_code"),
                payload=data,
                status=status,
            )

            if status == Payment.PaymentStatus.VERIFIED:
                listing.bought = True
                listing.buyer = request.user
                listing.save()
                messages.success(request, "Payment successful and verified!")
            else:
                messages.error(request, "Payment failed.")

        except Exception as e:
            messages.warning(request, f"Payment already recorded or error: {e}")
    else:
        messages.error(request, "Payment verification failed - please log in.")

    return redirect("listing_detail", listing_id=listing.id)

@login_required
def add_listings(request):
    listings = Listing.objects.all()
    listing_choices = Listing.Listing_Type.choices

    if request.method == 'POST' and 'add-listing' in request.POST:
        title = request.POST.get('title')
        owner = request.user
        price = Decimal(request.POST.get('price'))
        location_latitude = Decimal(request.POST.get('location_latitude'))
        location_longitude = Decimal(request.POST.get('location_longitude'))
        phone_number = request.POST.get('phone_number')
        description = request.POST.get('description')
        listing_type = request.POST.get('listing_type')

        if listing_type not in dict(listing_choices):
            messages.error(request, 'INVALID LISTING TYPE')
            return redirect('add_listings')

        listing = Listing.objects.create(
            title=title,
            owner=owner,
            price=price,
            listing_type=listing_type,
            location_latitude=location_latitude,
            location_longitude=location_longitude,
            phone_number=phone_number,
            description=description
        )

        for image in request.FILES.getlist('listing_image'):
            ListingImage.objects.create(listing=listing, image=image)

        messages.success(request, 'LISTING ADDED SUCCESSFULLY')
        return redirect('add_listings')

    context = {'listings': listings, 'listing_choices': listing_choices}
    return render(request, 'add_listings.html', context=context)

@login_required
def home_listing_page(request):
    # WE HAVE TO MAKE SURE ONLY NON DELETED LISTINGS ARE SHOWN
    listings = Listing.objects.filter(deleted=False)
    context = {'listings': listings, 'user': request.user}
    return render(request, 'home_listing_page.html', context=context)

@login_required(login_url='user_signin')
def listing_detail(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id, deleted=False)
    context = {'listing': listing , 'user' : request.user}
    return render(request, 'listing_details.html', context=context)



def user_signup(request):
    if request.user.is_authenticated:
        messages.error(request, 'YOU ARE ALREADY LOGGED IN')
        return redirect('add_listings')

    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        User.objects.create_user(username=username, email=email, password=password)
        messages.success(request, 'ACCOUNT CREATED SUCCESSFULLY')
        return redirect('user_signin')

    return render(request, 'signup.html')


def user_signin(request):
    if request.method == 'POST' and 'signin' in request.POST:
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
            user_obj = User.objects.get(email=email)
            # AUTHENTICATE USER USING EMAIL AND PASSWORD
            user = authenticate(request, username=user_obj.username, password=password)

            if user is not None:
                login(request, user)
                # messages.success(request, 'LOGIN SUCCESSFUL')
                return redirect('home_listing_page')
            else:
                messages.error(request, 'INVALID EMAIL OR PASSWORD.')
        except User.DoesNotExist:
            messages.error(request, 'INVALID EMAIL OR PASSWORD.')

    return render(request, 'signin.html')


@login_required
def user_signout(request):
    logout(request)
    messages.success(request, 'LOGGED OUT SUCCESSFULLY')
    return redirect('user_signin')

@login_required
def user_dashboard(request, section="profile"):
    template_map = {
        "profile": "user_dashboard/profile.html",
        "listings": "user_dashboard/listings.html",
        "rents": "user_dashboard/rents.html",
        "payments": "user_dashboard/payments.html",
    }

    context = {}
    user = request.user

    if section == "profile":
        context.update({
            "user": user,
            "listings_count": Listing.objects.filter(owner=user, deleted=False).count(),
            "payments_count": Payment.objects.filter(sender=user, status=Payment.PaymentStatus.VERIFIED).count(),
            "sold_listings_count": Listing.objects.filter(owner=user, bought=True, delivered=True, received=True, deleted=False).count(),
            "bought_listings_count": Listing.objects.filter(buyer=user, deleted=False, received=True).count(),
        })

    elif section == "listings":
        listings = Listing.objects.filter(owner=user, deleted=False).order_by('-created_at')
        for listing in listings:
            verified_payment = listing.payments.filter(status=Payment.PaymentStatus.VERIFIED).exists()
            listing.verified_payment = verified_payment is not None
        context["listings"] = listings

    elif section == "payments":
        context["payments"] = Payment.objects.filter(sender=user).order_by('-created_at')

    template = template_map.get(section, template_map["profile"])
    return render(request, "user_dashboard/base.html", {
        "section_template": template,
        "section": section,
        **context,
    })


@login_required
def listing_list(request):
    listings = Listing.objects.filter(deleted=False).order_by('-created_at')
    query = request.GET.get('search', '').strip()
    listing_type = request.GET.get('type', '').lower()

    if listing_type in ['rooms', 'books']:
        listings = listings.filter(listing_type=listing_type)

    if query:
        if query.lower() in ['rooms', 'books']:
            listings = listings.filter(listing_type=query.lower())
        else:
            listings = listings.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(owner__username__icontains=query)
            )

    context = {
        'listings': listings,
        'query': query,
        'listing_type': listing_type,
        'user': request.user,
    }
    return render(request, 'listing_list.html', context)



@login_required
@require_POST
def delete_listing(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id, owner=request.user)
    listing.deleted = True
    listing.deleted_at = timezone.now()
    listing.save()
    messages.success(request, "Listing deleted successfully.")
    return redirect('user_dashboard', section='listings')


@login_required
@require_POST
def confirm_received_listing(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id, deleted=False, bought=True)
    if listing.buyer != request.user:
        return HttpResponseForbidden("You are not allowed to confirm this delivery.")

    if not listing.received:
        listing.received = True
        listing.received_at = timezone.now()
        listing.save()
        payment = listing.payments.filter(status=Payment.PaymentStatus.VERIFIED).first()
        if payment:
            payment.status = Payment.PaymentStatus.RELEASED
            payment.save()
        messages.success(request, f"You have confirmed receiving '{listing.title}'.")

    return redirect('user_dashboard', section='payments')

@login_required
@require_POST
def confirm_delivery(request, listing_id):
    listing = get_object_or_404(Listing, id=listing_id, deleted=False, bought=True)
    if listing.owner != request.user:
        return HttpResponseForbidden("You do not have permission to mark this listing as delivered.")

    if not listing.delivered:
        listing.delivered = True
        listing.delivered_at = timezone.now()
        listing.save()
        messages.success(request, f"Marked '{listing.title}' as delivered.")

    return redirect('user_dashboard', section='listings')