from django.urls import path
from . import views

urlpatterns = [
    path('', views.theme_store, name='theme_store'),
    path('buy/<int:theme_id>/', views.buy_theme, name='buy_theme'),
    path('activate/<int:theme_id>/', views.activate_theme, name='activate_theme'),
]
