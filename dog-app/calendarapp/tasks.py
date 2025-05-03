from celery import shared_task
from datetime import date, datetime
from django.utils.timezone import now
from .models import ReminderSettings
from accounts.models import UserNotification

@shared_task
def send_reminders():
    from datetime import timedelta

    now_dt = datetime.now()
    today = now_dt.date()
    now_time = now_dt.time()
    weekday = today.weekday()

    reminders = ReminderSettings.objects.select_related('event', 'pet').filter(
        event__is_done=False,
    )

    count = 0
    for r in reminders:
        if not r.remind_at or r.last_reminded == today:
            continue

        # Точное время с датой
        target_dt = datetime.combine(today, r.remind_at)

        # Проверка попадания в 3-минутное окно
        if not (timedelta(minutes=-3) <= (now_dt - target_dt) <= timedelta(minutes=3)):
            continue

        if r.repeat:
            if weekday not in r.get_repeat_days():
                continue
        else:
            if not r.remind_date or r.remind_date != today:
                continue

        for user in r.pet.owners.all():
            msg = f"{r.pet.name}: {r.event.title} — сегодня в {r.remind_at.strftime('%H:%M')}"
            UserNotification.objects.create(user=user, message=msg)
            print(f"[NOTIFY] В БД для {user.username}: {msg}")

        r.last_reminded = today
        r.save()
        count += 1

    print(f"[REMINDER] Всего отправлено: {count}")

