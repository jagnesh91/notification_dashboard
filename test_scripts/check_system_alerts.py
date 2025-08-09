# scripts/check_system_alerts.py

import os
import sys
import django
import psutil

sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/..")

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "jdashboard.settings")
django.setup()

from alerts.models import Alert, AlertLog
from utils.slack_msg import update_slack_message
from django.utils import timezone
from datetime import timedelta

def check_or_create_alert(title, message, severity="warning", source="system", min_interval=10):
    print("Raising Alert for --> "+ title)
    now = timezone.now()
    recent_time_threshold = now - timedelta(minutes=min_interval)

    recent_alert = Alert.objects.filter(
        title=title,
        updated_at__gte=recent_time_threshold
    ).order_by('-updated_at').first()

    if recent_alert and recent_alert.status in ['new', 'acknowledged']:
        # Within interval, update timestamp/message
        print("Already within interval")
        recent_alert.message = message
        recent_alert.severity = severity
        recent_alert.updated_at = now
        recent_alert.save()
        return recent_alert

    elif recent_alert and recent_alert.status in ['resolved', 'ignored']:
        # Re-open the alert
        print("Reopening the closed alert")
        recent_alert.status = 'new'
        recent_alert.handler = None
        recent_alert.message = message
        recent_alert.updated_at = now
        recent_alert.save()
        update_slack_message(recent_alert)

        return recent_alert

    print("Creating New Alert")
    # No recent alert or outside time window — create new
    alert = Alert.objects.create(
        title=title,
        message=message,
        severity=severity,
        status='new'
    )
    return alert


#def create_alert(title, message, severity="warning"):
#    alert = Alert.objects.filter(title=title).first()
#    if alert:
#        alert.message = message
#        alert.severity = severity
#        alert.save()  # will auto-update `updated_at`
#        print(f"Alert updated: {title}")
#    else:
#        Alert.objects.create(title=title, message=message, severity=severity, status='new')
#        print(f"Alert created: {title}")

def check_cpu():
    print("Checking CPU")
    usage = psutil.cpu_percent(interval=1)
    if usage > 10:
        check_or_create_alert(
            "High CPU Usage",
            f"CPU usage is at {usage:.2f}%",
            severity="critical" if usage > 50 else "warning"
        )

def check_disk():
    print("Checking DISK")
    disk = psutil.disk_usage('/')
    free_percent = disk.free / disk.total * 100
    if free_percent < 85:
        check_or_create_alert(
            "Low Disk Space",
            f"Only {free_percent:.2f}% disk space remaining.",
            severity="critical" if free_percent < 75 else "warning"
        )

def check_logged_in_users():
    # For simplicity, count logged-in sessions (Django sessions)
    from django.contrib.sessions.models import Session
    from django.utils.timezone import now
    active_sessions = Session.objects.filter(expire_date__gte=now()).count()
    print("Checking Session")
    if active_sessions > 1:
        check_or_create_alert(
            "High Number of Logged-In Users",
            f"There are currently {active_sessions} active user sessions.",
            severity="info" if active_sessions < 2 else "warning"
        )

if __name__ == "__main__":
    check_cpu()
    check_disk()
    check_logged_in_users()

