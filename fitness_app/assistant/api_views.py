from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from .models import ChatSession, ChatMessage
from .services.context_service import get_user_context
from .services.prompt_builder import get_system_instruction
from .services.gemini_service import generate_chat_response

class ChatAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        data = request.data
        
        user_message = data.get('message', '').strip()
        session_id = data.get('session_id')

        if not user_message:
            return Response({"error": "Message is required"}, status=status.HTTP_400_BAD_REQUEST)

        # 1. Handle Session
        if session_id:
            try:
                session = ChatSession.objects.get(id=session_id, user=user)
            except ChatSession.DoesNotExist:
                return Response({"error": "Session not found"}, status=status.HTTP_404_NOT_FOUND)
        else:
            # Create a new session with an auto-generated title
            title = user_message[:50] + "..." if len(user_message) > 50 else user_message
            session = ChatSession.objects.create(user=user, title=title)
        
        # 2. Retrieve Past Chat History
        chat_history = ChatMessage.objects.filter(session=session).order_by('timestamp')

        # 3. Save User Message
        ChatMessage.objects.create(session=session, role='user', content=user_message)

        # 4. Build System Instruction Context
        user_context = get_user_context(user)
        system_instruction = get_system_instruction(user_context)

        # 5. Call Gemini API
        ai_response_text = generate_chat_response(
            system_instruction=system_instruction,
            chat_history=chat_history,
            new_message=user_message
        )

        # 6. Save AI Response
        ChatMessage.objects.create(session=session, role='model', content=ai_response_text)

        return Response({
            "session_id": session.id,
            "role": "model",
            "message": ai_response_text,
        }, status=status.HTTP_200_OK)
