from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class FoodItem(models.Model):
    name = models.CharField(max_length=100)
    calories_per_100g = models.FloatField()
    protein = models.FloatField(default=0)
    carbs = models.FloatField(default=0)
    fats = models.FloatField(default=0)

    def __str__(self):
        return self.name


class MealLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    food_item = models.ForeignKey(FoodItem, on_delete=models.CASCADE)
    quantity_in_grams = models.FloatField()
    date = models.DateField(auto_now_add=True)
    time = models.TimeField(auto_now_add=True)

    def total_calories(self):
        return (self.food_item.calories_per_100g * self.quantity_in_grams) / 100

    def __str__(self):
        return f"{self.user.username} - {self.food_item.name}"


class Exercise(models.Model):
    name = models.CharField(max_length=100)
    calories_burned_per_minute = models.FloatField()
    instructions = models.TextField(blank=True, null=True, help_text="Step-by-step instructions on how to perform the exercise.")
    video_link = models.URLField(blank=True, null=True, help_text="Link to a demonstration video (e.g., YouTube).")

    def __str__(self):
        return self.name


class ExerciseLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE)
    duration_in_minutes = models.PositiveIntegerField()
    date = models.DateField(auto_now_add=True)
    time = models.TimeField(auto_now_add=True)

    def total_calories_burned(self):
        return self.exercise.calories_burned_per_minute * self.duration_in_minutes

    def __str__(self):
        return f"{self.user.username} - {self.exercise.name}"