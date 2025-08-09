# alerts/signals.py

from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from .models import Alert, AlertLog
from utils.slack_msg import send_alert_block_to_slack  # adjust path as needed

# Temporarily store previous instance state
@receiver(pre_save, sender=Alert)
def store_old_alert_data(sender, instance, **kwargs):
    if instance.pk:
        try:
            old_instance = Alert.objects.get(pk=instance.pk)
            instance._old_status = old_instance.status
            instance._old_handler = old_instance.handler
        except Alert.DoesNotExist:
            instance._old_status = None
            instance._old_handler = None


@receiver(post_save, sender=Alert)
def create_alert_log(sender, instance, created, **kwargs):
    if created:
        # New alert created
        AlertLog.objects.create(
            alert=instance,
            action='created',
            user=None
        )
    else:
        # Get old values
        old_status = getattr(instance, '_old_status', None)
        old_handler = getattr(instance, '_old_handler', None)

        # Only log if status or handler changed
        if instance.status != old_status or instance.handler != old_handler:
            action = instance.status
            if action in dict(AlertLog.ACTION_CHOICES):
                AlertLog.objects.create(
                    alert=instance,
                    action=action,
                    user=instance.handler
                )



# @receiver(post_save, sender=Alert)
# def send_alert_to_slack(sender, instance, created, **kwargs):
#     # Avoid duplicate sends for closed alerts
#     if instance.status != "closed":
#         #send_slack_alert_block(alert_title=instance.title, alert_id=instance.id)
#         send_alert_block_to_slack(instance)


@receiver(post_save, sender=Alert)
def send_slack_alert_on_create(sender, instance, created, **kwargs):
    """
    Send Slack alert only when a new Alert is created.
    Saves the Slack timestamp and channel to the Alert without triggering the signal again.
    """
    if not created:
        return  # Only send Slack alert on creation

    # Don't send if already sent (to avoid accidental re-trigger)
    if instance.slack_message_ts and instance.slack_channel_id:
        return

    try:
        channel, ts = send_alert_block_to_slack(instance)

        # Update only the relevant fields without triggering signals
        Alert.objects.filter(id=instance.id).update(
            slack_channel_id=channel,
            slack_message_ts=ts
        )

    except Exception as e:
        logger.error(f"[Slack Error] Failed to send alert '{instance.title}' to Slack: {str(e)}")



