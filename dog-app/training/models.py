import uuid
from django.db import models
from pets.models import Pet


class Lesson(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    video = models.FileField(upload_to='training_videos/', blank=True, null=True)
    text_content = models.TextField(blank=True)

    def __str__(self):
        return self.title


class PetLessonProgress(models.Model):
    STATUS_CHOICES = [
        ('in_progress', 'Проходит сейчас'),
        ('completed', 'Завершено'),
    ]

    pet = models.ForeignKey(Pet, on_delete=models.CASCADE, related_name='lesson_progress')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='in_progress')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('pet', 'lesson')

    def __str__(self):
        return f'{self.pet.name} — {self.lesson.title} — {self.get_status_display()}'

