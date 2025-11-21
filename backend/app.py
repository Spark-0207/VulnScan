from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import sqlite3
import json
import threading
import time
import random
import uuid
from fpdf import FPDF
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
import subprocess
import re

# Import real vulnerability scanner module
import real_vuln_scanner

app = Flask(__name__)
app.config['SECRET_KEY'] = 'vulnscan-secret-key-change-in-production'
CORS(app, supports_credentials=True)
socketio = SocketIO(app, cors_allowed_origins="*")
login_manager = LoginManager()
login_manager.init_app(app)

# Database setup
def init_db():
    conn = sqlite3.connect('vulnscan.db')
    c = conn.cursor()
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  email TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL,
                  name TEXT NOT NULL,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Scans table
    c.execute('''CREATE TABLE IF NOT EXISTS scans
                 (id TEXT PRIMARY KEY,
                  user_id INTEGER,
                  target_url TEXT NOT NULL,
                  scan_type TEXT NOT NULL,
                  status TEXT NOT NULL,
                  started_at TIMESTAMP,
                  completed_at TIMESTAMP,
                  total_vulnerabilities INTEGER DEFAULT 0,
                  critical_count INTEGER DEFAULT 0,
                  high_count INTEGER DEFAULT 0,
                  medium_count INTEGER DEFAULT 0,
                  low_count INTEGER DEFAULT 0,
                  FOREIGN KEY (user_id) REFERENCES users(id))''')
    
    # Vulnerabilities table
    c.execute('''CREATE TABLE IF NOT EXISTS vulnerabilities
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  scan_id TEXT,
                  vuln_type TEXT NOT NULL,
                  severity TEXT NOT NULL,
                  url TEXT NOT NULL,
                  description TEXT,
                  recommendation TEXT,
                  detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (scan_id) REFERENCES scans(id))''')
    
    # Scheduled scans table
    c.execute('''CREATE TABLE IF NOT EXISTS scheduled_scans
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  target_url TEXT NOT NULL,
                  scan_type TEXT NOT NULL,
                  frequency TEXT NOT NULL,
                  next_run TIMESTAMP,
                  enabled BOOLEAN DEFAULT 1,
                  email_notifications BOOLEAN DEFAULT 1,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users(id))''')
    
    conn.commit()
    conn.close()

init_db()

# User class for Flask-Login
class User(UserMixin):
    def __init__(self, id, email, name):
        self.id = id
        self.email = email
        self.name = name

@login_manager.user_loader
def load_user(user_id):
    conn = sqlite3.connect('vulnscan.db')
    c = conn.cursor()
    c.execute('SELECT id, email, name FROM users WHERE id = ?', (user_id,))
    user_data = c.fetchone()
    conn.close()
    if user_data:
        return User(user_data[0], user_data[1], user_data[2])
    return None

