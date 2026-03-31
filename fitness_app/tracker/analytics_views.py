from rest_framework import generics
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.utils import timezone
from .models import MealLog, ExerciseLog


class DailySummaryView(APIView):
    """
    GET /api/stats/daily/
    Returns the user's calorie and macronutrient summary for today.
    """
    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        today = timezone.now().date()
        user = request.user

        # Get today's meals
        meals = MealLog.objects.filter(user=user, date=today).select_related('food_item')
        
        # Calculate macros
        calories_consumed = 0
        protein = 0
        carbs = 0
        fats = 0

        for meal in meals:
            qty_ratio = meal.quantity_in_grams / 100
            calories_consumed += meal.food_item.calories_per_100g * qty_ratio
            protein += meal.food_item.protein * qty_ratio
            carbs += meal.food_item.carbs * qty_ratio
            fats += meal.food_item.fats * qty_ratio

        # Get today's workouts
        workouts = ExerciseLog.objects.filter(user=user, date=today).select_related('exercise')
        
        # Calculate burned calories
        calories_burned = sum(
            workout.duration_in_minutes * workout.exercise.calories_burned_per_minute 
            for workout in workouts
        )

        return Response({
            'date': str(today),
            'calories_consumed': round(calories_consumed, 2),
            'calories_burned': round(calories_burned, 2),
            'net_calories': round(calories_consumed - calories_burned, 2),
            'macros': {
                'protein_g': round(protein, 2),
                'carbs_g': round(carbs, 2),
                'fats_g': round(fats, 2),
            }
        })


class WeeklySummaryView(APIView):
    """
    GET /api/stats/weekly/
    Returns a 7-day summary of calories consumed vs burned.
    """
    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        today = timezone.now().date()
        seven_days_ago = today - timezone.timedelta(days=6)
        user = request.user

        summary = []
        for i in range(7):
            current_date = seven_days_ago + timezone.timedelta(days=i)
            
            # Meals that day
            meals = MealLog.objects.filter(user=user, date=current_date).select_related('food_item')
            day_consumed = sum(
                (meal.food_item.calories_per_100g * meal.quantity_in_grams) / 100 
                for meal in meals
            )

            # Workouts that day
            workouts = ExerciseLog.objects.filter(user=user, date=current_date).select_related('exercise')
            day_burned = sum(
                workout.duration_in_minutes * workout.exercise.calories_burned_per_minute 
                for workout in workouts
            )

            summary.append({
                'date': str(current_date),
                'calories_consumed': round(day_consumed, 2),
                'calories_burned': round(day_burned, 2),
                'net': round(day_consumed - day_burned, 2)
            })

        return Response({
            'period': f"{seven_days_ago} to {today}",
            'daily_breakdown': summary
        })


class ChartHistoryView(APIView):
    """
    GET /api/stats/history/?period=1w (options: 1w, 1m, 3m, 4m, all)
    Returns an aggregated summary of calories consumed vs burned grouped by date.
    Optimized to fetch all data in a single pass.
    """
    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        period = request.query_params.get('period', '1w')
        today = timezone.now().date()
        user = request.user

        # Determine start date
        start_date = today - timezone.timedelta(days=6) # default 1w
        if period == '1m':
            start_date = today - timezone.timedelta(days=30)
        elif period == '3m':
            start_date = today - timezone.timedelta(days=90)
        elif period == '4m':
            start_date = today - timezone.timedelta(days=120)
        elif period == 'all':
            first_meal = MealLog.objects.filter(user=user).order_by('date').first()
            first_workout = ExerciseLog.objects.filter(user=user).order_by('date').first()
            dates = [d.date for d in [first_meal, first_workout] if d]
            start_date = min(dates) if dates else (today - timezone.timedelta(days=6))

        # Fetch all records within range
        meals = MealLog.objects.filter(user=user, date__range=[start_date, today]).select_related('food_item')
        workouts = ExerciseLog.objects.filter(user=user, date__range=[start_date, today]).select_related('exercise')

        # Aggregate using a Python dictionary
        history_map = {}
        
        # Helper to initialize a date entry
        def init_date(d):
            if d not in history_map:
                history_map[d] = {'calories_consumed': 0, 'calories_burned': 0}

        # Sum up consumed calories
        for meal in meals:
            init_date(meal.date)
            calories = (meal.food_item.calories_per_100g * meal.quantity_in_grams) / 100
            history_map[meal.date]['calories_consumed'] += calories

        # Sum up burned calories
        for workout in workouts:
            init_date(workout.date)
            calories = workout.duration_in_minutes * workout.exercise.calories_burned_per_minute
            history_map[workout.date]['calories_burned'] += calories

        # Format into a sorted list, optionally filling in missing dates with zeroes
        # For 'all' or large ranges, filling missing dates provides a continuous chart
        summary = []
        delta = (today - start_date).days
        for i in range(delta + 1):
            current_date = start_date + timezone.timedelta(days=i)
            data = history_map.get(current_date, {'calories_consumed': 0, 'calories_burned': 0})
            summary.append({
                'date': str(current_date),
                'calories_consumed': round(data['calories_consumed'], 2),
                'calories_burned': round(data['calories_burned'], 2),
                'net': round(data['calories_consumed'] - data['calories_burned'], 2)
            })

        return Response({
            'period': period,
            'start_date': str(start_date),
            'end_date': str(today),
            'daily_breakdown': summary
        })
