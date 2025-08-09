from django.urls import path
from .views import update_alert_status, alert_history, alert_logs_view, \
                   alert_logs_history, slack_action_handler

#path('acknowledge/<int:alert_id>/', acknowledge_alert, name='acknowledge_alert'),

urlpatterns = [
    path("update_status/<int:alert_id>/", update_alert_status, name="update_alert_status"),
    #path('history/', alert_history, name='alert_history'),
    #path('alert/<int:alert_id>/logs/', alert_logs_view, name='alert_logs'),
    #path('alerts/history/<str:title>/', alert_logs_by_title, name='alert_logs_by_title'),
    path('history/', alert_logs_history, name='alert_logs_history'),
    path("slack/actions/", slack_action_handler, name="slack_action"),
]