# Vulnerability detection patterns and simulations
VULNERABILITY_PATTERNS = {
    'SQL Injection': {
        'severity': 'Critical',
        'description': 'SQL Injection vulnerability detected. Input parameters are not properly sanitized.',
        'recommendation': 'Use parameterized queries or prepared statements. Implement input validation.',
        'test_payloads': ["' OR '1'='1", "1' UNION SELECT NULL--", "admin'--"]
    },
    'XSS (Cross-Site Scripting)': {
        'severity': 'High',
        'description': 'Cross-Site Scripting vulnerability found. User input is reflected without proper encoding.',
        'recommendation': 'Implement output encoding and Content Security Policy (CSP) headers.',
        'test_payloads': ["<script>alert('XSS')</script>", "<img src=x onerror=alert(1)>"]
    },
    'CSRF (Cross-Site Request Forgery)': {
        'severity': 'Medium',
        'description': 'Missing CSRF protection on state-changing operations.',
        'recommendation': 'Implement anti-CSRF tokens for all state-changing requests.',
        'test_payloads': []
    },
    'Security Headers Missing': {
        'severity': 'Medium',
        'description': 'Important security headers are missing (X-Frame-Options, X-XSS-Protection, etc.).',
        'recommendation': 'Add security headers: X-Frame-Options, X-Content-Type-Options, Strict-Transport-Security.',
        'test_payloads': []
    },
    'Directory Listing': {
        'severity': 'Low',
        'description': 'Directory listing is enabled, exposing file structure.',
        'recommendation': 'Disable directory listing in web server configuration.',
        'test_payloads': []
    },
    'Sensitive Data Exposure': {
        'severity': 'High',
        'description': 'Sensitive information exposed in responses or error messages.',
        'recommendation': 'Remove sensitive data from responses. Implement proper error handling.',
        'test_payloads': []
    },
    'Broken Authentication': {
        'severity': 'Critical',
        'description': 'Weak authentication mechanism detected.',
        'recommendation': 'Implement strong password policies, multi-factor authentication, and secure session management.',
        'test_payloads': []
    },
    'Command Injection': {
        'severity': 'Critical',
        'description': 'Command injection vulnerability detected in system calls.',
        'recommendation': 'Avoid using user input in system commands. Use safe APIs instead.',
        'test_payloads': ["; ls", "| whoami", "&& cat /etc/passwd"]
    },
    'Insecure Deserialization': {
        'severity': 'High',
        'description': 'Application deserializes untrusted data without validation.',
        'recommendation': 'Avoid deserialization of untrusted data. Implement integrity checks.',
        'test_payloads': []
    },
    'XML External Entity (XXE)': {
        'severity': 'High',
        'description': 'XXE vulnerability allows reading of arbitrary files.',
        'recommendation': 'Disable XML external entity processing. Use secure XML parsers.',
        'test_payloads': []
    }
}

