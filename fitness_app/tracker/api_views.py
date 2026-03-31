from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import FoodItem, MealLog, Exercise, ExerciseLog
from .serializers import (
    FoodItemSerializer, MealLogSerializer,
    ExerciseSerializer, ExerciseLogSerializer,
)


# ─── Food Item APIs ───────────────────────────────────────────────

class FoodListView(generics.ListAPIView):
    """
    GET /api/foods/
    List all food items in the nutrition database.
    """
    queryset = FoodItem.objects.all()
    serializer_class = FoodItemSerializer


class FoodAddView(generics.CreateAPIView):
    """
    POST /api/foods/add/
    Add a new food item to the nutrition database.
    """
    queryset = FoodItem.objects.all()
    serializer_class = FoodItemSerializer


class FoodSearchView(generics.ListAPIView):
    """
    GET /api/foods/search/?q=<query>
    Search for food items by name.
    """
    serializer_class = FoodItemSerializer

    def get_queryset(self):
        query = self.request.query_params.get('q', '')
        return FoodItem.objects.filter(name__icontains=query)


# ─── Meal Log APIs ────────────────────────────────────────────────

class MealLogCreateView(generics.CreateAPIView):
    """
    POST /api/meals/log/
    Log a meal for the authenticated user.
    """
    serializer_class = MealLogSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class MealTodayView(generics.ListAPIView):
    """
    GET /api/meals/today/
    Get today's meals for the authenticated user.
    """
    serializer_class = MealLogSerializer

    def get_queryset(self):
        today = timezone.now().date()
        return MealLog.objects.filter(
            user=self.request.user, date=today
        ).select_related('food_item')


class MealHistoryView(generics.ListAPIView):
    """
    GET /api/meals/history/
    Get the complete meal history for the authenticated user.
    """
    serializer_class = MealLogSerializer

    def get_queryset(self):
        return MealLog.objects.filter(
            user=self.request.user
        ).select_related('food_item').order_by('-date', '-time')


# ─── Exercise APIs ────────────────────────────────────────────────

class ExerciseListView(generics.ListAPIView):
    """
    GET /api/exercises/
    List all exercises in the database.
    """
    queryset = Exercise.objects.all()
    serializer_class = ExerciseSerializer


class ExerciseAddView(generics.CreateAPIView):
    """
    POST /api/exercises/add/
    Add a new exercise to the database.
    """
    queryset = Exercise.objects.all()
    serializer_class = ExerciseSerializer


# ─── Exercise Log (Workout) APIs ──────────────────────────────────

class WorkoutLogCreateView(generics.CreateAPIView):
    """
    POST /api/workouts/log/
    Log a workout for the authenticated user.
    """
    serializer_class = ExerciseLogSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class WorkoutTodayView(generics.ListAPIView):
    """
    GET /api/workouts/today/
    Get today's workouts for the authenticated user.
    """
    serializer_class = ExerciseLogSerializer

    def get_queryset(self):
        today = timezone.now().date()
        return ExerciseLog.objects.filter(
            user=self.request.user, date=today
        ).select_related('exercise')


class WorkoutHistoryView(generics.ListAPIView):
    """
    GET /api/workouts/history/
    Get the complete workout history for the authenticated user.
    """
    serializer_class = ExerciseLogSerializer

    def get_queryset(self):
        return ExerciseLog.objects.filter(
            user=self.request.user
        ).select_related('exercise').order_by('-date', '-time')
