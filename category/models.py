from django.db import models
from django.core.validators import FileExtensionValidator
from ckeditor.fields import RichTextField

class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()

    def __str__(self):
        return self.name

class Topic(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    description = models.TextField()
    image = models.ImageField(upload_to="topic_images/", blank=True, null=True)

    def __str__(self):
        return self.name

class Lesson(models.Model):
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)

    content = RichTextField(blank=True, null=True)

    video = models.FileField(
        upload_to="lesson_videos/",
        validators=[FileExtensionValidator(allowed_extensions=['mp4'])],
        blank=True, null=True
    )

    is_completed = models.BooleanField(default=False)

    def __str__(self):
        return self.name
    # Restrict video uploads to only MP4
    video = models.FileField(
        upload_to="lesson_videos/",
        validators=[FileExtensionValidator(allowed_extensions=['mp4'])],
        blank=True, null=True
    )

    is_completed = models.BooleanField(default=False)

    def __str__(self):
        return self.name
