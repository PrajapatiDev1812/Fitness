from django.utils import timezone
from accounts.models import UserProfile
from tracker.models import MealLog, ExerciseLog

def get_user_context(user):
    """
    Fetches the user's profile, goals, and today's logs to provide 
    hyper-personalized context to the AI.
    """
    # 1. Fetch Profile
    try:
        profile = UserProfile.objects.get(user=user)
        profile_data = {
            "age": profile.age,
            "gender": profile.gender,
            "height_cm": profile.height,
            "weight_kg": profile.weight,
            "medical_conditions": profile.medical_conditions or "None reported",
            "fitness_goal": profile.get_fitness_goal_display(),
            "preferred_workout_time": profile.preferred_workout_time or "Any",
        }
    except UserProfile.DoesNotExist:
        profile_data = {"error": "User profile not fully set up."}

    # 2. Fetch Today's Activity
    today = timezone.now().date()
    
    # Meals
    meals_today = MealLog.objects.filter(user=user, date=today)
    total_calories_consumed = sum(meal.total_calories() for meal in meals_today)
    total_protein = sum((meal.food_item.protein * meal.quantity_in_grams) / 100 for meal in meals_today)
    
    # Workouts
    workouts_today = ExerciseLog.objects.filter(user=user, date=today)
    total_calories_burned = sum(workout.total_calories_burned() for workout in workouts_today)

    activity_data = {
        "today_calories_consumed": round(total_calories_consumed, 1),
        "today_protein_consumed_g": round(total_protein, 1),
        "today_calories_burned_active": round(total_calories_burned, 1),
    }

    # 3. Compile String Context for Prompt
    context_str = "--- LIVE USER CONTEXT ---\n"
    for k, v in profile_data.items():
        if v:
            context_str += f"- {k.replace('_', ' ').title()}: {v}\n"
    
    context_str += "\n--- TODAY'S LOGS ---\n"
    context_str += f"- Consumed Calories: {activity_data['today_calories_consumed']} kcal\n"
    context_str += f"- Protein Consumed: {activity_data['today_protein_consumed_g']} g\n"
    context_str += f"- Burned via Exercise: {activity_data['today_calories_burned_active']} kcal\n"
    
    return context_str
