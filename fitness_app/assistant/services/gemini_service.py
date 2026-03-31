import os
import google.generativeai as genai
from django.conf import settings

def initialize_gemini():
    """Configure Gemini with the API key from settings."""
    api_key = getattr(settings, 'GEMINI_API_KEY', None)
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not set in Django settings.")
    genai.configure(api_key=api_key)

def generate_chat_response(system_instruction, chat_history, new_message):
    """
    Initializes a Gemini Model with a strict System Instruction.
    Passes previous chat history (if any) and sends the new message.
    """
    initialize_gemini()
    
    # gemini-2.5-flash is fast, reliable, and supports system instructions
    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        system_instruction=system_instruction,
    )

    # Reconstruct history into Gemini's expected format
    formatted_history = []
    for msg in chat_history:
        # Map our roles to Gemini roles ('user' -> 'user', 'model' -> 'model')
        role = msg.role if msg.role in ['user', 'model'] else 'user'
        formatted_history.append({"role": role, "parts": [msg.content]})

    # Start chat with history context
    chat = model.start_chat(history=formatted_history)

    # Send the user's latest query
    try:
        response = chat.send_message(new_message)
        return response.text
    except Exception as e:
        # Handle safety limits, quota limits, or network errors
        import traceback
        print("--- GEMINI API ERROR ---")
        traceback.print_exc()
        return f"I'm sorry, I'm having trouble connecting to my brain right now. (Error: {str(e)[:100]})"
