import json
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
import google.generativeai as genai
from django.conf import settings
from .models import FoodItem, Exercise
from assistant.services.rate_limiter import check_ai_limits

def get_gemini_model():
    """Helper to initialize properly."""
    api_key = getattr(settings, 'GEMINI_API_KEY', None)
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set.")
    genai.configure(api_key=api_key)
    # Force JSON output mode for precise data generation
    return genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        generation_config={"response_mime_type": "application/json"}
    )

class GlobalFoodSearchAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        query = request.data.get('query', '').strip()
        if not query:
            return Response({"error": "Query is required"}, status=status.HTTP_400_BAD_REQUEST)

        # 1. Ask Gemini to act as a pure JSON macro database
        # Rate Limit Check
        try:
            limit_data = check_ai_limits(request.user)
        except Exception as e:
            # Re-raise standard DRF throttling/permission exceptions so they return 429/403/503 properly
            raise e

        prompt = f"""
        You are a nutritional database. Given the user's food query: "{query}", 
        provide the most accurate estimation of its macronutrients per 100 grams.
        Always return ONLY a valid JSON object with the following structure:
        {{
            "name": "Proper Name of Food (e.g., Authentic Chicken Tikka Masala)",
            "calories_per_100g": 150.5,
            "protein": 12.0,
            "carbs": 5.5,
            "fats": 8.0
        }}
        """
        
        try:
            model = get_gemini_model()
            response = model.generate_content(prompt)
            data = json.loads(response.text)
            
            # Ensure it fits the model constraints
            name = data.get("name", query)[:100]
            kcal = float(data.get("calories_per_100g", 0))
            protein = float(data.get("protein", 0))
            carbs = float(data.get("carbs", 0))
            fats = float(data.get("fats", 0))

            # Optional: Check if we already have it to prevent duplicates
            food_item, created = FoodItem.objects.get_or_create(
                name__iexact=name,
                defaults={
                    "name": name,
                    "calories_per_100g": kcal,
                    "protein": protein,
                    "carbs": carbs,
                    "fats": fats
                }
            )

            return Response({
                "id": food_item.id,
                "name": food_item.name,
                "calories_per_100g": food_item.calories_per_100g,
                "protein": food_item.protein,
                "carbs": food_item.carbs,
                "fats": food_item.fats,
                "is_new": created,
                "ai_requests_remaining": limit_data["remaining_requests"],
                "ai_requests_max": limit_data["max_requests"]
            }, status=status.HTTP_200_OK)

        except Exception as e:
            print("Gemini API Error (Food):", e)
            return Response({"error": "Failed to generate food data from AI."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class GlobalExerciseSearchAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        query = request.data.get('query', '').strip()
        if not query:
            return Response({"error": "Query is required"}, status=status.HTTP_400_BAD_REQUEST)

        # Rate Limit Check
        try:
            limit_data = check_ai_limits(request.user)
        except Exception as e:
            raise e

        prompt = f"""
        You are a fitness sciences database. Given the user's exercise query: "{query}", 
        1. Estimate the average calories burned PER MINUTE for a generic 70kg person doing this exercise continuously.
        2. Write a concise, 2-3 step guide on how to perform it properly.
        
        Always return ONLY a valid JSON object with the following structure:
        {{
            "name": "Proper Name of Exercise Formulation",
            "calories_burned_per_minute": 8.5,
            "instructions": "Step 1: ... Step 2: ..."
        }}
        """
        
        try:
            model = get_gemini_model()
            response = model.generate_content(prompt)
            data = json.loads(response.text)
            
            name = data.get("name", query)[:100]
            cals_per_min = float(data.get("calories_burned_per_minute", 0))
            instructions = data.get("instructions", "Instructions not available.")

            import urllib.parse
            # Dynamically construct the foolproof YouTube search URL
            query_encoded = urllib.parse.quote(f"how to do {name} exercise properly")
            video_link = f"https://www.youtube.com/results?search_query={query_encoded}"

            exercise_item, created = Exercise.objects.get_or_create(
                name__iexact=name,
                defaults={
                    "name": name,
                    "calories_burned_per_minute": cals_per_min,
                    "instructions": instructions,
                    "video_link": video_link
                }
            )

            # If the exercise already existed but lacked instructions/video, update it
            if not created and (not exercise_item.instructions or not exercise_item.video_link):
                exercise_item.instructions = instructions
                exercise_item.video_link = video_link
                exercise_item.save()

            return Response({
                "id": exercise_item.id,
                "name": exercise_item.name,
                "calories_burned_per_minute": exercise_item.calories_burned_per_minute,
                "instructions": exercise_item.instructions,
                "video_link": exercise_item.video_link,
                "is_new": created,
                "ai_requests_remaining": limit_data["remaining_requests"],
                "ai_requests_max": limit_data["max_requests"]
            }, status=status.HTTP_200_OK)

        except Exception as e:
            print("Gemini API Error (Exercise):", e)
            return Response({"error": "Failed to generate exercise data from AI."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
