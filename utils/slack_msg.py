
import requests
import ssl
from slack_sdk import WebClient
from django.conf import settings
ssl_context = ssl._create_unverified_context()
client = WebClient(token=settings.SLACK_BOT_TOKEN, ssl=ssl_context)

def send_slack_message(text: str):
    webhook_url = settings.SLACK_WEBHOOK_URL
    if not webhook_url:
        raise ValueError("SLACK_WEBHOOK_URL is not configured.")

    payload = {"text": text}
    try:
        response = requests.post(webhook_url, json=payload)
        response.raise_for_status()
    except Exception as e:
        print(f"Error sending Slack message: {e}")


def send_slack_alert_2(alert):
    webhook_url = settings.SLACK_WEBHOOK_URL

    blocks = [
        {
            "type": "section",
            "text": {"type": "mrkdwn", "text": f"*ALERT: {alert.title}*\n{alert.description}"}
        },
        {
            "type": "context",
            "elements": [{"type": "mrkdwn", "text": f"Severity: *{alert.severity}* | Status: *{alert.status}*"}]
        },
        {
            "type": "actions",
            "elements": [
                {"type": "button", "text": {"type": "plain_text", "text": "Acknowledge"},
                 "style": "primary", "value": str(alert.id), "action_id": "acknowledge"},
                {"type": "button", "text": {"type": "plain_text", "text": "Ignore"},
                 "style": "danger", "value": str(alert.id), "action_id": "ignore"},
                {"type": "button", "text": {"type": "plain_text", "text": "Resolve"},
                 "style": "primary", "value": str(alert.id), "action_id": "resolve"},
                {"type": "button", "text": {"type": "plain_text", "text": "Close"},
                 "value": str(alert.id), "action_id": "close"},
            ]
        }
    ]

    payload = {"blocks": blocks}

    response = requests.post(webhook_url, json=payload)

    if response.status_code == 200:
        data = response.json()
        alert.slack_message_ts = data.get("ts")
        alert.slack_channel_id = data.get("channel")
        alert.save(update_fields=["slack_message_ts", "slack_channel_id"])
    return response


def update_slack_message_2(alert):
    if not alert.slack_message_ts or not alert.slack_channel_id:
        return

    updated_blocks = [
        {
            "type": "section",
            "text": {"type": "mrkdwn", "text": f"*ALERT: {alert.title}*\n{alert.description}"}
        },
        {
            "type": "context",
            "elements": [{"type": "mrkdwn", "text": f"Severity: *{alert.severity}* | Status: *{alert.status}*"}]
        },
        {
            "type": "actions",
            "elements": [
                {"type": "button", "text": {"type": "plain_text", "text": "Acknowledge"},
                 "style": "primary", "value": str(alert.id), "action_id": "acknowledge"},
                {"type": "button", "text": {"type": "plain_text", "text": "Ignore"},
                 "style": "danger", "value": str(alert.id), "action_id": "ignore"},
                {"type": "button", "text": {"type": "plain_text", "text": "Resolve"},
                 "style": "primary", "value": str(alert.id), "action_id": "resolve"},
                {"type": "button", "text": {"type": "plain_text", "text": "Close"},
                 "value": str(alert.id), "action_id": "close"},
            ]
        }
    ]

    payload = {
        "channel": alert.slack_channel_id,
        "ts": alert.slack_message_ts,
        "blocks": updated_blocks,
    }

    response = requests.post("https://slack.com/api/chat.update", headers={
        "Authorization": f"Bearer {SLACK_BOT_TOKEN}",
        "Content-Type": "application/json"
    }, json=payload)
    
    return response 


def send_slack_alert_block(alert_title, alert_id):
    SLACK_BOT_TOKEN = settings.SLACK_BOT_TOKEN
    SLACK_CHANNEL = settings.SLACK_CHANNEL
    headers = {
        "Authorization": f"Bearer {SLACK_BOT_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "channel": SLACK_CHANNEL,
        "blocks": [
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": f"*ALERT:* {alert_title}"}
            },
            {
                "type": "actions",
                "elements": [
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "Acknowledge"},
                        "style": "primary",
                        "action_id": "acknowledge",
                        "value": str(alert_id)
                    },
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "Ignore"},
                        "style": "danger",
                        "action_id": "ignore",
                        "value": str(alert_id)
                    },
                    {
                        "type": "button",
                        "text": {"type": "plain_text", "text": "Resolve"},
                        "action_id": "resolve",
                        "value": str(alert_id)
                    }
                ]
            }
        ]
    }

    response = requests.post("https://slack.com/api/chat.postMessage", headers=headers, json=payload)
    print(response.status_code, response.text)

