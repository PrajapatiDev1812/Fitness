from rest_framework import generics
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from .models import UserProfile


class GoalProgressView(APIView):
    """
    GET /api/profile/progress/
    Compares the user's current health stats against their goals.
    """
    permission_classes = (IsAuthenticated,)

    def get(self, request, *args, **kwargs):
        try:
            profile = UserProfile.objects.get(user=request.user)
        except UserProfile.DoesNotExist:
            return Response({'error': 'Profile not found.'}, status=404)

        # Baseline logic: calculate approximate BMR using Mifflin-St Jeor
        # BMR = 10W + 6.25H - 5A + S (S = +5 for male, -161 for female)
        bmr = None
        if profile.weight and profile.height and profile.age and profile.gender:
            bmr = (10 * profile.weight) + (6.25 * profile.height) - (5 * profile.age)
            if profile.gender.lower() == 'male':
                bmr += 5
            elif profile.gender.lower() == 'female':
                bmr -= 161

        return Response({
            'current_weight_kg': profile.weight,
            'goal': profile.get_fitness_goal_display(),
            'estimated_bmr_calories': round(bmr, 0) if bmr else None,
            'advice': self._get_advice(profile.fitness_goal, bmr)
        })

    def _get_advice(self, goal, bmr):
        if not bmr:
            return "Please update your profile with weight, height, age, and gender to receive goal advice."

        if goal == 'lose':
            return f"To lose weight, try aiming for {round(bmr - 500, 0)} net calories per day."
        elif goal == 'gain':
            return f"To build mass, try aiming for {round(bmr + 300, 0)} net calories per day."
        elif goal == 'muscle':
            return f"To build muscle, eat at maintenance ({round(bmr, 0)} cals) with high protein, or a slight surplus."
        else:
            return f"To maintain your current weight, aim for {round(bmr, 0)} net calories per day."
