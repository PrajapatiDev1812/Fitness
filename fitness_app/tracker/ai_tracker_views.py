from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.utils import timezone
from .models import MealLog, ExerciseLog, FoodItem
from plans.models import DietPlan
from django.db.models import Count

class SmartMealSuggestionView(APIView):
    """
    GET /api/meals/suggest/
    Suggests frequently eaten foods that fit into the user's remaining daily calorie allowance.
    """
    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        user = request.user
        today = timezone.now().date()

        # 1. Get the user's DietPlan target
        try:
            plan = DietPlan.objects.filter(user=user).latest('created_at')
            target_calories = plan.target_calories
        except DietPlan.DoesNotExist:
            return Response({'error': 'You need an active DietPlan to get suggestions. Please generate one first.'}, status=status.HTTP_400_BAD_REQUEST)

        # 2. Calculate calories consumed today
        today_meals = MealLog.objects.filter(user=user, date=today).select_related('food_item')
        consumed_today = sum(
            (meal.food_item.calories_per_100g * meal.quantity_in_grams) / 100 
            for meal in today_meals
        )

        remaining_calories = target_calories - consumed_today
        if remaining_calories <= 0:
            return Response({
                'remaining_calories': round(remaining_calories, 2),
                'message': 'You have hit or exceeded your calorie goal for today! No more food suggested.',
                'suggestions': []
            })

        # 3. Find top 10 most frequently eaten foods from history
        frequent_foods = MealLog.objects.filter(user=user)\
            .values('food_item')\
            .annotate(times_eaten=Count('food_item'))\
            .order_by('-times_eaten')[:10]
            
        food_ids = [item['food_item'] for item in frequent_foods]
        foods = FoodItem.objects.filter(id__in=food_ids)

        # 4. Filter to find foods that fit (assuming a standard 100g portion)
        suggestions = []
        for food in foods:
            if food.calories_per_100g <= remaining_calories + 50:  # Allow a tiny bit of wiggle room
                suggestions.append({
                    'id': food.id,
                    'name': food.name,
                    'calories_per_100g': food.calories_per_100g,
                    'protein': food.protein,
                    'carbs': food.carbs,
                    'fats': food.fats
                })

        return Response({
            'target_calories': target_calories,
            'consumed_today': round(consumed_today, 2),
            'remaining_calories': round(remaining_calories, 2),
            'message': f"Based on your history, here are foods you like that fit your remaining {round(remaining_calories, 0)} calories:",
            'suggestions': suggestions
        })


class CaloriePredictionView(APIView):
    """
    GET /api/stats/prediction/
    Analyzes the last 14 days of activity to predict/adjust calorie needs.
    """
    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        user = request.user
        today = timezone.now().date()
        two_weeks_ago = today - timezone.timedelta(days=14)

        # Look at the last 14 days of workouts
        recent_workouts = ExerciseLog.objects.filter(user=user, date__gte=two_weeks_ago).select_related('exercise')
        
        total_duration = sum(w.duration_in_minutes for w in recent_workouts)
        avg_duration_per_day = total_duration / 14 

        if avg_duration_per_day > 45:
            activity_level = "High"
            suggestion = "You have been highly active over the last 2 weeks. Consider increasing your daily calorie target by 200-300 calories to prevent fatigue and support recovery."
        elif avg_duration_per_day > 20:
            activity_level = "Moderate"
            suggestion = "You have a solid, moderate activity level. Your current calorie targets should be perfectly fine."
        elif avg_duration_per_day > 0:
            activity_level = "Low"
            suggestion = "Your activity level has been relatively low recently. If your goal is weight loss, ensure your diet is strictly dialed in."
        else:
            activity_level = "None"
            suggestion = "No activity logged in the past 14 days. Try to incorporate at least 20 minutes of movement a day."

        return Response({
            'period': 'Last 14 Days',
            'average_workout_minutes_per_day': round(avg_duration_per_day, 1),
            'detected_activity_level': activity_level,
            'ai_recommendation': suggestion
        })


class HabitDetectionView(APIView):
    """
    GET /api/stats/habits/
    Checks if the user has been consistently tracking. Returns warnings if they are falling off.
    """
    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        user = request.user
        today = timezone.now().date()

        last_meal = MealLog.objects.filter(user=user).order_by('-date').first()
        last_workout = ExerciseLog.objects.filter(user=user).order_by('-date').first()

        flags = []

        # Check meal tracking consistency
        if not last_meal:
            flags.append("You haven't logged any meals yet! Start tracking to get personalized insights.")
        else:
            days_since_meal = (today - last_meal.date).days
            if days_since_meal >= 2:
                flags.append(f"It's been {days_since_meal} days since you last logged a meal. Don't break your streak! Log something today.")

        # Check workout consistency
        if not last_workout:
            flags.append("You haven't logged any workouts yet! Even a 10-minute walk counts.")
        else:
            days_since_workout = (today - last_workout.date).days
            if days_since_workout >= 5:
                flags.append(f"It's been {days_since_workout} days since your last workout. It's time to get moving!")
            elif days_since_workout == 0:
                flags.append("Great job working out today! Keep the momentum going.")

        if not flags:
            flags.append("You are perfectly on track. Excellent consistency!")

        return Response({
            'date_checked': str(today),
            'habit_flags': flags
        })
