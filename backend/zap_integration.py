"""
OWASP ZAP Integration Module
Handles ZAP API calls, scan management, and result processing
"""

import requests
import json
import threading
import time
import uuid
import sqlite3
from datetime import datetime
from urllib.parse import urlparse

# ZAP Configuration
ZAP_API_URL = "http://127.0.0.1:8080"
ZAP_API_KEY = None  # Set if ZAP requires API key

# Global jobs dictionary to track scan status
JOBS = {}

class ZAPScanner:
    def __init__(self, api_url=ZAP_API_URL, api_key=ZAP_API_KEY):
        self.api_url = api_url
        self.api_key = api_key
        self.session = requests.Session()
    
    def _make_request(self, endpoint, params=None):
        """Make HTTP request to ZAP API"""
        try:
            url = f"{self.api_url}{endpoint}"
            if params is None:
                params = {}
            
            if self.api_key:
                params['apikey'] = self.api_key
            
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"ZAP API request failed: {str(e)}")
    
    def is_zap_running(self):
        """Check if ZAP is running and accessible"""
        try:
            self._make_request("/JSON/core/view/version/")
            return True
        except:
            return False
    
    def start_active_scan(self, target_url):
        """Start ZAP Active Scan"""
        if not self.is_zap_running():
            raise Exception("ZAP is not running. Please start ZAP daemon on http://127.0.0.1:8080")
        
        # Validate URL is localhost/127.0.0.1 only
        parsed = urlparse(target_url)
        if parsed.hostname not in ['localhost', '127.0.0.1']:
            raise Exception("Only localhost and 127.0.0.1 URLs are allowed for security")
        
        try:
            # Start active scan
            result = self._make_request("/JSON/ascan/action/scan/", {
                'url': target_url,
                'recurse': 'true',
                'inScopeOnly': 'false'
            })
            
            scan_id = result.get('scan')
            if not scan_id:
                raise Exception("Failed to start ZAP scan")
            
            return scan_id
        except Exception as e:
            raise Exception(f"Failed to start ZAP scan: {str(e)}")
    
    def get_scan_status(self, scan_id):
        """Get scan progress status"""
        try:
            result = self._make_request("/JSON/ascan/view/status/", {
                'scanId': scan_id
            })
            
            status_value = int(result.get('status', 0))
            
            if status_value == 100:
                return 'finished', status_value
            elif status_value > 0:
                return 'running', status_value
            else:
                return 'queued', status_value
                
        except Exception as e:
            return 'error', 0
    
    def get_alerts(self, target_url):
        """Get vulnerability alerts from ZAP"""
        try:
            result = self._make_request("/JSON/core/view/alerts/", {
                'baseurl': target_url
            })
            
            alerts = result.get('alerts', [])
            return alerts
        except Exception as e:
            raise Exception(f"Failed to get ZAP alerts: {str(e)}")

def start_zap_scan_worker(job_id, target_url):
    """Background worker to handle ZAP scanning"""
    try:
        # Update job status
        JOBS[job_id]['status'] = 'running'
        JOBS[job_id]['progress'] = 0
        
        # Initialize ZAP scanner
        scanner = ZAPScanner()
        
        # Start scan
        scan_id = scanner.start_active_scan(target_url)
        JOBS[job_id]['scan_id'] = scan_id
        
        # Monitor scan progress
        while True:
            status, progress = scanner.get_scan_status(scan_id)
            
            JOBS[job_id]['progress'] = progress
            
            if status == 'finished':
                JOBS[job_id]['status'] = 'finished'
                # Get alerts/vulnerabilities
                alerts = scanner.get_alerts(target_url)
                JOBS[job_id]['alerts'] = alerts
                
                # Save scan results to database
                user_id = JOBS[job_id].get('user_id', 1)
                save_scan_results_to_db(job_id, target_url, alerts, user_id)
                break
            elif status == 'error':
                JOBS[job_id]['status'] = 'error'
                JOBS[job_id]['error'] = 'ZAP scan failed'
                break
            
            # Wait before next status check
            time.sleep(3)
            
    except Exception as e:
        JOBS[job_id]['status'] = 'error'
        JOBS[job_id]['error'] = str(e)

def create_scan_job(target_url, user_id=1):
    """Create new scan job and start background worker"""
    job_id = str(uuid.uuid4())
    
    # Initialize job data
    JOBS[job_id] = {
        'job_id': job_id,
        'target': target_url,
        'status': 'queued',
        'progress': 0,
        'scan_id': None,
        'alerts': [],
        'error': None,
        'created_at': time.time(),
        'user_id': user_id
    }
    
    # Start background worker thread
    worker_thread = threading.Thread(
        target=start_zap_scan_worker,
        args=(job_id, target_url),
        daemon=True
    )
    worker_thread.start()
    
    return job_id

def get_job_status(job_id):
    """Get job status and details"""
    return JOBS.get(job_id, None)

def get_job_alerts(job_id):
    """Get vulnerability alerts for completed job"""
    job = JOBS.get(job_id)
    if not job:
        return None
    
    if job['status'] != 'finished':
        return {'error': 'Scan not completed yet'}
    
    return {'alerts': job.get('alerts', [])}

def save_scan_results_to_db(job_id, target_url, alerts, user_id=1):
    """Save scan results and vulnerabilities to database"""
    try:
        conn = sqlite3.connect('vulnscan.db')
        c = conn.cursor()
        
        # Count vulnerabilities by severity
        severity_counts = {'Critical': 0, 'High': 0, 'Medium': 0, 'Low': 0}
        for alert in alerts:
            severity = alert.get('risk', 'Low')
            if severity in severity_counts:
                severity_counts[severity] += 1
        
        total_vulns = len(alerts)
        
        # Insert scan record
        c.execute('''
            INSERT INTO scans (id, user_id, target_url, scan_type, status, 
                             started_at, completed_at, total_vulnerabilities,
                             critical_count, high_count, medium_count, low_count)
            VALUES (?, ?, ?, 'zap_active', 'completed', ?, ?, ?, ?, ?, ?, ?)
        ''', (
            job_id, user_id, target_url, 
            datetime.now().isoformat(),
            datetime.now().isoformat(),
            total_vulns,
            severity_counts['Critical'],
            severity_counts['High'], 
            severity_counts['Medium'],
            severity_counts['Low']
        ))
        
        # Insert vulnerability records
        for alert in alerts:
            c.execute('''
                INSERT INTO vulnerabilities (scan_id, vuln_type, severity, url, description, recommendation)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                job_id,
                alert.get('name', alert.get('alert', 'Unknown')),
                alert.get('risk', 'Low'),
                alert.get('url', target_url),
                alert.get('description', ''),
                alert.get('solution', '')
            ))
        
        conn.commit()
        conn.close()
        
        print(f"✅ Saved scan results to database: {total_vulns} vulnerabilities found")
        
    except Exception as e:
        print(f"❌ Error saving scan results to database: {e}")