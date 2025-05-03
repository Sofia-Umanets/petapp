from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from pets.models import Pet
from .models import Event, ReminderSettings, EVENT_TYPES

@login_required
def add_event(request, pet_id):
    pet = get_object_or_404(Pet, id=pet_id)

    if request.user not in pet.owners.all():
        return redirect('pets:list')

    if request.method == 'POST':
        title = request.POST.get('title')
        event_type = request.POST.get('event_type')
        date = request.POST.get('date')
        time = request.POST.get('time') or None
        duration = request.POST.get('duration') or None
        note = request.POST.get('note')

        event = Event.objects.create(
            pet=pet,
            title=title,
            event_type=event_type,
            date=date,
            time=time,
            duration_minutes=duration,
            note=note
        )

        # Обработка напоминаний
        remind_at = request.POST.get('remind_at') or None
        repeat = request.POST.get('repeat') == 'on'
        if remind_at:
            if repeat:
                ReminderSettings.objects.create(
                    event=event,
                    pet=pet,
                    repeat=True,
                    repeat_days=request.POST.getlist('repeat_days'),
                    repeat_every=int(request.POST.get('repeat_every') or 1),
                    remind_at=remind_at
                )
            else:
                ReminderSettings.objects.create(
                    event=event,
                    pet=pet,
                    repeat=False,
                    remind_date=request.POST.get('remind_date') or None,
                    remind_at=remind_at
                )

        return redirect(f'/pets/{pet_id}/?tab=calendar')

    return render(request, 'calendarapp/add_event.html', {'pet': pet})


@login_required
def edit_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    event_type_choices = EVENT_TYPES

    if request.user not in event.pet.owners.all():
        return redirect('pets:list')

    if request.method == 'POST':
        event.title = request.POST.get('title')
        event.event_type = request.POST.get('event_type')
        event.date = request.POST.get('date')
        event.time = request.POST.get('time') or None
        event.duration_minutes = request.POST.get('duration') or None
        event.note = request.POST.get('note')
        event.save()

        remind_at = request.POST.get('remind_at') or None
        repeat = request.POST.get('repeat') == 'on'

        if remind_at:
            rs, _ = ReminderSettings.objects.get_or_create(event=event, defaults={'pet': event.pet})
            rs.remind_at = remind_at
            rs.repeat = repeat
            if repeat:
                rs.repeat_days = request.POST.getlist('repeat_days')
                rs.repeat_every = int(request.POST.get('repeat_every') or 1)
                rs.remind_date = None
            else:
                rs.repeat_days = []
                rs.remind_date = request.POST.get('remind_date') or None
                rs.repeat_every = 1
            rs.save()
        else:
            ReminderSettings.objects.filter(event=event).delete()

        return redirect(f'/pets/{event.pet.id}/?tab=calendar')

    return render(request, 'calendarapp/edit_event.html', {'event': event, 'event_type_choices': event_type_choices,})


@login_required
def mark_done(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    if request.user not in event.pet.owners.all():
        return redirect('pets:list')

    event.is_done = True
    event.save()
    return redirect(f'/pets/{event.pet.id}/?tab=calendar')


@login_required
def delete_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    if request.user not in event.pet.owners.all():
        return redirect('pets:list')

    pet_id = event.pet.id
    event.delete()
    return redirect(f'/pets/{pet_id}/?tab=calendar')
