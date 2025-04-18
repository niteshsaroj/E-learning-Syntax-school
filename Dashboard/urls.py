from django.urls import path
from . import views

urlpatterns=[
    path('Dashboard/', views.profile, name='dashboard'),
    path('update/', views.update_profile, name='update_profile'),
    path('profile_redirect_view/', views.profile_redirect_view, name='profile_redirect'), 
    path('coin-history/', views.coin_history, name='coin_history'),
    path('user/<int:user_id>/', views.user_dashboard, name='user_dashboard'),
]