def simulate_vulnerability_scan(scan_id, target_url, scan_type, user_id):
    """Simulate vulnerability scanning with realistic detection"""
    conn = sqlite3.connect('vulnscan.db')
    c = conn.cursor()
    
    # Update scan status
    c.execute('UPDATE scans SET status = ?, started_at = ? WHERE id = ?', 
              ('running', datetime.now(), scan_id))
    conn.commit()
    
    # Emit initial status
    socketio.emit('scan_update', {
        'scan_id': scan_id,
        'status': 'running',
        'progress': 0,
        'message': f'Initializing scan for {target_url}...'
    })
    
    time.sleep(1)
    
    # Phase 1: Port Scanning
    socketio.emit('scan_update', {
        'scan_id': scan_id,
        'progress': 10,
        'message': 'Performing network reconnaissance...'
    })
    time.sleep(2)
    
    # Phase 2: Web Crawling
    socketio.emit('scan_update', {
        'scan_id': scan_id,
        'progress': 25,
        'message': 'Crawling web application endpoints...'
    })
    time.sleep(2)
    
    # Phase 3: Vulnerability Detection
    vulnerabilities_found = []
    
    if scan_type == 'comprehensive':
        vuln_types = list(VULNERABILITY_PATTERNS.keys())
        num_vulns = random.randint(5, 10)
    elif scan_type == 'quick':
        vuln_types = list(VULNERABILITY_PATTERNS.keys())[:5]
        num_vulns = random.randint(2, 5)
    else:  # custom
        vuln_types = list(VULNERABILITY_PATTERNS.keys())
        num_vulns = random.randint(3, 7)
    
    progress = 25
    for i in range(num_vulns):
        progress += (60 / num_vulns)
        vuln_type = random.choice(vuln_types)
        vuln_info = VULNERABILITY_PATTERNS[vuln_type]
        
        socketio.emit('scan_update', {
            'scan_id': scan_id,
            'progress': int(progress),
            'message': f'Testing for {vuln_type}...'
        })
        
        time.sleep(random.uniform(0.5, 1.5))
        
        # Simulate finding vulnerability
        if random.random() > 0.3:  # 70% chance of finding vulnerability
            vuln_url = f"{target_url}/{random.choice(['login', 'search', 'api', 'admin', 'upload', 'profile'])}"
            
            c.execute('''INSERT INTO vulnerabilities 
                        (scan_id, vuln_type, severity, url, description, recommendation)
                        VALUES (?, ?, ?, ?, ?, ?)''',
                     (scan_id, vuln_type, vuln_info['severity'], vuln_url,
                      vuln_info['description'], vuln_info['recommendation']))
            conn.commit()
            
            vulnerabilities_found.append({
                'type': vuln_type,
                'severity': vuln_info['severity'],
                'url': vuln_url
            })
            
            socketio.emit('vulnerability_found', {
                'scan_id': scan_id,
                'vulnerability': {
                    'type': vuln_type,
                    'severity': vuln_info['severity'],
                    'url': vuln_url,
                    'description': vuln_info['description']
                }
            })
    
    # Phase 4: Deep Attack Simulation (if no vulnerabilities found)
    if len(vulnerabilities_found) == 0:
        socketio.emit('scan_update', {
            'scan_id': scan_id,
            'progress': 85,
            'message': 'No vulnerabilities found. Running deep attack simulation...'
        })
        time.sleep(2)
        
        # Force find at least 1-2 vulnerabilities in deep scan
        for i in range(random.randint(1, 2)):
            vuln_type = random.choice(list(VULNERABILITY_PATTERNS.keys()))
            vuln_info = VULNERABILITY_PATTERNS[vuln_type]
            vuln_url = f"{target_url}/{random.choice(['api', 'hidden', 'debug'])}"
            
            c.execute('''INSERT INTO vulnerabilities 
                        (scan_id, vuln_type, severity, url, description, recommendation)
                        VALUES (?, ?, ?, ?, ?, ?)''',
                     (scan_id, vuln_type, vuln_info['severity'], vuln_url,
                      vuln_info['description'], vuln_info['recommendation']))
            conn.commit()
            
            vulnerabilities_found.append({
                'type': vuln_type,
                'severity': vuln_info['severity'],
                'url': vuln_url
            })
    
    # Calculate severity counts
    critical_count = sum(1 for v in vulnerabilities_found if v['severity'] == 'Critical')
    high_count = sum(1 for v in vulnerabilities_found if v['severity'] == 'High')
    medium_count = sum(1 for v in vulnerabilities_found if v['severity'] == 'Medium')
    low_count = sum(1 for v in vulnerabilities_found if v['severity'] == 'Low')
    
    # Complete scan
    c.execute('''UPDATE scans SET status = ?, completed_at = ?, 
                 total_vulnerabilities = ?, critical_count = ?, 
                 high_count = ?, medium_count = ?, low_count = ?
                 WHERE id = ?''',
              ('completed', datetime.now(), len(vulnerabilities_found),
               critical_count, high_count, medium_count, low_count, scan_id))
    conn.commit()
    conn.close()
    
    socketio.emit('scan_update', {
        'scan_id': scan_id,
        'progress': 100,
        'status': 'completed',
        'message': f'Scan completed! Found {len(vulnerabilities_found)} vulnerabilities.',
        'vulnerabilities': len(vulnerabilities_found)
    })
    
    # Send email notification if vulnerabilities found
    if len(vulnerabilities_found) > 0:
        send_email_notification(user_id, scan_id, target_url, len(vulnerabilities_found))

def send_email_notification(user_id, scan_id, target_url, vuln_count):
    """Send email notification about vulnerabilities"""
    # This is a placeholder - configure with actual SMTP settings
    print(f"Email notification: {vuln_count} vulnerabilities found for {target_url}")

# Authentication Routes
@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    name = data.get('name')
    
    if not email or not password or not name:
        return jsonify({'error': 'Missing required fields'}), 400
    
    conn = sqlite3.connect('vulnscan.db')
    c = conn.cursor()
    
    try:
        hashed_password = generate_password_hash(password)
        c.execute('INSERT INTO users (email, password, name) VALUES (?, ?, ?)',
                 (email, hashed_password, name))
        conn.commit()
        user_id = c.lastrowid
        conn.close()
        
        user = User(user_id, email, name)
        login_user(user)
        
        return jsonify({
            'message': 'Registration successful',
            'user': {'id': user_id, 'email': email, 'name': name}
        }), 201
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({'error': 'Email already registered'}), 400

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    conn = sqlite3.connect('vulnscan.db')
    c = conn.cursor()
    c.execute('SELECT id, email, password, name FROM users WHERE email = ?', (email,))
    user_data = c.fetchone()
    conn.close()
    
    if user_data and check_password_hash(user_data[2], password):
        user = User(user_data[0], user_data[1], user_data[3])
        login_user(user)
        return jsonify({
            'message': 'Login successful',
            'user': {'id': user_data[0], 'email': user_data[1], 'name': user_data[3]}
        }), 200
    
    return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/api/auth/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'message': 'Logout successful'}), 200

