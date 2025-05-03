import random
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.urls import reverse
import uuid
from django.db.models import F


class CustomUser(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    avatar = models.ImageField(verbose_name='avatar', upload_to="profile/", null=True, blank=True, default=f'profile/d{random.randint(1,8)}.jpg')
    

    def __str__(self):
        return self.username

    def get_absolute_url(self):
        return reverse('profile', args=[str(self.id)])

    def get_avatar(self):
        return self.avatar.url



class PetInvite(models.Model):
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    pet = models.ForeignKey('pets.Pet', on_delete=models.CASCADE)
    created_by = models.ForeignKey('accounts.CustomUser', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    def __str__(self):
        return f"Приглашение к {self.pet.name}"
    


class UserNotification(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"Уведомление для {self.user.username}"
