from django.db import models
from django.contrib.auth import get_user_model
from datetime import datetime

User = get_user_model()

class DailyGoQuestion(models.Model):
    LANGUAGE_CHOICES = [
        ('python', 'Python'),
        ('javascript', 'JavaScript'),
        ('cpp', 'C++'),
        ('java', 'Java'),
        ('c', 'C'),
    ]
    
    question_text = models.TextField()
    expected_output = models.TextField()
    language = models.CharField(max_length=20, choices=LANGUAGE_CHOICES)
    created_at = models.DateField(auto_now_add=True)

    class Meta:
        unique_together = ('question_text', 'created_at')

    def __str__(self):
        return f"Question {self.id} - {self.language}"

    def __str__(self):
        return f"Question {self.id} - {self.language}"

class DailyGoSubmission(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.ForeignKey(DailyGoQuestion, on_delete=models.CASCADE)
    user_answer = models.TextField(blank=True, null=True)
    is_correct = models.BooleanField(default=False)
    attempted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'question')

    def __str__(self):
        return f"{self.user.username} - Q{self.question.id} - {'Correct' if self.is_correct else 'Wrong'}"
