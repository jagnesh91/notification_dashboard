
import os
import django

# Ensure Django settings are loaded when running outside shell
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "jdashboard.settings")
#django.setup()

from accounts.models import User

def create_user(username, email, password):
    if not User.objects.filter(username=username).exists():
        User.objects.create_user(username=username, email=email, password=password)
        print(f"User '{username}' created.")
    else:
        print(f"User '{username}' already exists.")

create_user("user1", "user1@example.com", "password123")
create_user("user2", "user2@example.com", "password456")


