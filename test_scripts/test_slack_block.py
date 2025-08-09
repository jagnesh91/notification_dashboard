import requests
import os

from config.jsetting import SLACK_BOT_TOKEN
channel = "#alerts"  # or channel ID

headers = {
    "Authorization": f"Bearer {SLACK_BOT_TOKEN}",
    "Content-Type": "application/json"
}

payload = {
    "channel": channel,
    "blocks": [
        {
            "type": "section",
            "text": {
                "type": "mrkdwn",
                "text": "*ALERT:* High CPU usage detected"
            }
        },
        {
            "type": "actions",
            "elements": [
                {
                    "type": "button",
                    "text": {
                        "type": "plain_text",
                        "text": "Acknowledge"
                    },
                    "style": "primary",
                    "action_id": "acknowledge",
                    "value": "123"  # alert ID
                },
                {
                    "type": "button",
                    "text": {
                        "type": "plain_text",
                        "text": "Ignore"
                    },
                    "style": "danger",
                    "action_id": "ignore",
                    "value": "123"
                }
            ]
        }
    ]
}

response = requests.post("https://slack.com/api/chat.postMessage", headers=headers, json=payload)

print(response.status_code, response.text)

