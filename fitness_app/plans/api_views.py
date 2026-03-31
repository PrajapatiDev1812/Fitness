from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from .models import DietPlan, ExercisePlan
from .serializers import DietPlanSerializer, ExercisePlanSerializer


class DietPlanListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/plans/diet/   — List diet plans for the authenticated user.
    POST /api/plans/diet/   — Create a new diet plan.
    """
    serializer_class = DietPlanSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return DietPlan.objects.filter(user=self.request.user).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ExercisePlanListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/plans/exercise/   — List exercise plans for the authenticated user.
    POST /api/plans/exercise/   — Create a new exercise plan.
    """
    serializer_class = ExercisePlanSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        return ExercisePlan.objects.filter(user=self.request.user).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
