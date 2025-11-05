from rest_framework import viewsets, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Q
from .models import Conversation, Message
from .serializers import ConversationSerializer, MessageSerializer
from .ai_module import AIModule

class ConversationViewSet(viewsets.ModelViewSet):
    queryset = Conversation.objects.all()
    serializer_class = ConversationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return self.queryset.filter(user=self.request.user)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_conversation_and_message(request):
    title = request.data.get('title', 'New Conversation')
    conversation = Conversation.objects.create(user=request.user, title=title)
    message_content = request.data.get('message')
    if message_content:
        ai_response = AIModule.chat(message_content, conversation.messages.all())
        Message.objects.create(conversation=conversation, content=message_content, sender='user')
        Message.objects.create(conversation=conversation, content=ai_response, sender='ai')
    return Response(ConversationSerializer(conversation).data, status=status.HTTP_201_CREATED)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def end_conversation(request, pk):
    conversation = Conversation.objects.get(id=pk, user=request.user)
    conversation.status = 'ended'
    conversation.end_timestamp = timezone.now()
    conversation.summary = AIModule.summarize(conversation.messages.all())
    conversation.save()
    AIModule.generate_embeddings(conversation)
    return Response({'message': 'Conversation ended and summarized'})

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def query_past_conversations(request):
    query = request.data.get('query')
    filters = request.data.get('filters', {})
    response = AIModule.query_past(query, request.user, filters)
    return Response({'response': response})