from django.shortcuts import render, get_object_or_404, redirect
from django.views import generic
from django.urls import reverse_lazy, reverse
from .forms import CustomUserCreationForm
from pets.models import Pet
from django.contrib.auth.decorators import login_required
from .models import PetInvite
from django.http import JsonResponse
from .models import UserNotification
from django.views.decorators.http import require_POST
from articles.models import SavedArticle

class SignupPageView(generic.CreateView):
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'registration/signup.html'




@login_required
def profile(request):
    pets = Pet.objects.filter(owners=request.user)
    notifications = request.user.usernotification_set.filter(is_read=False)
    saved_articles = SavedArticle.objects.filter(user=request.user).select_related('article')

    return render(request, 'accounts/profile.html', {
        'pets': pets,
        'notifications': notifications,
        'saved_articles': saved_articles,
    })




@login_required
def invite_owner(request, pet_id):
    pet = get_object_or_404(Pet, id=pet_id)

    if request.user not in pet.owners.all():
        return redirect('pets:list')

    invite = PetInvite.objects.create(pet=pet, created_by=request.user)
    invite_link = request.build_absolute_uri(
        reverse('accept_invite', args=[str(invite.token)])
    )

    return render(request, 'accounts/invite_link.html', {
        'invite_link': invite_link,
        'pet': pet
    })


def accept_invite(request, token):
    invite = get_object_or_404(PetInvite, token=token, is_used=False)

    if request.user.is_authenticated:
        invite.pet.owners.add(request.user)
        invite.is_used = True
        invite.save()
        return redirect('pets:detail', pet_id=invite.pet.id)
    else:
        return redirect(f'/accounts/login/?next={request.path}')
    


@require_POST
@login_required
def mark_notification_read(request, notification_id):
    try:
        notif = UserNotification.objects.get(id=notification_id, user=request.user)
        notif.is_read = True
        notif.save()
        return JsonResponse({'status': 'ok'})
    except UserNotification.DoesNotExist:
        return JsonResponse({'status': 'error'}, status=404)