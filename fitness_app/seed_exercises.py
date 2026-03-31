import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from tracker.models import Exercise

# List of standard exercises with their MET (Calories burned per minute) and Target Muscle Group
# Values are approximate MET / 60 to get per-minute kcals for a generic 70kg person.
# For example, MET of 8.0 = ~9.3 kcal/min.
EXERCISES = [
    {"name": "Walking (Brisk)", "target_muscle_group": "Legs/Cardio", "calories_burned_per_minute": 5.0},
    {"name": "Running (Jogging)", "target_muscle_group": "Cardio/Legs", "calories_burned_per_minute": 11.5},
    {"name": "Running (Fast)", "target_muscle_group": "Cardio/Legs", "calories_burned_per_minute": 15.0},
    {"name": "Cycling (Moderate)", "target_muscle_group": "Legs/Cardio", "calories_burned_per_minute": 8.5},
    {"name": "Swimming (Freestyle)", "target_muscle_group": "Full Body/Cardio", "calories_burned_per_minute": 10.0},
    {"name": "Weightlifting (General)", "target_muscle_group": "Full Body/Strength", "calories_burned_per_minute": 6.0},
    {"name": "Weightlifting (Heavy)", "target_muscle_group": "Full Body/Strength", "calories_burned_per_minute": 8.0},
    {"name": "Yoga", "target_muscle_group": "Full Body/Flexibility", "calories_burned_per_minute": 3.5},
    {"name": "Pilates", "target_muscle_group": "Core/Flexibility", "calories_burned_per_minute": 4.0},
    {"name": "HIIT (High Intensity Interval)", "target_muscle_group": "Full Body/Cardio", "calories_burned_per_minute": 13.0},
    {"name": "Jump Rope", "target_muscle_group": "Cardio/Calves", "calories_burned_per_minute": 14.0},
    {"name": "Rowing Machine (Moderate)", "target_muscle_group": "Back/Arms/Cardio", "calories_burned_per_minute": 8.5},
    {"name": "Stair Climber", "target_muscle_group": "Legs/Cardio", "calories_burned_per_minute": 10.0},
    {"name": "Aerobics (High Impact)", "target_muscle_group": "Cardio", "calories_burned_per_minute": 8.5},
    {"name": "Dancing", "target_muscle_group": "Cardio/Full Body", "calories_burned_per_minute": 6.0},
    {"name": "Boxing (Punching Bag)", "target_muscle_group": "Arms/Cardio", "calories_burned_per_minute": 7.0},
    {"name": "Martial Arts", "target_muscle_group": "Full Body/Cardio", "calories_burned_per_minute": 11.0},
    {"name": "Push-ups (Vigorous)", "target_muscle_group": "Chest/Triceps/Core", "calories_burned_per_minute": 9.0},
    {"name": "Squats", "target_muscle_group": "Legs/Glutes", "calories_burned_per_minute": 7.0},
    {"name": "Lunges", "target_muscle_group": "Legs", "calories_burned_per_minute": 6.5},
    {"name": "Plank", "target_muscle_group": "Core", "calories_burned_per_minute": 4.0},
]

def seed_exercises():
    counts = 0
    for ex_data in EXERCISES:
        obj, created = Exercise.objects.get_or_create(
            name=ex_data['name'],
            defaults={
                'calories_burned_per_minute': ex_data['calories_burned_per_minute']
            }
        )
        if created:
            counts += 1
            print(f"Added: {obj.name}")
        else:
            print(f"Already exists: {obj.name}")
    print(f"Successfully seeded {counts} new exercises!")

if __name__ == '__main__':
    seed_exercises()
