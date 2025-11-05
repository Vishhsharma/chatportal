import os
import openai
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from textblob import TextBlob
from .models import Embedding, Message

openai.api_key = os.getenv('OPENAI_API_KEY')  # Set this in your environment or .env file

class AIModule:
    @staticmethod
    def chat(user_message, context_messages):
        context = "\n".join([f"{m.sender}: {m.content}" for m in context_messages])
        prompt = f"Context:\n{context}\nUser: {user_message}\nAI:"
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[{"role": "system", "content": "You are a helpful AI."}, {"role": "user", "content": prompt}]
        )
        return response['choices'][0]['message']['content']

    @staticmethod
    def summarize(messages):
        content = "\n".join([m.content for m in messages])
        prompt = f"Summarize this conversation: {content}"
        response = openai.ChatCompletion.create(model="gpt-4", messages=[{"role": "user", "content": prompt}])
        return response['choices'][0]['message']['content']

    @staticmethod
    def generate_embeddings(conversation):
        summary_emb = openai.Embedding.create(input=conversation.summary, model="text-embedding-ada-002")['data'][0]['embedding']
        Embedding.objects.create(conversation=conversation, embedding=summary_emb, content_type='conversation')
        for msg in conversation.messages.all():
            msg_emb = openai.Embedding.create(input=msg.content, model="text-embedding-ada-002")['data'][0]['embedding']
            Embedding.objects.create(conversation=conversation, message=msg, embedding=msg_emb, content_type='message')
            msg.sentiment = TextBlob(msg.content).sentiment.polarity
            msg.topics = [word for word in msg.content.split() if len(word) > 4]  # Simple topic extraction
            msg.save()

    @staticmethod
    def query_past(query, user, filters):
        query_emb = openai.Embedding.create(input=query, model="text-embedding-ada-002")['data'][0]['embedding']
        embeddings = Embedding.objects.filter(conversation__user=user)
        if filters.get('date_range'):
            start, end = filters['date_range']
            embeddings = embeddings.filter(conversation__start_timestamp__range=[start, end])
        similarities = []
        for emb in embeddings:
            sim = cosine_similarity([query_emb], [emb.embedding])[0][0]
            similarities.append((emb, sim))
        top_matches = sorted(similarities, key=lambda x: x[1], reverse=True)[:5]
        context = "\n".join([f"From {m.conversation.title}: {m.message.content if m.message else m.conversation.summary}" for m, _ in top_matches])
        prompt = f"Based on past conversations:\n{context}\nAnswer: {query}"
        response = openai.ChatCompletion.create(model="gpt-4", messages=[{"role": "user", "content": prompt}])
        return response['choices'][0]['message']['content']