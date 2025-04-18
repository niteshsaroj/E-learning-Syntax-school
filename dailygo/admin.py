from django.contrib import admin
from .models import DailyGoQuestion, DailyGoSubmission

@admin.register(DailyGoQuestion)
class DailyGoQuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'language', 'created_at')
    list_filter = ('language', 'created_at')
    search_fields = ('question_text',)

@admin.register(DailyGoSubmission)
class DailyGoSubmissionAdmin(admin.ModelAdmin):
    list_display = ('user', 'question', 'is_correct', 'attempted_at')
    list_filter = ('is_correct', 'attempted_at')
