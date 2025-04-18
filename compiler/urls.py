from django.urls import path
from .views import *

urlpatterns=[
    path('compiler/',compiler,name='compiler') ,
    path('compiler/frontend_editor',front_end,name='frontend_editor'), 
    path('compiler/backend_editor',back_end,name='backend_editor') ,
     
]