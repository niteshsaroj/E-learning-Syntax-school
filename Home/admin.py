from django.contrib import admin
from .models import *

admin.site.register(PasswordReset)  

# Register your models here.

admin.site.register(Contact)