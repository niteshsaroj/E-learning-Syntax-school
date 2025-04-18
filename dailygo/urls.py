from django.urls import path
from . import views

urlpatterns = [
    path('', views.daily_go_view, name='daily_go'),
    path('submit/<int:question_id>/', views.submit_answer, name='submit_answer'),
]
