import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from django.conf import settings
import google.generativeai as genai

api_key = getattr(settings, 'GEMINI_API_KEY', None)
genai.configure(api_key=api_key)

print("--- TESTING gemini-1.5-flash ---")
model = genai.GenerativeModel(model_name="gemini-1.5-flash")
try:
    response = model.generate_content("Hi!")
    print("SUCCESS 1.5-flash:", response.text)
except Exception as e:
    print("FAILED 1.5-flash:", e)
