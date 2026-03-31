from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class UserProfile(models.Model):
    GOAL_CHOICES = [
        ('lose','Weight Loss'),
        ('gain','Weight Gain'),
        ('maintain','Maintain Weight'),
        ('muscle', 'Build Muscle'),
    ]

    user = models.OneToOneField(User, on_delete = models.CASCADE)
    age = models.PositiveIntegerField(null=True, blank=True)
    gender = models.CharField(max_length=20, blank=True)
    height = models.FloatField(null=True, blank=True, help_text="Height in cm")
    weight = models.FloatField(null=True, blank=True, help_text="Weight in kg")
    medical_conditions = models.TextField(blank=True, null=True)
    fitness_goal = models.CharField(max_length=20, choices=GOAL_CHOICES, default='maintain')
    preferred_workout_time = models.CharField(max_length=50, blank=True, null=True)
    activity_tracking_enabled = models.BooleanField(default=False)
    notifications_enabled = models.BooleanField(default=False)

    def __str__(self):
        return self.user.username