from django.urls import path
from .views import *
from . import views

urlpatterns = [
    path('quiz/', quiz_home, name='quiz_home'),
    path('<int:type_id>/start/', quiz_start, name='quiz_start'),
    path('<int:type_id>/questions/', quiz_questions, name='quiz_questions'),
    path('<int:type_id>/results/', quiz_results, name='quiz_results'),
    path('download_certificate/<str:username>/<str:quiz_type>/<int:score>/', views.download_certificate, name='download_certificate'),
]