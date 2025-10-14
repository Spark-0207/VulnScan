# VulnScan Backend

Flask backend for VulnScan vulnerability scanner.

## Setup

```bash
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

Server will start on http://localhost:5000

## Database

SQLite database (`vulnscan.db`) will be created automatically on first run.

## Environment Variables

Set these in production:

- `FLASK_SECRET_KEY` - Secret key for sessions
- `SMTP_SERVER` - SMTP server for email notifications
- `SMTP_PORT` - SMTP port
- `SMTP_USERNAME` - SMTP username
- `SMTP_PASSWORD` - SMTP password
