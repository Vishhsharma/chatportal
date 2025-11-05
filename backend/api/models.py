from django.db import models
from django.contrib.auth.models import User

class Conversation(models.Model):
    STATUS_CHOICES = [('active', 'Active'), ('ended', 'Ended')]
    title = models.CharField(max_length=255)
    start_timestamp = models.DateTimeField(auto_now_add=True)
    end_timestamp = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='active')
    summary = models.TextField(null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)

class Message(models.Model):
    SENDER_CHOICES = [('user', 'User'), ('ai', 'AI')]
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    content = models.TextField()
    sender = models.CharField(max_length=10, choices=SENDER_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)
    sentiment = models.FloatField(null=True, blank=True)
    topics = models.JSONField(null=True, blank=True)

class Embedding(models.Model):
    CONTENT_TYPE_CHOICES = [('conversation', 'Conversation'), ('message', 'Message')]
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE)
    message = models.ForeignKey(Message, on_delete=models.CASCADE, null=True, blank=True)
    embedding = models.JSONField()  # List of floats
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPE_CHOICES)