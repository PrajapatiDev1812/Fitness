from django.urls import path
from .api_views import DietPlanListCreateView, ExercisePlanListCreateView
from .ai_views import GenerateDietPlanView, GenerateExercisePlanView

urlpatterns = [
    path('plans/diet/', DietPlanListCreateView.as_view(), name='api-diet-plans'),
    path('plans/diet/auto/', GenerateDietPlanView.as_view(), name='api-diet-auto'),
    
    path('plans/exercise/', ExercisePlanListCreateView.as_view(), name='api-exercise-plans'),
    path('plans/exercise/auto/', GenerateExercisePlanView.as_view(), name='api-exercise-auto'),
]
