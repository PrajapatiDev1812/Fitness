import os, django, sys
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

# Force UTF-8 output for Windows console
if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from django.contrib.auth.models import User
from assistant.services.context_service import get_user_context
from assistant.services.prompt_builder import get_system_instruction
from assistant.services.gemini_service import generate_chat_response

# 1. Get the Test User
try:
    user = User.objects.get(username='DEV')
    print(f"Testing for user: {user.username}")
except Exception as e:
    print(f"User DEV not found, checking all users...")
    user = User.objects.first()
    print(f"Using alternative user: {user.username}")

# 2. Get Context and Prompt
user_context = get_user_context(user)
system_instruction = get_system_instruction(user_context)

# 3. Test Gemini
try:
    print("\n--- SENDING MESSAGE TO GEMINI ---")
    response = generate_chat_response(
        system_instruction=system_instruction,
        chat_history=[],
        new_message="Suggest a high protein breakfast today?"
    )
    print("\nAI RESPONSE SUCCESS! Length:", len(response))
    print("Content preview:", response[:100].replace('\n', ' '))
except Exception:
    import traceback
    print("\n--- REPRODUCTION FAILED ---")
    traceback.print_exc()
