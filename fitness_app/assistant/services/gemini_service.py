import os
import google.generativeai as genai
from django.conf import settings
import traceback

# Reverted to your implemented version
GEMINI_MODEL_NAME = "gemini-2.5-flash"

def initialize_gemini():
    """Configure Gemini with the API key from settings."""
    api_key = getattr(settings, 'GEMINI_API_KEY', None)
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set in Django settings.")
    genai.configure(api_key=api_key)

def generate_chat_response(system_instruction, chat_history, new_message):
    """
    Sends a message to Gemini and returns the response text.
    Handles conversation history and system instructions.
    """
    initialize_gemini()
    try:
        model = genai.GenerativeModel(
            model_name=GEMINI_MODEL_NAME,
            system_instruction=system_instruction,
        )

        # Convert Django QuerySet history to Gemini-compatible format
        history = []
        for msg in chat_history:
            history.append({
                "role": "user" if msg.role == 'user' else "model",
                "parts": [msg.content]
            })

        # Start a chat session with history
        chat = model.start_chat(history=history)
        
        response = chat.send_message(new_message)
        return response.text

    except Exception as e:
        print("--- GEMINI API ERROR ---")
        traceback.print_exc()
        return f"I'm sorry, I'm having trouble connecting to my brain right now. (Error: {str(e)[:100]})"

def generate_title(user_message):
    """
    Asks Gemini to generate a short 2-3 word title based on the first user message.
    """
    initialize_gemini()
    try:
        model = genai.GenerativeModel(model_name=GEMINI_MODEL_NAME)
        prompt = f"Summarize this fitness request in exactly 2-3 words for a chat title (no quotes, no punctuation): {user_message}"
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"Error generating title: {e}")
        return user_message[:30] + "..."
