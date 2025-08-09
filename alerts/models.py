from django.db import models
from accounts.models import User

# Create your models here.

class Alert(models.Model):
    SEVERITY_CHOICES = (
        ('info', 'Info'),
        ('warning', 'Warning'),
        ('critical', 'Critical'),
    )
    TYPES = (
        ('slack', 'Slack'),
        ('process', 'Process'),
        ('other', 'Other'),
    )
    STATUS_CHOICES = [
        ('new', 'New'),
        ('acknowledged', 'Acknowledged'),
        ('resolved', 'Resolved'),
        ('ignored', 'Ignored'),
    ]

    type = models.CharField(max_length=10, choices=TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    handler = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now_add=True)
    slack_message_ts = models.CharField(max_length=100, null=True, blank=True)
    slack_channel_id = models.CharField(max_length=100, null=True, blank=True)


    def __str__(self):
        return f"[{self.severity.upper()}] {self.title}"

class AlertLog(models.Model):
    ACTION_CHOICES = [
        ('created', 'Created'),
        ('acknowledged', 'Acknowledged'),
        ('resolved', 'Resolved'),
        ('ignored', 'Ignored'),
        ('reopened', 'Reopened'), 
    ]

    alert = models.ForeignKey(Alert, on_delete=models.CASCADE, related_name='logs')
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    timestamp = models.DateTimeField(auto_now_add=True)
    source = models.CharField(max_length=50, default='Dashboard')

    def __str__(self):
        return f"{self.alert.title} - {self.action} by {self.user or 'System'} at {self.timestamp}"



