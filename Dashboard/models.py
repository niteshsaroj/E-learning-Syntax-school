from django.db import models
from django.contrib.auth.models import User
from category.models import *
from themes.models import Theme  

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_pic = models.ImageField(upload_to='profile_pics/', default='profile_pics/default.png')
    bio = models.TextField(blank=True)
    active_theme = models.ForeignKey(Theme, null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return self.user.username


class Coin(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    total_coins = models.PositiveIntegerField(default=0)
    spend_coins = models.PositiveIntegerField(default=0)
    reward_coins = models.PositiveIntegerField(default=0)

    def update_total_coins(self):
        self.total_coins = self.spend_coins + self.reward_coins
        self.save()

    def add_reward_coins(self, amount):
        self.reward_coins += amount
        self.update_total_coins()

    def spend_coin_amount(self, amount):
        if self.reward_coins >= amount:
            self.reward_coins -= amount
            self.spend_coins += amount
            self.update_total_coins()
            return True
        return False

    def __str__(self):
        return f"{self.user.username} - Total: {self.total_coins}, Spend: {self.spend_coins}, Reward: {self.reward_coins}"


class CoinHistory(models.Model):
    COIN_TYPES = (
        ('reward', 'Reward'),
        ('spend', 'Spend')
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    coin_type = models.CharField(max_length=10, choices=COIN_TYPES)
    amount = models.PositiveIntegerField()
    source = models.CharField(max_length=100, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} {self.coin_type} {self.amount} coins"

class TopicProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE)
    completed_lessons = models.ManyToManyField(Lesson, blank=True)
    is_completed = models.BooleanField(default=False)
    progress_percentage = models.FloatField(default=0)

    def update_progress(self):
        """ Update progress percentage and check if the topic is completed """
        total_lessons = self.topic.lesson_set.count()
        completed = self.completed_lessons.count()

        if total_lessons > 0:
            self.progress_percentage = (completed / total_lessons) * 100
        else:
            self.progress_percentage = 0

        self.is_completed = (self.progress_percentage == 100)
        self.save()

    def __str__(self):
        return f"{self.user.username}'s progress in {self.topic.name}"