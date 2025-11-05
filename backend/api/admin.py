from django.contrib import admin
from .models import Conversation, Message, Embedding

admin.site.register(Conversation)
admin.site.register(Message)
admin.site.register(Embedding)