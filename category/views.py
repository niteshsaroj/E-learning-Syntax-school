from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.http import JsonResponse
from .models import *
from Dashboard.models import *
from django.contrib.auth.decorators import login_required


def category_view(request):
    categories = Category.objects.all()
    return render(request, 'category.html', {'categories': categories})


def topic_view(request, category_name):
    category = get_object_or_404(Category, name=category_name)
    topics = Topic.objects.filter(category=category)
    return render(request, 'topic.html', {'category': category, 'topics': topics})


@login_required
def lesson_view(request, category_name, topic_name):
    category = get_object_or_404(Category, name=category_name)
    topic = get_object_or_404(Topic, name=topic_name, category=category)
    lessons = Lesson.objects.filter(topic=topic)
    return render(request, 'lesson.html', {'category': category, 'topic': topic, 'lessons': lessons})

@login_required
def lesson_detail(request, category_name, topic_name, lesson_name, view_type='document'):
    category = get_object_or_404(Category, name=category_name)
    topic = get_object_or_404(Topic, name=topic_name, category=category)
    lesson = get_object_or_404(Lesson, name=lesson_name, topic=topic)

    lessons = Lesson.objects.filter(topic=topic).order_by('id')
    lesson_index = list(lessons).index(lesson)

    progress, _ = TopicProgress.objects.get_or_create(user=request.user, topic=topic)
    coin, _ = Coin.objects.get_or_create(user=request.user)

    # ✅ Check if the current lesson is completed
    lesson_completed = progress.completed_lessons.filter(id=lesson.id).exists()

    if request.method == 'POST':
        if not lesson_completed:
            progress.completed_lessons.add(lesson)
            progress.save()
            progress.update_progress()  # ✅ Update progress percentage

            coin.add_reward_coins(10)
            CoinHistory.objects.create(
                user=request.user, coin_type="reward", amount=10, source=f"Lesson: {lesson.name}"
            )
            messages.success(request, "Lesson completed! You earned 10 coins.")
        else:
            messages.error(request, "Lesson already completed.")

        return HttpResponseRedirect(reverse('lesson_detail', kwargs={
            'category_name': category.name,
            'topic_name': topic.name,
            'lesson_name': lesson.name,
            'view_type': view_type,
        }))

    previous_lesson = lessons[lesson_index - 1] if lesson_index > 0 else None
    next_lesson = lessons[lesson_index + 1] if lesson_index < len(lessons) - 1 else None

    template = 'lesson_video.html' if view_type == 'video' else 'lesson_document.html'

    return render(request, template, {
        'category': category,
        'lesson': lesson,
        'lessons': lessons,
        'topic': topic,
        'view_type': view_type,
        'previous_lesson': previous_lesson,
        'next_lesson': next_lesson,
        'lesson_completed': lesson_completed,  # ✅ Pass this to template
        'progress': progress  # ✅ Pass progress to show progress bar
    })


def search_items(request):
    query = request.GET.get('q', '').strip().lower()  # Get search query from request
    results = []

    if query:
        # Search in Topics
        topics = Topic.objects.filter(name__icontains=query)
        for topic in topics:
            results.append({
                'type': 'Topic',
                'name': topic.name,
                'url': f"/category/{topic.category.name}/{topic.name}/",
            })

        # Search in Lessons
        lessons = Lesson.objects.filter(name__icontains=query)
        for lesson in lessons:
            results.append({
                'type': 'Lesson',
                'name': lesson.name,
                'url': f"/category/{lesson.topic.category.name}/{lesson.topic.name}/{lesson.name}/",
            })

    return JsonResponse({'results': results})