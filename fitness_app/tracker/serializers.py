from rest_framework import serializers
from .models import FoodItem, MealLog, Exercise, ExerciseLog


class FoodItemSerializer(serializers.ModelSerializer):
    """Serializer for nutrition database food items."""

    class Meta:
        model = FoodItem
        fields = ('id', 'name', 'calories_per_100g', 'protein', 'carbs', 'fats')


class MealLogSerializer(serializers.ModelSerializer):
    """Serializer for meal tracking logs."""
    food_item_name = serializers.CharField(source='food_item.name', read_only=True)
    total_calories = serializers.SerializerMethodField()
    total_protein = serializers.SerializerMethodField()
    total_carbs = serializers.SerializerMethodField()
    total_fats = serializers.SerializerMethodField()

    class Meta:
        model = MealLog
        fields = (
            'id', 'user', 'food_item', 'food_item_name',
            'quantity_in_grams', 'date', 'time', 'total_calories',
            'total_protein', 'total_carbs', 'total_fats',
        )
        read_only_fields = ('id', 'user', 'date', 'time', 'total_calories')

    def get_total_calories(self, obj):
        return obj.total_calories()
        
    def get_total_protein(self, obj):
        return round((obj.food_item.protein * obj.quantity_in_grams) / 100, 2)
        
    def get_total_carbs(self, obj):
        return round((obj.food_item.carbs * obj.quantity_in_grams) / 100, 2)
        
    def get_total_fats(self, obj):
        return round((obj.food_item.fats * obj.quantity_in_grams) / 100, 2)


class ExerciseSerializer(serializers.ModelSerializer):
    """Serializer for exercises in the database."""

    class Meta:
        model = Exercise
        fields = ('id', 'name', 'calories_burned_per_minute', 'instructions', 'video_link')


class ExerciseLogSerializer(serializers.ModelSerializer):
    """Serializer for workout tracking logs."""
    exercise_name = serializers.CharField(source='exercise.name', read_only=True)
    total_calories_burned = serializers.SerializerMethodField()

    class Meta:
        model = ExerciseLog
        fields = (
            'id', 'user', 'exercise', 'exercise_name',
            'duration_in_minutes', 'date', 'time', 'total_calories_burned',
        )
        read_only_fields = ('id', 'user', 'date', 'time', 'total_calories_burned')

    def get_total_calories_burned(self, obj):
        return obj.total_calories_burned()