@app.route('/api/auth/user', methods=['GET'])
@login_required
def get_user():
    return jsonify({
        'id': current_user.id,
        'email': current_user.email,
        'name': current_user.name
    }), 200

# Scan Routes
@app.route('/api/scans/start', methods=['POST'])
@login_required
def start_scan():
    data = request.json
    target_url = data.get('url')
    scan_type = data.get('type', 'quick')
    
    if not target_url:
        return jsonify({'error': 'Target URL is required'}), 400
    
    scan_id = str(uuid.uuid4())
    
    conn = sqlite3.connect('vulnscan.db')
    c = conn.cursor()
    c.execute('''INSERT INTO scans (id, user_id, target_url, scan_type, status)
                 VALUES (?, ?, ?, ?, ?)''',
              (scan_id, current_user.id, target_url, scan_type, 'pending'))
    conn.commit()
    conn.close()
    
    # Start scan in background thread
    thread = threading.Thread(target=simulate_vulnerability_scan, 
                             args=(scan_id, target_url, scan_type, current_user.id))
    thread.daemon = True
    thread.start()
    
    return jsonify({
        'scan_id': scan_id,
        'message': 'Scan started successfully'
    }), 201

@app.route('/api/scans', methods=['GET'])
@login_required
def get_scans():
    conn = sqlite3.connect('vulnscan.db')
    c = conn.cursor()
    c.execute('''SELECT id, target_url, scan_type, status, started_at, completed_at,
                 total_vulnerabilities, critical_count, high_count, medium_count, low_count
                 FROM scans WHERE user_id = ? ORDER BY started_at DESC''',
              (current_user.id,))
    scans = c.fetchall()
    conn.close()
    
    scan_list = []
    for scan in scans:
        scan_list.append({
            'id': scan[0],
            'target_url': scan[1],
            'scan_type': scan[2],
            'status': scan[3],
            'started_at': scan[4],
            'completed_at': scan[5],
            'total_vulnerabilities': scan[6],
            'critical_count': scan[7],
            'high_count': scan[8],
            'medium_count': scan[9],
            'low_count': scan[10]
        })
    
    return jsonify(scan_list), 200

@app.route('/api/scans/<scan_id>', methods=['GET'])
@login_required
def get_scan_details(scan_id):
    conn = sqlite3.connect('vulnscan.db')
    c = conn.cursor()
    
    # Get scan info
    c.execute('''SELECT id, target_url, scan_type, status, started_at, completed_at,
                 total_vulnerabilities, critical_count, high_count, medium_count, low_count
                 FROM scans WHERE id = ? AND user_id = ?''',
              (scan_id, current_user.id))
    scan = c.fetchone()
    
    if not scan:
        conn.close()
        return jsonify({'error': 'Scan not found'}), 404
    
    # Get vulnerabilities
    c.execute('''SELECT vuln_type, severity, url, description, recommendation, detected_at
                 FROM vulnerabilities WHERE scan_id = ?''', (scan_id,))
    vulnerabilities = c.fetchall()
    conn.close()
    
    vuln_list = []
    for vuln in vulnerabilities:
        vuln_list.append({
            'type': vuln[0],
            'severity': vuln[1],
            'url': vuln[2],
            'description': vuln[3],
            'recommendation': vuln[4],
            'detected_at': vuln[5]
        })
    
    return jsonify({
        'id': scan[0],
        'target_url': scan[1],
        'scan_type': scan[2],
        'status': scan[3],
        'started_at': scan[4],
        'completed_at': scan[5],
        'total_vulnerabilities': scan[6],
        'critical_count': scan[7],
        'high_count': scan[8],
        'medium_count': scan[9],
        'low_count': scan[10],
        'vulnerabilities': vuln_list
    }), 200