def get_status_emoji(status):
    emoji_map = {
        "new": ":new:",
        "acknowledged": ":white_check_mark:",
        "resolved": ":heavy_check_mark:",
        "ignored": ":zzz:",
        "closed": ":lock:"
    }
    return emoji_map.get(status.lower(), ":grey_question:")


def build_updated_slack_message(alert):
    status = alert.status.lower()
    is_terminal = status in ["resolved", "ignored", "closed"]

    blocks = [
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*{alert.title}*\n*Status:* {get_status_emoji(status)} {status.capitalize()}\n*Handled by:* {alert.handler.username if alert.handler else 'N/A'}"
            }
        },
        {
            "type": "context",
            "elements": [
                {
                    "type": "mrkdwn",
                    "text": f"*Created:* {alert.created_at.strftime('%Y-%m-%d %H:%M:%S')} | *Updated:* {alert.updated_at.strftime('%Y-%m-%d %H:%M:%S')}"
                }
            ]
        }
    ]

    if not is_terminal:
        blocks.append({
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Acknowledge"},
                    "style": "primary",
                    "value": "acknowledged"
                },
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Ignore"},
                    "style": "danger",
                    "value": "ignored"
                },
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Resolved"},
                    "style": "primary",
                    "value": "resolved"
                },
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Close"},
                    "value": "closed"
                }
            ]
        })

    return blocks

    # return {
    #     "text": f"Alert Updated: {alert.title}",
    #     "blocks": blocks
    # }


def update_slack_message(alert):
    print("In update_slack_message")
    status_display = {
    "acknowledged": ":white_check_mark: Acknowledged",
    "ignored": ":no_entry_sign: Ignored",
    "resolved": ":checkered_flag: Resolved",
    "closed": ":lock: Closed",
    "new": ":warning: New"
    }
    print(alert.status.lower())
    status_text = status_display.get(alert.status.lower(), alert.status)

    blocks = build_updated_slack_message(alert)

    # blocks = [
    #     {
    #         "type": "section",
    #         "text": {
    #             "type": "mrkdwn",
    #             "text": f"*{alert.title}*\n*Status:* {status_text}\n*Handled by:* {alert.handler.username if alert.handler else 'N/A'}"
    #         }
    #     },
    #     {
    #         "type": "context",
    #         "elements": [
    #             {
    #                 "type": "mrkdwn",
    #                 "text": f"*Created:* {alert.created_at.strftime('%Y-%m-%d %H:%M:%S')} | *Updated:* {alert.updated_at.strftime('%Y-%m-%d %H:%M:%S')}"
    #             }
    #         ]
    #     },
    #     {
    #         "type": "actions",
    #         "elements": [
    #             {
    #                 "type": "button",
    #                 "text": {"type": "plain_text", "text": "Acknowledge"},
    #                 "style": "primary",
    #                 "value": "acknowledged"
    #             },
    #             {
    #                 "type": "button",
    #                 "text": {"type": "plain_text", "text": "Ignore"},
    #                 "style": "danger",
    #                 "value": "ignored"
    #             },
    #             {
    #                 "type": "button",
    #                 "text": {"type": "plain_text", "text": "Resolved"},
    #                 "style": "primary",
    #                 "value": "resolved"
    #             },
    #             {
    #                 "type": "button",
    #                 "text": {"type": "plain_text", "text": "Close"},
    #                 "value": "closed"
    #             },
    #         ]
    #     }
    # ]
    print("trying to send to slack")

    try:
        response = client.chat_update(
            channel=alert.slack_channel_id,
            ts=alert.slack_message_ts,
            blocks=blocks,
            text=f"Alert Updated: {alert.title}"
        )
        print("sending response")
        print(response)
        print("________________")
        return response
    except Exception as e:
        print(f"Slack update failed: {e}")
        return None



def send_alert_block_to_slack(alert):
    # Build the block kit message (same as before)
    blocks = [
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": f"*New Alert:*\n*Title:* {alert.title}\n*Description:* {alert.message}"
            }
        },
        {
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Acknowledge"},
                    "style": "primary",
                    "value": f"acknowledge:{alert.id}"
                },
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Ignore"},
                    "style": "danger",
                    "value": f"ignore:{alert.id}"
                },
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Resolve"},
                    "value": f"resolve:{alert.id}"
                },
                {
                    "type": "button",
                    "text": {"type": "plain_text", "text": "Close"},
                    "value": f"close:{alert.id}"
                }
            ]
        }
    ]

    try:
        response = client.chat_postMessage(
            channel=settings.SLACK_CHANNEL,  # your channel ID or name
            text=f"Alert: {alert.title}",  # fallback
            blocks=blocks
        )
        print("Slack message sent ")
        return response['channel'], response['ts']

    except Exception as e:
        print("Slack send failed:", e)


