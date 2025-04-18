from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Theme, UserTheme
from Dashboard.models import UserProfile, Coin

@login_required
def theme_store(request):
    themes = Theme.objects.all()
    user_profile = UserProfile.objects.get(user=request.user)

    # Get user's owned theme IDs
    owned_ids = UserTheme.objects.filter(user=request.user).values_list('theme__id', flat=True)
     
    context = {
    'themes': themes,
    'active_theme': user_profile.active_theme,
    'active_theme_id': user_profile.active_theme.id if user_profile.active_theme else None,
    'owned_ids': owned_ids,
}

    return render(request, 'store.html', context)

@login_required
def buy_theme(request, theme_id):
    theme = get_object_or_404(Theme, id=theme_id)
    user_profile = UserProfile.objects.get(user=request.user)
    coins = Coin.objects.get(user=request.user)

    if UserTheme.objects.filter(user=request.user, theme=theme).exists():
        messages.info(request, "You already own this theme.")
    elif coins.reward_coins >= theme.price:
        coins.reward_coins -= theme.price
        coins.save()

        UserTheme.objects.create(user=request.user, theme=theme)
        messages.success(request, f"You have successfully purchased {theme.name} theme!")
    else:
        messages.error(request, "Not enough coins to buy this theme.")

    return redirect('theme_store')

@login_required
def activate_theme(request, theme_id):
    theme = get_object_or_404(Theme, id=theme_id)
    user_profile = UserProfile.objects.get(user=request.user)

    if UserTheme.objects.filter(user=request.user, theme=theme).exists():
        user_profile.active_theme = theme
        user_profile.save()
        messages.success(request, f"You have activated the {theme.name} theme!")
    else:
        messages.error(request, "You must purchase this theme before activating it.")


          # Default theme check
    if not user_profile.active_theme:
        user_profile.active_theme = Theme.objects.get(name='default')  # Make sure to have a default theme in your database
        user_profile.save()

    return redirect('theme_store')
