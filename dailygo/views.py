from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from .models import DailyGoQuestion, DailyGoSubmission
from Dashboard.models import Coin
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from datetime import date, timedelta

@login_required
def daily_go_view(request):
    today = date.today()
    questions = DailyGoQuestion.objects.filter(created_at=today)[:5]

    # Get user's submissions for today
    user_submissions = DailyGoSubmission.objects.filter(user=request.user, question__in=questions)
    answered_question_ids = [submission.question.id for submission in user_submissions]

    # Filter unanswered questions
    questions = [q for q in questions if q.id not in answered_question_ids]

    context = {
        'questions': questions,
        'submissions': user_submissions,
    }
    return render(request, 'dailygo/daily_go.html', context)

@login_required
def submit_answer(request, question_id):
    question = get_object_or_404(DailyGoQuestion, id=question_id)
    user_answer = request.POST.get('answer', '').strip()

    # Check if the user already answered this question today
    if DailyGoSubmission.objects.filter(user=request.user, question=question).exists():
        messages.warning(request, "You have already attempted this question.")
        return redirect('daily_go')

    # Evaluate the answer
    is_correct = user_answer == question.expected_output

    # Create submission record
    submission = DailyGoSubmission.objects.create(
        user=request.user,
        question=question,
        user_answer=user_answer,
        is_correct=is_correct
    )

    # Reward coins if correct
    if is_correct:
        coin, _ = Coin.objects.get_or_create(user=request.user)
        coin.add_reward_coins(10)
        messages.success(request, "Correct! You've earned 10 coins.")
    else:
        messages.error(request, f"Incorrect. The correct output was: {question.expected_output}")

    return redirect('daily_go')
