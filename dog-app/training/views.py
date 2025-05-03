from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, get_object_or_404, render
from .models import Lesson, PetLessonProgress
from pets.models import Pet

@login_required
def toggle_lesson_status(request, pet_id, lesson_id, new_status):
    pet = get_object_or_404(Pet, id=pet_id)

    if request.user not in pet.owners.all():
        return redirect('pets:list')

    lesson = get_object_or_404(Lesson, id=lesson_id)
    progress, created = PetLessonProgress.objects.get_or_create(pet=pet, lesson=lesson)

    progress.status = new_status
    progress.save()

    return redirect(f'/pets/{pet_id}/?tab=training')




@login_required
def lesson_list(request):
    lessons = Lesson.objects.all()
    return render(request, 'training/lesson_list.html', {'lessons': lessons})




@login_required
def lesson_detail(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)
    user_pets = Pet.objects.filter(owners=request.user)

    selected_pet_id = request.GET.get("pet")
    selected_pet = None
    progress = None
    status = None

    if selected_pet_id:
        selected_pet = get_object_or_404(Pet, id=selected_pet_id, owners=request.user)
        progress = PetLessonProgress.objects.filter(pet=selected_pet, lesson=lesson).first()
        status = progress.status if progress else None

    context = {
        'lesson': lesson,
        'user_pets': user_pets,
        'selected_pet': selected_pet,
        'status': status,
    }

    return render(request, 'training/lesson_detail.html', context)

