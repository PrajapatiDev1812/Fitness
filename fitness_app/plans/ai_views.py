from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.utils import timezone
from .models import DietPlan, ExercisePlan
from accounts.models import UserProfile
import random

class GenerateDietPlanView(APIView):
    """
    POST /api/plans/diet/auto/
    Automatically generates a personalized DietPlan based on the user's Profile (BMR and fitness_goal).
    """
    permission_classes = (IsAuthenticated,)

    def post(self, request, *args, **kwargs):
        try:
            profile = UserProfile.objects.get(user=request.user)
        except UserProfile.DoesNotExist:
            return Response({'error': 'Profile not found. Please complete your profile first.'}, status=status.HTTP_400_BAD_REQUEST)

        # Baseline logic: calculate approximate BMR using Mifflin-St Jeor
        bmr = None
        if profile.weight and profile.height and profile.age and profile.gender:
            bmr = (10 * profile.weight) + (6.25 * profile.height) - (5 * profile.age)
            if profile.gender.lower() == 'male':
                bmr += 5
            elif profile.gender.lower() == 'female':
                bmr -= 161
        
        if not bmr:
             return Response({'error': 'Please update your profile with weight, height, age, and gender to generate a plan.'}, status=status.HTTP_400_BAD_REQUEST)

        # Apply goal modifiers
        target_calories = bmr
        goal_text = profile.get_fitness_goal_display()
        
        if profile.fitness_goal == 'lose':
            target_calories -= 500  # 500 calorie deficit
            description = f"Automated Fat Loss Plan. Aiming for a 500 calorie daily deficit to lose ~0.5kg/week."
        elif profile.fitness_goal == 'gain':
            target_calories += 300  # 300 calorie surplus
            description = f"Automated Mass Gain Plan. Aiming for a 300 calorie daily surplus."
        elif profile.fitness_goal == 'muscle':
            description = f"Automated Recomp Plan. Aiming for maintenance calories with high protein."
        else:
            description = f"Automated Maintenance Plan. Aiming for your exact BMR."

        # Generate the plan
        plan = DietPlan.objects.create(
            user=request.user,
            title=f"Auto-Generated Diet ({goal_text})",
            description=description,
            target_calories=round(target_calories, 0),
        )

        return Response({
            'message': 'Diet plan generated successfully.',
            'plan_id': plan.id,
            'title': plan.title,
            'description': plan.description,
            'target_calories': plan.target_calories
        }, status=status.HTTP_201_CREATED)


class GenerateExercisePlanView(APIView):
    """
    POST /api/plans/exercise/auto/
    Automatically generates an ExercisePlan based on the user's fitness goal.
    """
    permission_classes = (IsAuthenticated,)

    def post(self, request, *args, **kwargs):
        try:
            profile = UserProfile.objects.get(user=request.user)
        except UserProfile.DoesNotExist:
            return Response({'error': 'Profile not found. Please complete your profile first.'}, status=status.HTTP_400_BAD_REQUEST)

        goal = profile.fitness_goal
        goal_text = profile.get_fitness_goal_display()
        
        # Build logic based on goal
        if goal == 'lose':
            description = "High intensity routine focused on maximum calorie expenditure. 4 days of cardio, 2 days of circuit training."
            workouts_per_week = 6
        elif goal == 'gain':
            description = "Heavy compound lift routine. Focus on progressive overload. 4 days lifting, 1 day light active recovery."
            workouts_per_week = 4
        elif goal == 'muscle':
            description = "Hypertrophy-focused 'Push/Pull/Legs' split. 6 days per week."
            workouts_per_week = 6
        else:
             description = "Balanced routine. 3 days of resistance training, 2 days of cardio."
             workouts_per_week = 5

        # Generate the plan
        plan = ExercisePlan.objects.create(
            user=request.user,
            title=f"Auto-Generated Routine ({goal_text})",
            description=description,
            workouts_per_week=workouts_per_week
        )

        return Response({
            'message': 'Exercise plan generated successfully.',
            'plan_id': plan.id,
            'title': plan.title,
            'description': plan.description,
            'workouts_per_week': plan.workouts_per_week
        }, status=status.HTTP_201_CREATED)