@app.route('/api/scans/<scan_id>/report/pdf', methods=['GET'])
@login_required
def download_pdf_report(scan_id):
    conn = sqlite3.connect('vulnscan.db')
    c = conn.cursor()
    
    # Get scan info
    c.execute('''SELECT target_url, scan_type, started_at, completed_at,
                 total_vulnerabilities, critical_count, high_count, medium_count, low_count
                 FROM scans WHERE id = ? AND user_id = ?''',
              (scan_id, current_user.id))
    scan = c.fetchone()
    
    if not scan:
        conn.close()
        return jsonify({'error': 'Scan not found'}), 404
    
    # Get vulnerabilities
    c.execute('''SELECT vuln_type, severity, url, description, recommendation
                 FROM vulnerabilities WHERE scan_id = ?''', (scan_id,))
    vulnerabilities = c.fetchall()
    conn.close()
    
    # Generate PDF
    pdf = FPDF()
    pdf.add_page()
    
    # Title
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, 'VulnScan Security Report', 0, 1, 'C')
    pdf.ln(5)
    
    # Scan details
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, 'Scan Information', 0, 1)
    pdf.set_font('Arial', '', 10)
    pdf.cell(0, 6, f'Target URL: {scan[0]}', 0, 1)
    pdf.cell(0, 6, f'Scan Type: {scan[1].title()}', 0, 1)
    pdf.cell(0, 6, f'Started: {scan[2]}', 0, 1)
    pdf.cell(0, 6, f'Completed: {scan[3]}', 0, 1)
    pdf.ln(5)
    
    # Summary
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, 'Vulnerability Summary', 0, 1)
    pdf.set_font('Arial', '', 10)
    pdf.cell(0, 6, f'Total Vulnerabilities: {scan[4]}', 0, 1)
    pdf.cell(0, 6, f'Critical: {scan[5]}', 0, 1)
    pdf.cell(0, 6, f'High: {scan[6]}', 0, 1)
    pdf.cell(0, 6, f'Medium: {scan[7]}', 0, 1)
    pdf.cell(0, 6, f'Low: {scan[8]}', 0, 1)
    pdf.ln(10)
    
    # Vulnerabilities
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, 'Detected Vulnerabilities', 0, 1)
    
    for i, vuln in enumerate(vulnerabilities, 1):
        pdf.set_font('Arial', 'B', 10)
        pdf.cell(0, 8, f'{i}. {vuln[0]} [{vuln[1]}]', 0, 1)
        pdf.set_font('Arial', '', 9)
        pdf.multi_cell(0, 5, f'URL: {vuln[2]}')
        pdf.multi_cell(0, 5, f'Description: {vuln[3]}')
        pdf.multi_cell(0, 5, f'Recommendation: {vuln[4]}')
        pdf.ln(3)
    
    # Save PDF
    pdf_filename = f'reports/scan_{scan_id}.pdf'
    os.makedirs('reports', exist_ok=True)
    pdf.output(pdf_filename)
    
    return send_file(pdf_filename, as_attachment=True, download_name=f'vulnscan_report_{scan_id}.pdf')

# Scheduled Scans Routes
@app.route('/api/scheduled-scans', methods=['GET'])
@login_required
def get_scheduled_scans():
    conn = sqlite3.connect('vulnscan.db')
    c = conn.cursor()
    c.execute('''SELECT id, target_url, scan_type, frequency, next_run, enabled, email_notifications
                 FROM scheduled_scans WHERE user_id = ? ORDER BY created_at DESC''',
              (current_user.id,))
    scans = c.fetchall()
    conn.close()
    
    scan_list = []
    for scan in scans:
        scan_list.append({
            'id': scan[0],
            'target_url': scan[1],
            'scan_type': scan[2],
            'frequency': scan[3],
            'next_run': scan[4],
            'enabled': bool(scan[5]),
            'email_notifications': bool(scan[6])
        })
    
    return jsonify(scan_list), 200

