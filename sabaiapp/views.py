from decimal import Decimal
from django.shortcuts import render , get_object_or_404 , redirect
from .models import Listing, ListingImage
from django.contrib import messages
import base64, json
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login , logout 
from django.contrib.auth.decorators import login_required

@csrf_exempt
@login_required
def payment_success(request,listing_id):

    listing = get_object_or_404(Listing, id=listing_id)
    b64_data = request.GET.get('data')
    # CONVERT B64 DATA TO JSON
    json_data = base64.b64decode(b64_data).decode('utf-8')
    data = json.loads(json_data)
    if data.get('status') == 'COMPLETE':
        listing.bought = True
        listing.buyer = request.user
        listing.save()
        messages.success(request, 'PAYMENT SUCCESSFUL')
        # context = {'listing': listing, 'user': request.user}
        # return render(request,'listing_details.html', context)
        return redirect('listing_detail', listing_id=listing.id)
    else:
        messages.error(request, 'PAYMENT FAILED')
        return redirect('add_listings')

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

        listing_images = request.FILES.getlist('listing_image')
        for image in listing_images:
            ListingImage.objects.create(listing=listing, image=image)

        messages.success(request, 'LISTING ADDED SUCCESSFULLY')

    context = {'listings': listings, 'listing_choices': listing_choices}
    return render(request, 'add_listings.html', context=context)


@login_required
def listing_list(request):
    listings = Listing.objects.all()
    context = {'listings': listings}
    return render(request, 'listing_list.html', context=context)

@login_required
def listing_detail(request, listing_id):

    listing = get_object_or_404(Listing, id=listing_id)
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
                messages.success(request, 'LOGIN SUCCESSFUL')
                return redirect('listing_list')
            else:
                messages.error(request, 'INVALID EMAIL OR PASSWORD.')
        except User.DoesNotExist:
            messages.error(request, 'INVALID EMAIL OR PASSWORD.')

    return render(request, 'signin.html')

@login_required
def user_listings(request):
    listings = Listing.objects.filter(owner=request.user)
    context = {'listings': listings}
    return render(request, 'user_listings.html', context=context)

@login_required
def user_payments(request):
    listings = Listing.objects.filter(buyer=request.user)
    context = {'listings': listings}
    return render(request, 'user_payments.html', context=context)

@login_required
def user_profile(request):
    context = {'user': request.user}
    return render(request, 'user_profile.html', context=context)  

@login_required
def user_signout(request):
    logout(request)
    messages.success(request, 'LOGGED OUT SUCCESSFULLY')
    return redirect('user_signin')

