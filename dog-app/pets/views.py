from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Pet
from training.models import Lesson, PetLessonProgress
from calendarapp.models import Event
from datetime import date, timedelta

@login_required
def pets_list(request):
    pets = request.user.pets.all()
    return render(request, 'pets/pets_list.html', {'pets': pets})


@login_required
def pet_add(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        birthday = request.POST.get('birthday')
        weight = request.POST.get('weight') or None
        breed = request.POST.get('breed') or ''
        photo = request.FILES.get('photo')

        pet = Pet.objects.create(
            name=name,
            birthday=birthday,
            weight=weight,
            breed=breed,
            photo=photo
        )
        pet.owners.add(request.user)
        create_or_update_birthday_event(pet)
        return redirect('pets:list')

    return render(request, 'pets/pet_add.html')




@login_required
def pet_edit(request, pet_id):
    pet = get_object_or_404(Pet, id=pet_id)

    if request.user not in pet.owners.all():
        return redirect('pets:list')

    if request.method == 'POST':
        pet.name = request.POST.get('name')
        birthday_input = request.POST.get('birthday')
        pet.birthday = birthday_input if birthday_input else None
        pet.weight = request.POST.get('weight') or None
        pet.breed = request.POST.get('breed') or ''
        if request.FILES.get('photo'):
            pet.photo = request.FILES['photo']
        pet.save()
        create_or_update_birthday_event(pet)
        return redirect('pets:detail', pet_id=pet.id)

    return render(request, 'pets/pet_edit.html', {'pet': pet})



@login_required
def pet_detail(request, pet_id):
    pet = get_object_or_404(Pet, id=pet_id)

    if request.user not in pet.owners.all():
        return redirect('pets:list')

    tab = request.GET.get('tab', 'info')
    context = {'pet': pet, 'tab': tab}

    if tab == 'training':
        lessons = Lesson.objects.all()
        completed_ids = PetLessonProgress.objects.filter(pet=pet, status='completed').values_list('lesson_id', flat=True)
        in_progress_ids = PetLessonProgress.objects.filter(pet=pet, status='in_progress').values_list('lesson_id', flat=True)

        lesson_filter = request.GET.get('filter', 'in_progress')
        if lesson_filter == 'completed':
            lessons = lessons.filter(id__in=completed_ids)
        else:
            lessons = lessons.filter(id__in=in_progress_ids)


        context.update({
            'lessons': lessons,
            'completed_lessons': list(completed_ids),
            'in_progress_lessons': list(in_progress_ids),
            'filter': lesson_filter,
        })


    elif tab == 'calendar':
        events = Event.objects.filter(pet=pet).order_by('date')
        context.update({'events': events})


    elif tab == 'info':
        from datetime import date, timedelta

        birthday_today = False
        birthday_soon = None

        if pet.birthday:
            today = date.today()
            next_birthday = pet.birthday.replace(year=today.year)
            if next_birthday < today:
                next_birthday = next_birthday.replace(year=today.year + 1)

            delta = (next_birthday - today).days
            if delta == 0:
                birthday_today = True
            elif delta <= 7:
                birthday_soon = delta

        context.update({
            'birthday_today': birthday_today,
            'birthday_soon': birthday_soon,
        })


    return render(request, 'pets/pet_detail.html', context)




from calendarapp.models import Event, ReminderSettings
from datetime import datetime, date, time

def create_or_update_birthday_event(pet):
    if not pet.birthday:
        return

    # Преобразуем строку в объект даты, если нужно
    if isinstance(pet.birthday, str):
        pet_birthday = datetime.strptime(pet.birthday, '%Y-%m-%d').date()
    else:
        pet_birthday = pet.birthday

    birthday_this_year = pet_birthday.replace(year=date.today().year)

    event, _ = Event.objects.update_or_create(
        pet=pet,
        event_type='birthday',
        defaults={
            'title': 'День рождения',
            'date': birthday_this_year,
            'is_done': False,
        }
    )

    ReminderSettings.objects.update_or_create(
        event=event,
        defaults={
            'pet': pet,
            'repeat': True,
            'repeat_every': 365,
            'remind_at': time(9, 0)
        }
    )



