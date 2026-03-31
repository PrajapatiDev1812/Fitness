from django.urls import path
from .api_views import (
    FoodListView, FoodAddView, FoodSearchView,
    MealLogCreateView, MealTodayView, MealHistoryView,
    ExerciseListView, ExerciseAddView,
    WorkoutLogCreateView, WorkoutTodayView, WorkoutHistoryView,
)
from .analytics_views import DailySummaryView, WeeklySummaryView, ChartHistoryView
from .ai_tracker_views import SmartMealSuggestionView, CaloriePredictionView, HabitDetectionView

from .ai_data_views import GlobalFoodSearchAPIView, GlobalExerciseSearchAPIView

urlpatterns = [
    # Food Items
    path('foods/', FoodListView.as_view(), name='api-food-list'),
    path('foods/add/', FoodAddView.as_view(), name='api-food-add'),
    path('foods/search/', FoodSearchView.as_view(), name='api-food-search'),
    path('foods/global-search/', GlobalFoodSearchAPIView.as_view(), name='api-food-global-search'),

    # Meal Logs
    path('meals/log/', MealLogCreateView.as_view(), name='api-meal-log'),
    path('meals/today/', MealTodayView.as_view(), name='api-meals-today'),
    path('meals/history/', MealHistoryView.as_view(), name='api-meals-history'),
    path('meals/suggest/', SmartMealSuggestionView.as_view(), name='api-meals-suggest'),

    # Exercises
    path('exercises/', ExerciseListView.as_view(), name='api-exercise-list'),
    path('exercises/add/', ExerciseAddView.as_view(), name='api-exercise-add'),
    path('exercises/global-search/', GlobalExerciseSearchAPIView.as_view(), name='api-exercise-global-search'),

    # Workout Logs
    path('workouts/log/', WorkoutLogCreateView.as_view(), name='api-workout-log'),
    path('workouts/today/', WorkoutTodayView.as_view(), name='api-workouts-today'),
    path('workouts/history/', WorkoutHistoryView.as_view(), name='api-workouts-history'),

    # Analytics / Stats
    path('stats/daily/', DailySummaryView.as_view(), name='api-stats-daily'),
    path('stats/weekly/', WeeklySummaryView.as_view(), name='api-stats-weekly'),
    path('stats/history/', ChartHistoryView.as_view(), name='api-stats-history'),
    path('stats/prediction/', CaloriePredictionView.as_view(), name='api-stats-prediction'),
    path('stats/habits/', HabitDetectionView.as_view(), name='api-stats-habits'),
]
