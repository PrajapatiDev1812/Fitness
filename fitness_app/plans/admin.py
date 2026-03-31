from django.contrib import admin
from .models import DietPlan, ExercisePlan

# Register your models here.
admin.site.register(DietPlan)
admin.site.register(ExercisePlan)