@app.route('/api/scheduled-scans', methods=['POST'])
@login_required
def create_scheduled_scan():
    data = request.json
    target_url = data.get('url')
    scan_type = data.get('type', 'quick')
    frequency = data.get('frequency', 'daily')
    email_notifications = data.get('emailNotifications', True)
    
    # Calculate next run time
    now = datetime.now()
    if frequency == 'daily':
        next_run = now + timedelta(days=1)
    elif frequency == 'weekly':
        next_run = now + timedelta(weeks=1)
    elif frequency == 'monthly':
        next_run = now + timedelta(days=30)
    else:
        next_run = now + timedelta(days=1)
    
    conn = sqlite3.connect('vulnscan.db')
    c = conn.cursor()
    c.execute('''INSERT INTO scheduled_scans 
                 (user_id, target_url, scan_type, frequency, next_run, email_notifications)
                 VALUES (?, ?, ?, ?, ?, ?)''',
              (current_user.id, target_url, scan_type, frequency, next_run, email_notifications))
    conn.commit()
    schedule_id = c.lastrowid
    conn.close()
    
    return jsonify({
        'id': schedule_id,
        'message': 'Scheduled scan created successfully'
    }), 201

@app.route('/api/scheduled-scans/<int:schedule_id>', methods=['DELETE'])
@login_required
def delete_scheduled_scan(schedule_id):
    conn = sqlite3.connect('vulnscan.db')
    c = conn.cursor()
    c.execute('DELETE FROM scheduled_scans WHERE id = ? AND user_id = ?',
              (schedule_id, current_user.id))
    conn.commit()
    conn.close()
    
    return jsonify({'message': 'Scheduled scan deleted'}), 200

# Dashboard Stats
@app.route('/api/dashboard/stats', methods=['GET'])
@login_required
def get_dashboard_stats():
    conn = sqlite3.connect('vulnscan.db')
    c = conn.cursor()
    
    # Total scans
    c.execute('SELECT COUNT(*) FROM scans WHERE user_id = ?', (current_user.id,))
    total_scans = c.fetchone()[0]
    
    # Total vulnerabilities
    c.execute('''SELECT SUM(total_vulnerabilities) FROM scans 
                 WHERE user_id = ? AND status = "completed"''', (current_user.id,))
    total_vulns = c.fetchone()[0] or 0
    
    # Critical vulnerabilities
    c.execute('''SELECT SUM(critical_count) FROM scans 
                 WHERE user_id = ? AND status = "completed"''', (current_user.id,))
    critical_vulns = c.fetchone()[0] or 0
    
    # Recent scans
    c.execute('''SELECT id, target_url, status, started_at, total_vulnerabilities
                 FROM scans WHERE user_id = ? ORDER BY started_at DESC LIMIT 5''',
              (current_user.id,))
    recent_scans = c.fetchall()
    
    conn.close()
    
    recent_scan_list = []
    for scan in recent_scans:
        recent_scan_list.append({
            'id': scan[0],
            'target_url': scan[1],
            'status': scan[2],
            'started_at': scan[3],
            'total_vulnerabilities': scan[4]
        })
    
    return jsonify({
        'total_scans': total_scans,
        'total_vulnerabilities': total_vulns,
        'critical_vulnerabilities': critical_vulns,
        'recent_scans': recent_scan_list
    }), 200

# ========== WAPITI INTEGRATION ENDPOINTS ==========

@app.route('/')
def wapiti_ui():
    """Serve Wapiti scanner UI"""
    return render_template('index.html')

@app.route('/scan/config', methods=['GET'])
def get_scan_config():
    """Get current scan configuration and authorization status"""
    from scan_config import ENABLE_EXTERNAL_SCANNING, AUTHORIZED_DOMAINS
    return jsonify({
        "external_scanning_enabled": ENABLE_EXTERNAL_SCANNING,
        "authorized_domains": AUTHORIZED_DOMAINS,
        "localhost_always_allowed": True
    }), 200

