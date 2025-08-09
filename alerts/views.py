import json
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.shortcuts import render
from django.shortcuts import redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.utils.timezone import datetime
#from django.views.decorators.csrf import csrf_exempt
from django.utils.dateparse import parse_date

from accounts.models import User
from .models import Alert, AlertLog
from utils.slack_msg import update_slack_message

# Create your views here.

@login_required
def home(request):
    status_filter = request.GET.get('status', 'active')  # default to active
    if status_filter == 'resolved':
        alerts = Alert.objects.filter(status='resolved').order_by('-updated_at')
    elif status_filter == 'ignored':
        alerts = Alert.objects.filter(status='ignored').order_by('-updated_at')
    elif status_filter == 'acknowledged':
        alerts = Alert.objects.filter(status='acknowledged').order_by('-updated_at')
    else:  # default or 'active'
        alerts = Alert.objects.exclude(status__in=['resolved', 'ignored']).order_by('-updated_at')

    return render(request, "alerts/home.html", {"alerts": alerts, "filter": status_filter})




#def home(request):
#    #alerts = Alert.objects.filter(acknowledged=False).order_by('-created_at')
#    alerts = Alert.objects.filter(status__in=['new', 'acknowledged']).order_by('-updated_at')
#    return render(request, "alerts/home.html", {"alerts": alerts})


@require_POST
def acknowledge_alert(request, alert_id):
    alert = get_object_or_404(Alert, id=alert_id)
    alert.acknowledged = True
    alert.save()
    return redirect('home')

@login_required
def update_alert_status(request, alert_id):
    if request.method == "POST":
        alert = get_object_or_404(Alert, id=alert_id)
        new_status = request.POST.get("status")
        if new_status in dict(Alert.STATUS_CHOICES):
            alert.status = new_status
            alert.handler = request.user
            alert.save()
            update_slack_message(alert)
    return redirect("home")



def alert_history(request):
    logs = AlertLog.objects.order_by('-timestamp')

    # Optional: Filter by created date
    created_after = request.GET.get('after')
    if created_after:
        logs = logs.filter(timestamp__date__gte=created_after)

    return render(request, 'alerts/history.html', {'logs': logs})


def alert_logs_view(request, alert_id):
    alert = get_object_or_404(Alert, id=alert_id)
    logs = alert.alertlog_set.order_by('-timestamp')  # All logs for this alert
    return render(request, 'alerts/alert_logs.html', {'alert': alert, 'logs': logs})


def alert_logs_by_title(request, title):
    logs = AlertLog.objects.filter(alert__title=title).order_by('-timestamp')
    return render(request, 'alerts/alert_logs_by_title.html', {
        'title': title,
        'logs': logs
    })


def alert_logs_history(request):
    logs = AlertLog.objects.all().order_by('-timestamp')

    title_filter = request.GET.get('title')
    start_date = request.GET.get('start')
    end_date = request.GET.get('end')

    if title_filter:
        logs = logs.filter(alert__title=title_filter)
    if start_date:
        logs = logs.filter(timestamp__date__gte=parse_date(start_date))
    if end_date:
        logs = logs.filter(timestamp__date__lte=parse_date(end_date))

    titles = Alert.objects.values_list('title', flat=True).distinct()

    return render(request, 'alerts/history.html', {
        'logs': logs,
        'titles': titles,
        'selected_title': title_filter,
        'start_date': start_date,
        'end_date': end_date,
    })



@csrf_exempt
def slack_action(request):
    payload = json.loads(request.POST.get("payload", "{}"))
    action = payload.get("actions", [])[0]
    action_id = action.get("action_id")
    alert_id = action.get("value")

    try:
        alert = Alert.objects.get(id=alert_id)
    except Alert.DoesNotExist:
        return JsonResponse({"error": "Alert not found"}, status=404)

    # Update alert status
    if action_id == "acknowledge":
        alert.status = "Acknowledged"
    elif action_id == "ignore":
        alert.status = "Ignored"
    elif action_id == "resolve":
        alert.status = "Resolved"
    elif action_id == "close":
        alert.status = "Closed"
   
    alert.source = 'slack' 
    alert.save()

    return JsonResponse({"text": f"✅ Alert '{alert.title}' marked as {alert.status} via Slack"})

@csrf_exempt
def slack_action_handler_test(request):
    if request.method == 'POST':
        return JsonResponse({'message': 'POST received'})
    return HttpResponse('Only POST allowed', status=405)

@csrf_exempt
def slack_action_handler(request):
    if request.method == 'POST':
        print("✅ Slack action received")
        try:
            print("In slack_action handler")
            payload = json.loads(request.POST.get("payload"))
            print(payload)
            print(payload["actions"][0]["value"])
            value = payload["actions"][0]["value"]
            if ':' in value:
                action_value, action_id = payload["actions"][0]["value"].split(':')
            else:
                action_value = value
                
            username = payload["user"]["username"]
            channel_id = payload["channel"]["id"]
            ts = payload["message"]["ts"]
            #print(payload)
            print("********************")
            print(action_value)
            print(username)
            print("********************")

            try:
                alert = Alert.objects.get(slack_channel_id=channel_id, slack_message_ts=ts)
            except Alert.DoesNotExist:
                return JsonResponse({"error": "Alert not found"}, status=404)

            username_map = {'jagneshn' : 'Jagnesh'}
            try:
                user = User.objects.get(username=username_map[username])
            except User.DoesNotExist:
                user = None  # Fallback if unknown user

            if action_value == "acknowledged":
                alert.status = "acknowledged"
            elif action_value == "ignored":
                alert.status = "ignored"
            elif action_value == "resolved":
                alert.status = "resolved"
            elif action_value == "closed":
                alert.status = "closed"

            alert.handler = user
            print(f"alert.save | {user.username}")
            alert.save()
            print("update_slack_message")
            update_slack_message(alert)

            return JsonResponse({"text": f"✅ Alert updated to {alert.status} by {alert.handler}"})
        except Exception as e:
            print("Slack Handler Error:", str(e))
            return JsonResponse({'error': "Invalid payload"}, status=400)


