from django.db import models
from django.contrib.auth.models import User

class Theme(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    preview_image = models.ImageField(upload_to='theme_previews/')
    price = models.PositiveIntegerField()
    css_file = models.FileField(upload_to='theme_styles/')

    def __str__(self):
        return self.name

class UserTheme(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    theme = models.ForeignKey(Theme, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - {self.theme.name}"
