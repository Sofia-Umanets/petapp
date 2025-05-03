from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from pets.models import Pet
from calendarapp.models import Event
from training.models import PetLessonProgress
from datetime import date, timedelta

@login_required
def dashboard(request):
    pets = Pet.objects.filter(owners=request.user)
    today = date.today()

    events = Event.objects.filter(
        pet__in=pets,
        date__gte=today
    ).order_by('date')[:5]

    progress = PetLessonProgress.objects.filter(
        pet__in=pets,
        status='in_progress'
    )

    upcoming_birthdays = []
    for pet in pets:
        if pet.birthday:
            next_bd = pet.birthday.replace(year=today.year)
            if next_bd < today:
                next_bd = next_bd.replace(year=today.year + 1)
            days_left = (next_bd - today).days
            if days_left <= 7:
                upcoming_birthdays.append((pet, days_left))

    return render(request, 'dashboard.html', {
        'events': events,
        'progress': progress,
        'birthdays': upcoming_birthdays,
    })
