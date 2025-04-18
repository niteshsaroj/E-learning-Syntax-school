from django.contrib import admin
from django.urls import path,include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',include('Home.urls')),
    path('',include('Dashboard.urls')),
    path('',include('category.urls')),
    path('',include('compiler.urls')),
    path('', include('quiz.urls')),
    path('daily_go/', include('dailygo.urls')),
    path('leaderboard/', include('leaderboard.urls')),
    path('shop/', include('shop.urls')),
    path('theme/', include('themes.urls')),







    path("__reload__/", include("django_browser_reload.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

