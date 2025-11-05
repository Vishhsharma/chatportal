from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'conversations', views.ConversationViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('conversations/create/', views.create_conversation_and_message, name='create_conversation'),
    path('conversations/<int:pk>/end/', views.end_conversation, name='end_conversation'),
    path('query/', views.query_past_conversations, name='query_past'),
]