from django.shortcuts import render , get_object_or_404
from .models import Room,RoomImage
from django.contrib import messages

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