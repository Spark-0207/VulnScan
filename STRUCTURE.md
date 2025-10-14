# VulnScan Project Structure

```
vulnscan-app/
│
├── backend/                    # Flask Backend
│   ├── app.py                 # Main Flask application
│   ├── requirements.txt       # Python dependencies
│   ├── vulnscan.db           # SQLite database (created on first run)
│   ├── reports/              # Generated PDF reports
│   └── README.md             # Backend documentation
│
├── frontend/                  # React Frontend
│   ├── public/
│   │   └── index.html        # HTML template
│   ├── src/
│   │   ├── components/       # Reusable components
│   │   │   ├── Navbar.js
│   │   │   └── Navbar.css
│   │   ├── pages/           # Page components
│   │   │   ├── LandingPage.js
│   │   │   ├── LandingPage.css
│   │   │   ├── Dashboard.js
│   │   │   ├── Dashboard.css
│   │   │   ├── ScanPage.js
│   │   │   ├── ScanPage.css
│   │   │   ├── SchedulePage.js
│   │   │   ├── SchedulePage.css
│   │   │   ├── ReportsPage.js
│   │   │   └── ReportsPage.css
│   │   ├── App.js           # Main App component
│   │   ├── App.css          # Global styles
│   │   ├── index.js         # React entry point
│   │   └── index.css        # Base styles
│   ├── package.json         # Node.js dependencies
│   └── README.md            # Frontend documentation
│
├── README.md                 # Main project documentation
├── start.bat                # Windows startup script
└── start.sh                 # Linux/Mac startup script
```

## Database Schema

### Users Table

- id (INTEGER PRIMARY KEY)
- email (TEXT UNIQUE)
- password (TEXT HASHED)
- name (TEXT)
- created_at (TIMESTAMP)

### Scans Table

- id (TEXT PRIMARY KEY - UUID)
- user_id (INTEGER FOREIGN KEY)
- target_url (TEXT)
- scan_type (TEXT)
- status (TEXT)
- started_at (TIMESTAMP)
- completed_at (TIMESTAMP)
- total_vulnerabilities (INTEGER)
- critical_count (INTEGER)
- high_count (INTEGER)
- medium_count (INTEGER)
- low_count (INTEGER)

### Vulnerabilities Table

- id (INTEGER PRIMARY KEY)
- scan_id (TEXT FOREIGN KEY)
- vuln_type (TEXT)
- severity (TEXT)
- url (TEXT)
- description (TEXT)
- recommendation (TEXT)
- detected_at (TIMESTAMP)

### Scheduled Scans Table

- id (INTEGER PRIMARY KEY)
- user_id (INTEGER FOREIGN KEY)
- target_url (TEXT)
- scan_type (TEXT)
- frequency (TEXT)
- next_run (TIMESTAMP)
- enabled (BOOLEAN)
- email_notifications (BOOLEAN)
- created_at (TIMESTAMP)
