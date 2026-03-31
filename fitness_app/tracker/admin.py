from django.contrib import admin
from .models import FoodItem, MealLog, Exercise, ExerciseLog

# Register your models here.
admin.site.register(FoodItem)
admin.site.register(MealLog)
admin.site.register(Exercise)
admin.site.register(ExerciseLog)