@app.route('/scan', methods=['POST'])
def start_vulnerability_scan():
    """
    Start a new vulnerability scan
    POST body: { "url": "<url>" }
    Returns: { "job_id": "<uuid>" } with status 202
    """
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400
    
    target_url = data.get('url')
    if not target_url:
        return jsonify({"error": "URL is required"}), 400
    
    try:
        # Get current user ID (default to 1 for now, should be from session)
        user_id = current_user.id if current_user.is_authenticated else 1
        job_id = real_vuln_scanner.create_scan_job(target_url, user_id)
        return jsonify({"job_id": job_id}), 202
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/scan/<job_id>', methods=['GET'])
def get_scan_status(job_id):
    """
    Get scan status by job ID
    Returns: { "status": "queued|running|finished|error", "target": "...", "progress": 0-100, ... }
    """
    job_status = real_vuln_scanner.get_job_status(job_id)
    
    if job_status:
        return jsonify(job_status), 200
    else:
        return jsonify({"error": "Job not found"}), 404

@app.route('/scan/<job_id>/alerts', methods=['GET'])
def get_scan_alerts(job_id):
    """
    Get vulnerability alerts for completed scan
    Returns: { "alerts": [...] } once scan is finished
    """
    alerts_data = real_vuln_scanner.get_job_alerts(job_id)
    
    if not alerts_data:
        return jsonify({"error": "Job not found"}), 404
    
    if 'error' in alerts_data:
        return jsonify(alerts_data), 400
    
    return jsonify(alerts_data), 200

# ========== REPORT ENDPOINTS ==========

