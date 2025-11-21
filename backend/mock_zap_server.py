"""
Mock ZAP Server for Testing
Simulates ZAP API responses without requiring actual ZAP installation
"""

from flask import Flask, jsonify, request
import random
import time

app = Flask(__name__)

# Mock scan data
MOCK_SCANS = {}
SCAN_COUNTER = 1

# Mock vulnerability data
MOCK_VULNERABILITIES = [
    {
        "name": "Cross Site Scripting (Reflected)",
        "risk": "High",
        "url": "http://localhost:3000/search?q=<script>alert('XSS')</script>",
        "description": "Cross-site Scripting (XSS) attacks are a type of injection problem, in which malicious scripts are injected into the otherwise benign and trusted web sites.",
        "solution": "Phase: Architecture and Design: Use a vetted library or framework that does not allow this weakness to occur or provides constructs that make this weakness easier to avoid.",
        "param": "q"
    },
    {
        "name": "SQL Injection",
        "risk": "High", 
        "url": "http://localhost:3000/login",
        "description": "SQL injection vulnerabilities allow an attacker to alter the queries executed on the backend database.",
        "solution": "Use parameterized queries (prepared statements) or stored procedures.",
        "param": "username"
    },
    {
        "name": "Missing Anti-CSRF Tokens",
        "risk": "Medium",
        "url": "http://localhost:3000/profile",
        "description": "Cross-Site Request Forgery (CSRF) is an attack that forces an end user to execute unwanted actions on a web application.",
        "solution": "Implement anti-CSRF tokens in all state-changing requests.",
        "param": ""
    }
]

@app.route('/JSON/core/view/version/')
def get_version():
    """Mock ZAP version endpoint"""
    return jsonify({"version": "2.14.0"})

@app.route('/JSON/ascan/action/scan/')
def start_scan():
    """Mock start active scan endpoint"""
    global SCAN_COUNTER
    target_url = request.args.get('url', '')
    
    scan_id = str(SCAN_COUNTER)
    SCAN_COUNTER += 1
    
    # Initialize mock scan
    MOCK_SCANS[scan_id] = {
        'status': 0,
        'target': target_url,
        'start_time': time.time(),
        'alerts': []
    }
    
    return jsonify({"scan": scan_id})

@app.route('/JSON/ascan/view/status/')
def get_scan_status():
    """Mock scan status endpoint"""
    scan_id = request.args.get('scanId', '')
    
    if scan_id not in MOCK_SCANS:
        return jsonify({"status": "0"})
    
    scan = MOCK_SCANS[scan_id]
    elapsed = time.time() - scan['start_time']
    
    # Simulate progressive scan completion
    if elapsed < 10:  # First 10 seconds
        progress = int(elapsed * 10)  # 0-100% over 10 seconds
    else:
        progress = 100
        # Add some mock alerts when scan completes
        if not scan['alerts']:
            scan['alerts'] = random.sample(MOCK_VULNERABILITIES, random.randint(1, 3))
    
    scan['status'] = progress
    return jsonify({"status": str(progress)})

@app.route('/JSON/core/view/alerts/')
def get_alerts():
    """Mock alerts endpoint"""
    base_url = request.args.get('baseurl', '')
    
    # Find completed scans for this target
    alerts = []
    for scan_id, scan in MOCK_SCANS.items():
        if scan['target'] == base_url and scan['status'] == 100:
            alerts.extend(scan['alerts'])
    
    # If no completed scans, return some default alerts for demo
    if not alerts:
        alerts = random.sample(MOCK_VULNERABILITIES, random.randint(0, 2))
    
    return jsonify({"alerts": alerts})

if __name__ == '__main__':
    print("🚀 Mock ZAP Server starting on http://127.0.0.1:8080")
    print("This simulates ZAP API for testing purposes")
    app.run(host='127.0.0.1', port=8080, debug=True)