import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
import json
from django.conf import settings
import google.generativeai as genai

api_key = getattr(settings, 'GEMINI_API_KEY', None)
genai.configure(api_key=api_key)

print("--- TESTING gemini-2.0-flash ---")
model = genai.GenerativeModel(
    model_name="gemini-2.0-flash",
)
try:
    response = model.generate_content("Hi there!")
    print("SUCCESS with 2.0-flash:", response.text)
except Exception as e:
    print("FAILED with 2.0-flash:", e)

print("\n--- TESTING gemini-2.5-flash ---")
model_25 = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
)
try:
    response = model_25.generate_content("Hi there!")
    print("SUCCESS with 2.5-flash:", response.text)
except Exception as e:
    print("FAILED with 2.5-flash:", e)