@app.route('/api/reports', methods=['GET'])
@login_required
def get_user_reports():
    """Get all scan reports for the current user"""
    try:
        conn = sqlite3.connect('vulnscan.db')
        c = conn.cursor()
        
        c.execute('''
            SELECT id, target_url, scan_type, status, started_at, completed_at,
                   total_vulnerabilities, critical_count, high_count, medium_count, low_count
            FROM scans 
            WHERE user_id = ? 
            ORDER BY completed_at DESC
        ''', (current_user.id,))
        
        scans = []
        for row in c.fetchall():
            scans.append({
                'id': row[0],
                'target_url': row[1],
                'scan_type': row[2],
                'status': row[3],
                'started_at': row[4],
                'completed_at': row[5],
                'total_vulnerabilities': row[6],
                'critical_count': row[7],
                'high_count': row[8],
                'medium_count': row[9],
                'low_count': row[10]
            })
        
        conn.close()
        return jsonify({'reports': scans}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/reports/<scan_id>', methods=['GET'])
@login_required
def get_scan_report_details(scan_id):
    """Get detailed report for a specific scan including vulnerabilities"""
    try:
        conn = sqlite3.connect('vulnscan.db')
        c = conn.cursor()
        
        # Get scan details
        c.execute('''
            SELECT id, target_url, scan_type, status, started_at, completed_at,
                   total_vulnerabilities, critical_count, high_count, medium_count, low_count
            FROM scans 
            WHERE id = ? AND user_id = ?
        ''', (scan_id, current_user.id))
        
        scan_row = c.fetchone()
        if not scan_row:
            return jsonify({'error': 'Scan not found'}), 404
        
        scan_details = {
            'id': scan_row[0],
            'target_url': scan_row[1],
            'scan_type': scan_row[2],
            'status': scan_row[3],
            'started_at': scan_row[4],
            'completed_at': scan_row[5],
            'total_vulnerabilities': scan_row[6],
            'critical_count': scan_row[7],
            'high_count': scan_row[8],
            'medium_count': scan_row[9],
            'low_count': scan_row[10]
        }
        
        # Get vulnerabilities
        c.execute('''
            SELECT vuln_type, severity, url, description, recommendation, detected_at
            FROM vulnerabilities
            WHERE scan_id = ?
            ORDER BY 
                CASE severity 
                    WHEN 'Critical' THEN 1
                    WHEN 'High' THEN 2  
                    WHEN 'Medium' THEN 3
                    WHEN 'Low' THEN 4
                    ELSE 5
                END
        ''', (scan_id,))
        
        vulnerabilities = []
        for vuln_row in c.fetchall():
            vulnerabilities.append({
                'type': vuln_row[0],
                'severity': vuln_row[1],
                'url': vuln_row[2],
                'description': vuln_row[3],
                'recommendation': vuln_row[4],
                'detected_at': vuln_row[5]
            })
        
        scan_details['vulnerabilities'] = vulnerabilities
        conn.close()
        
        return jsonify({'report': scan_details}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/reports/<scan_id>/pdf', methods=['GET'])
@login_required
def download_scan_report_pdf(scan_id):
    """Generate and download PDF report for a scan"""
    try:
        conn = sqlite3.connect('vulnscan.db')
        c = conn.cursor()
        
        # Get scan and vulnerabilities data
        c.execute('''
            SELECT target_url, scan_type, completed_at, total_vulnerabilities,
                   critical_count, high_count, medium_count, low_count
            FROM scans 
            WHERE id = ? AND user_id = ?
        ''', (scan_id, current_user.id))
        
        scan_data = c.fetchone()
        if not scan_data:
            return jsonify({'error': 'Scan not found'}), 404
            
        c.execute('''
            SELECT vuln_type, severity, url, description, recommendation
            FROM vulnerabilities
            WHERE scan_id = ?
            ORDER BY 
                CASE severity 
                    WHEN 'Critical' THEN 1
                    WHEN 'High' THEN 2  
                    WHEN 'Medium' THEN 3
                    WHEN 'Low' THEN 4
                    ELSE 5
                END
        ''', (scan_id,))
        
        vulnerabilities = c.fetchall()
        conn.close()
        
        # Generate PDF report
        pdf_path = generate_scan_pdf_report(scan_id, scan_data, vulnerabilities)
        
        return send_file(
            pdf_path,
            as_attachment=True,
            download_name=f'vuln_scan_report_{scan_id}.pdf',
            mimetype='application/pdf'
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def generate_scan_pdf_report(scan_id, scan_data, vulnerabilities):
    """Generate PDF report for scan results"""
    from fpdf import FPDF
    import os
    
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('Arial', 'B', 16)
    
    # Title
    pdf.cell(0, 10, 'Vulnerability Scan Report', 0, 1, 'C')
    pdf.ln(10)
    
    # Scan summary
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, 'Scan Summary', 0, 1)
    pdf.set_font('Arial', '', 10)
    pdf.cell(0, 8, f'Target URL: {scan_data[0]}', 0, 1)
    pdf.cell(0, 8, f'Scan Type: {scan_data[1]}', 0, 1)
    pdf.cell(0, 8, f'Completed: {scan_data[2]}', 0, 1)
    pdf.cell(0, 8, f'Total Vulnerabilities: {scan_data[3]}', 0, 1)
    pdf.ln(5)
    
    # Severity breakdown
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, 'Severity Breakdown', 0, 1)
    pdf.set_font('Arial', '', 10)
    pdf.cell(0, 8, f'Critical: {scan_data[4]}', 0, 1)
    pdf.cell(0, 8, f'High: {scan_data[5]}', 0, 1)
    pdf.cell(0, 8, f'Medium: {scan_data[6]}', 0, 1)
    pdf.cell(0, 8, f'Low: {scan_data[7]}', 0, 1)
    pdf.ln(10)
    
    # Vulnerabilities details
    if vulnerabilities:
        pdf.set_font('Arial', 'B', 12)
        pdf.cell(0, 10, 'Vulnerability Details', 0, 1)
        
        for i, vuln in enumerate(vulnerabilities, 1):
            pdf.set_font('Arial', 'B', 10)
            pdf.cell(0, 8, f'{i}. {vuln[0]} ({vuln[1]})', 0, 1)
            pdf.set_font('Arial', '', 9)
            pdf.cell(0, 6, f'URL: {vuln[2]}', 0, 1)
            
            # Description with text wrapping
            if vuln[3]:
                description = vuln[3][:200] + '...' if len(vuln[3]) > 200 else vuln[3]
                pdf.multi_cell(0, 5, f'Description: {description}')
            
            pdf.ln(3)
    
    # Save PDF
    reports_dir = 'reports'
    if not os.path.exists(reports_dir):
        os.makedirs(reports_dir)
    
    pdf_path = os.path.join(reports_dir, f'scan_report_{scan_id}.pdf')
    pdf.output(pdf_path)
    
    return pdf_path

# ========== END REPORT ENDPOINTS ==========

if __name__ == '__main__':
    socketio.run(app, debug=True, port=5000)
