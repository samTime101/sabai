from django.shortcuts import render , get_object_or_404 , redirect
from .models import Room,RoomImage
from django.contrib import messages
import base64, json
from django.views.decorators.csrf import csrf_exempt


@csrf_exempt
def payment_success(request,room_id):
    room = get_object_or_404(Room, id=room_id)
    b64_data = request.GET.get('data')
    # CONVERT B64 DATA TO JSON
    json_data = base64.b64decode(b64_data).decode('utf-8')
    data = json.loads(json_data)
    if data.get('status') == 'COMPLETE':
        room.bought = True
        room.save()
        return render(request,'success.html',data)
    else:
        return redirect('index')

def index(request):
    rooms = Room.objects.all()  
    if request.method == 'POST':
        if "add-room" in request.POST:
            title = request.POST.get('title')
            owner = request.POST.get('owner')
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

            messages.success(request, 'Room added successfully!')

    context = {'rooms': rooms}
    return render(request, 'index.html', context=context)



def room_list(request):
    rooms = Room.objects.all()
    context = {'rooms': rooms}
    return render(request, 'room_list.html', context=context)


def room_detail(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    context = {'room': room}
    return render(request, 'room_details.html', context=context)


