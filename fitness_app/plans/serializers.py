from rest_framework import serializers
from .models import DietPlan, ExercisePlan


class DietPlanSerializer(serializers.ModelSerializer):
    """Serializer for diet recommendation plans."""

    class Meta:
        model = DietPlan
        fields = ('id', 'user', 'title', 'description', 'target_calories', 'created_at')
        read_only_fields = ('id', 'user', 'created_at')


class ExercisePlanSerializer(serializers.ModelSerializer):
    """Serializer for exercise recommendation plans."""

    class Meta:
        model = ExercisePlan
        fields = ('id', 'user', 'title', 'description', 'target_burn_calories', 'created_at')
        read_only_fields = ('id', 'user', 'created_at')
