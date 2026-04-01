from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from .models import ChatSession, ChatMessage
from .services.context_service import get_user_context
from .services.prompt_builder import get_system_instruction
from .services.gemini_service import generate_chat_response, generate_title
from .services.rate_limiter import check_ai_limits
from .serializers import ChatSessionSerializer, ChatMessageSerializer

class ChatSessionListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        sessions = ChatSession.objects.filter(user=request.user).order_by('-created_at')
        serializer = ChatSessionSerializer(sessions, many=True)
        return Response(serializer.data)

class ChatSessionDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, session_id):
        try:
            session = ChatSession.objects.get(id=session_id, user=request.user)
            messages = session.messages.all().order_by('timestamp')
            serializer = ChatMessageSerializer(messages, many=True)
            return Response({
                "session": ChatSessionSerializer(session).data,
                "messages": serializer.data
            })
        except ChatSession.DoesNotExist:
            return Response({"error": "Session not found"}, status=status.HTTP_404_NOT_FOUND)

    def delete(self, request, session_id):
        try:
            session = ChatSession.objects.get(id=session_id, user=request.user)
            session.delete()
            return Response({"message": "Session deleted successfully"}, status=status.HTTP_200_OK)
        except ChatSession.DoesNotExist:
            return Response({"error": "Session not found"}, status=status.HTTP_404_NOT_FOUND)

class ChatAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        data = request.data
        
        user_message = data.get('message', '').strip()
        session_id = data.get('session_id')

        if not user_message:
            return Response({"error": "Message is required"}, status=status.HTTP_400_BAD_REQUEST)

        # 1. Enforce AI Rate Limits
        limit_data = check_ai_limits(user)

        # 2. Handle Session
        is_new_session = False
        if session_id:
            try:
                session = ChatSession.objects.get(id=session_id, user=user)
            except ChatSession.DoesNotExist:
                return Response({"error": "Session not found"}, status=status.HTTP_404_NOT_FOUND)
        else:
            # Create a new session with a placeholder title
            is_new_session = True
            session = ChatSession.objects.create(user=user, title="New Chat...")
        
        # 2. Retrieve Past Chat History (Force evaluation BEFORE saving new message)
        chat_history = list(ChatMessage.objects.filter(session=session).order_by('timestamp'))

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

        # 7. Generate Smart Title for new sessions
        if is_new_session:
            new_title = generate_title(user_message)
            session.title = new_title
            session.save()

        return Response({
            "session_id": session.id,
            "session_title": session.title,
            "role": "model",
            "message": ai_response_text,
            "ai_requests_remaining": limit_data["remaining_requests"],
            "ai_requests_max": limit_data["max_requests"]
        }, status=status.HTTP_200_OK)
