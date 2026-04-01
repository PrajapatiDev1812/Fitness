from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class ChatSession(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_sessions')
    created_at = models.DateTimeField(auto_now_add=True)
    title = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Session {self.id} - {self.user.username}"

class ChatMessage(models.Model):
    ROLE_CHOICES = (
        ('user', 'User'),
        ('model', 'Model'),
    )
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['timestamp']

    def __str__(self):
        return f"{self.role.capitalize()} at {self.timestamp}"

class UserAIUsage(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='ai_usage')
    daily_count = models.IntegerField(default=0)
    last_request_time = models.DateTimeField(auto_now_add=True)
    last_reset_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.daily_count} requests today"

class GlobalAIUsage(models.Model):
    """Singleton model to track global AI usage limits"""
    # Using specific ID to ensure only one record
    # Actually simpler to just filter by date, but since we want to know total requests today,
    # let's just keep track of the count and reset the date.
    total_requests_today = models.IntegerField(default=0)
    last_reset_date = models.DateField(auto_now_add=True)
    
    def save(self, *args, **kwargs):
        # Enforce singleton
        self.pk = 1
        super(GlobalAIUsage, self).save(*args, **kwargs)

    def __str__(self):
        return f"Global Usage: {self.total_requests_today} on {self.last_reset_date}"
