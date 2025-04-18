from django.shortcuts import render
from Dashboard.models import Coin, UserProfile
from django.urls import reverse
from django.contrib.auth import get_user_model

User = get_user_model()

def leaderboard_view(request):
    # Exclude admin users from the leaderboard
    leaderboard_data = (
        Coin.objects.select_related('user')
        .filter(user__is_staff=False, user__is_superuser=False)  # Exclude admin users
        .order_by('-reward_coins')
    )
    
    leaderboard = []
    for coin in leaderboard_data:
        profile = UserProfile.objects.filter(user=coin.user).first()
        profile_pic = profile.profile_pic.url if profile and profile.profile_pic else '/media/profile_pics/default.png'

        leaderboard.append({
            'username': coin.user.username,
            'profile_pic': profile_pic,
            'total_coins': coin.reward_coins,
            'dashboard_url': reverse('user_dashboard', args=[coin.user.id]),
        })
    
    return render(request, 'leaderboard/leaderboard.html', {'leaderboard': leaderboard})
