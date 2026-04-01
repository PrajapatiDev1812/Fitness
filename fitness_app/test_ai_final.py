import os
import django
import sys
from pathlib import Path

# Setup Django environment
sys.path.append(str(Path(__file__).resolve().parent))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from assistant.services.gemini_service import generate_chat_response
from assistant.services.prompt_builder import get_system_instruction

def test_final_ai_behavior():
    # Mock user context
    mock_context = "User Goal: Fat Loss. Weight: 90kg. Height: 180cm. Dietary: Vegetarian. Restrictions: None."
    
    # Get system instruction
    system_instruction = get_system_instruction(mock_context)
    
    # Test query
    test_query = "suggest me a diet plan"
    
    # Generate response
    response = generate_chat_response(
        system_instruction=system_instruction,
        chat_history=[],
        new_message=test_query
    )
    
    with open('ai_debug_output.txt', 'w', encoding='utf-8') as f:
        f.write(response)

if __name__ == "__main__":
    test_final_ai_behavior()
