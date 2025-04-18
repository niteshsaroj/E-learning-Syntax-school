from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.contrib.auth.models import User
from django.core.files.storage import default_storage
from .models import UserProfile, Coin, TopicProgress,CoinHistory
from django.db.models import Sum
from django.core.files.storage import default_storage

@login_required
def profile(request):
    last_login = request.user.last_login
    user_profile, created = UserProfile.objects.get_or_create(user=request.user)
    coin, created = Coin.objects.get_or_create(user=request.user)
    topic_progress = TopicProgress.objects.filter(user=request.user)
    
    all_users = Coin.objects.order_by('-reward_coins')
    user_rank = 'N/A'

    # Enumerate to correctly assign rank to the user
    for rank, coin_instance in enumerate(all_users, start=1):
        if coin_instance.user == request.user:
            user_rank = rank
            break
    in_progress = []
    completed = []

    for progress in topic_progress:
        progress.update_progress()  # Ensure progress is updated
        if progress.is_completed:
            completed.append(progress)
        else:
            in_progress.append(progress)

    context = {
        'user': request.user,
        'profile_pic': user_profile.profile_pic.url if user_profile.profile_pic else '/media/profile_pics/default.png',
        # 'total_coins': coin.total_coins,
        # 'spend_coins': coin.spend_coins,
        'reward_coins': coin.reward_coins,
        'in_progress': in_progress,
        'completed': completed,
        'user_rank': user_rank, 
        'last_login': last_login
    }

    return render(request, 'Dashboard.html', context)



@login_required
def update_profile(request):

    if request.method != 'POST':
        return redirect('dashboard')

    user_profile, created = UserProfile.objects.get_or_create(user=request.user)

    try:
        with transaction.atomic():
            new_name = request.POST.get('name', '').strip()
            if new_name:
                request.user.first_name = new_name

            new_email = request.POST.get('email', '').strip()
            if new_email and new_email != request.user.email:
                if User.objects.filter(email=new_email).exclude(id=request.user.id).exists():
                    messages.error(request, "This email is already in use.")
                    return redirect('dashboard')
                request.user.email = new_email

            new_bio = request.POST.get('bio', '').strip()
            user_profile.bio = new_bio

            if request.FILES.get('profile_pic'):
                if user_profile.profile_pic and user_profile.profile_pic.name != 'profile_pics/default.png':
                    old_path = user_profile.profile_pic.path
                    if default_storage.exists(old_path):
                        default_storage.delete(old_path)

                user_profile.profile_pic = request.FILES['profile_pic']

            if request.POST.get('remove_pic'):
                if user_profile.profile_pic and user_profile.profile_pic.name != 'profile_pics/default.png':
                    old_path = user_profile.profile_pic.path
                    if default_storage.exists(old_path):
                        default_storage.delete(old_path)
                    user_profile.profile_pic = 'profile_pics/default.png'

            request.user.save()
            user_profile.save()

            messages.success(request, "Profile updated successfully!")

    except Exception as e:
        messages.error(request, f"An error occurred: {str(e)}")

    return redirect('dashboard')


def profile_redirect_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    else:
        return redirect('signup')


@login_required
def coin_history(request):
    history = CoinHistory.objects.filter(user=request.user).order_by('-timestamp')
    return render(request, 'coin_history.html', {'history': history})

def user_dashboard(request, user_id):
    user = get_object_or_404(User, id=user_id)
    user_profile, created = UserProfile.objects.get_or_create(user=user)
    coin, created = Coin.objects.get_or_create(user=user)

    context = {
        'user': user,
        'profile_pic': user_profile.profile_pic.url if user_profile.profile_pic else '/media/profile_pics/default.png',
        'total_coins': coin.total_coins,
        'spend_coins': coin.spend_coins,
        'reward_coins': coin.reward_coins
    }

    return render(request, 'Dashboard.html', context)