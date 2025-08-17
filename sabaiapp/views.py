from django.shortcuts import render , get_object_or_404 , redirect
from .models import Room,RoomImage 
from django.contrib import messages
import base64, json
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login , logout 
from django.contrib.auth.decorators import login_required

@csrf_exempt
@login_required
def payment_success(request,room_id):

    room = get_object_or_404(Room, id=room_id)
    b64_data = request.GET.get('data')
    # CONVERT B64 DATA TO JSON
    json_data = base64.b64decode(b64_data).decode('utf-8')
    data = json.loads(json_data)
    if data.get('status') == 'COMPLETE':
        room.bought = True
        room.buyer = request.user
        room.save()
        messages.success(request, 'PAYMENT SUCCESSFUL')
        data = {'room': room, 'user': request.user}
        return render(request,'add_rooms.html',data)
    else:
        messages.error(request, 'PAYMENT FAILED')
        return redirect('add_rooms')

@login_required
def add_rooms(request):

    rooms = Room.objects.all()  
    if request.method == 'POST' and 'add-room' in request.POST:
        title = request.POST.get('title')
        owner = request.user
        price_per_month = request.POST.get('price_per_month')
        location_latitude = request.POST.get('location_latitude')
        location_longitude = request.POST.get('location_longitude')
        phone_number = request.POST.get('phone_number')
        description = request.POST.get('description')
        
        room = Room.objects.create(
            title=title,
            owner=owner,
            price_per_month=price_per_month,
            location_latitude=location_latitude,
            location_longitude=location_longitude,
            phone_number=phone_number,
            description=description
        )

        room_images = request.FILES.getlist('room_image')
        for image in room_images:
            RoomImage.objects.create(room=room, image=image)

        messages.success(request, 'ROOM ADDED SUCCESSFULLY')

    context = {'rooms': rooms}
    return render(request, 'add_rooms.html', context=context)


@login_required
def room_list(request):
    rooms = Room.objects.all()
    context = {'rooms': rooms}
    return render(request, 'room_list.html', context=context)

@login_required
def room_detail(request, room_id):

    room = get_object_or_404(Room, id=room_id)
    context = {'room': room , 'user' : request.user}
    return render(request, 'room_details.html', context=context)



def user_signup(request):
    if request.user.is_authenticated:
        messages.error(request, 'YOU ARE ALREADY LOGGED IN')
        return redirect('add_rooms')

    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')

        User.objects.create_user(username=username, email=email, password=password)
        messages.success(request, 'ACCOUNT CREATED SUCCESSFULLY')
        return redirect('user_signin')

    return redirect('user_signin')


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
                context = {'user': user}
                # return render(request, 'room_list.html', context=context)
                return redirect('room_list')
            else:
                messages.error(request, 'INVALID EMAIL OR PASSWORD.')
        except User.DoesNotExist:
            messages.error(request, 'INVALID EMAIL OR PASSWORD.')

    return redirect('user_signin')

@login_required
def user_signout(request):
    logout(request)
    messages.success(request, 'LOGGED OUT SUCCESSFULLY')
    return redirect('user_signin')