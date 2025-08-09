# 🚨 Django Alert Dashboard with Slack Integration

A real-time monitoring dashboard built with Django that allows you to create, track, and manage alerts. Integrated with Slack for interactive message updates and bidirectional synchronization.

---

## 📦 Features

- Create and manage system alerts (e.g., high load, low disk).
- Alert statuses: `New`, `Acknowledged`, `Ignored`, `Resolved`, `Closed`.
- Slack integration with interactive buttons for status updates.
- Bi-directional sync: Dashboard ↔ Slack.
- Alert history with filters (by date and title).

---

## 🏁 Setup Instructions
## 🗜️ Setup from Provided `.tar.gz` Archive

1. **Extract the Project Archive**
   If you've received `alert-dashboard.tar.gz`, run:

   ```bash
   tar -xzvf alert-dashboard.tar.gz
   cd alert-dashboard

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver

ngrok http 8000


project structure

├── alerts/                 # Core Django app
│   ├── models.py           # Alert and AlertLog models
│   ├── views.py            # Dashboard, Slack handlers
│   ├── signals.py          # Slack integration via Django signals
│   ├── utils/              # Slack helper functions
│   └── templates/
│       ├── dashboard.html
│       └── history.html
├── manage.py
├── requirements.txt
└── README.md

