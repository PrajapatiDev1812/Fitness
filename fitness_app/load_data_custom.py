import os
import django
import sys
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.core.serializers import deserialize
from django.db import transaction
from django.contrib.auth.models import User
from accounts.models import UserProfile
from tracker.models import FoodItem, Exercise, MealLog, ExerciseLog
from plans.models import DietPlan, ExercisePlan

def run():
    with open('datadump.json', encoding='utf-8') as f:
        data = json.load(f)

    print(f"Starting load of {len(data)} objects.")

    with transaction.atomic():
        # First pass: Load everything except UserProfiles
        for item in data:
            if item['model'] == 'accounts.userprofile':
                continue
            
            try:
                for ds in deserialize('json', json.dumps([item])):
                    ds.save()
            except Exception as e:
                print(f"Error loading {item['model']} pk={item['pk']}: {e}")

        # Second pass: Process UserProfiles
        # When a User is created during the first pass, Django may automatically
        # trigger a signal or creation logic somewhere that builds an empty UserProfile.
        # We need to delete those auto-generated profiles before saving the dumped ones.
        for item in data:
            if item['model'] == 'accounts.userprofile':
                fields = item['fields']
                user_id = dict(fields).get('user')
                
                if user_id:
                    # Clear out the auto-generated profile to avoid IntegrityError constraint violations
                    UserProfile.objects.filter(user_id=user_id).delete()
                    
                try:
                    for ds in deserialize('json', json.dumps([item])):
                        ds.save()
                    print(f"Successfully loaded profile for user {user_id}")
                except Exception as e:
                    print(f"Error loading profile for user {user_id}: {e}")

    print("Data Migration Complete!")

if __name__ == '__main__':
    run()
