import os
import sys
import django
import psutil

sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/..")
print(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "jdashboard.settings")
django.setup()

from utils.slack_msg import send_slack_message

#def example_view(request):
send_slack_message("🚨 *New Alert*: High CPU usage on server!")
#return HttpResponse("Message sent!")


