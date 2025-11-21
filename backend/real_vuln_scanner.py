"""
Real Vulnerability Scanner
Performs actual security testing without external dependencies
"""

import requests
import json
import threading
import time
import uuid
import sqlite3
import re
from datetime import datetime
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup
import socket

# Global jobs dictionary to track scan status
JOBS = {}

class RealVulnScanner:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        self.vulnerabilities = []
    
    def is_target_accessible(self, target_url):
        """Check if target is accessible"""
        try:
            response = self.session.get(target_url, timeout=10)
            return response.status_code == 200
        except:
            return False
    
    def scan_xss_vulnerabilities(self, target_url):
        """Test for Cross-Site Scripting vulnerabilities"""
        vulnerabilities = []
        
        # XSS test payloads
        xss_payloads = [
            '<script>alert("XSS")</script>',
            '"><script>alert("XSS")</script>',
            "javascript:alert('XSS')",
            '<img src=x onerror=alert("XSS")>',
            '\';alert("XSS");//'
        ]
        
        try:
            # Get the main page to find forms and inputs
            response = self.session.get(target_url, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Test query parameters
            for payload in xss_payloads:
                test_url = f"{target_url}?q={payload}&search={payload}"
                try:
                    test_response = self.session.get(test_url, timeout=5)
                    if payload in test_response.text and 'text/html' in test_response.headers.get('content-type', ''):
                        vulnerabilities.append({
                            'name': 'Cross-Site Scripting (XSS)',
                            'risk': 'High',
                            'url': test_url,
                            'description': 'The application appears to be vulnerable to Cross-Site Scripting. User input is not properly sanitized.',
                            'solution': 'Implement proper input validation and output encoding. Use Content Security Policy (CSP).',
                            'param': 'q, search'
                        })
                        break
                except:
                    continue
            
            # Test forms for XSS
            forms = soup.find_all('form')
            for form in forms:
                inputs = form.find_all(['input', 'textarea'])
                for inp in inputs:
                    if inp.get('type') in ['text', 'search', 'email', None]:
                        vulnerabilities.append({
                            'name': 'Potential XSS in Form Input',
                            'risk': 'Medium',
                            'url': target_url,
                            'description': f'Form input field "{inp.get("name", "unknown")}" may be vulnerable to XSS attacks.',
                            'solution': 'Implement input validation and output encoding for all form fields.',
                            'param': inp.get('name', 'unknown')
                        })
                        
        except Exception as e:
            pass
            
        return vulnerabilities
    
    def scan_sql_injection(self, target_url):
        """Test for SQL Injection vulnerabilities"""
        vulnerabilities = []
        
        # SQL injection test payloads
        sql_payloads = [
            "' OR '1'='1",
            "1' OR '1'='1' --",
            "admin'--",
            "' UNION SELECT NULL--",
            "1; DROP TABLE users--"
        ]
        
        try:
            # Test common parameters
            test_params = ['id', 'user', 'page', 'cat', 'action', 'view']
            
            for param in test_params:
                for payload in sql_payloads:
                    test_url = f"{target_url}?{param}={payload}"
                    try:
                        response = self.session.get(test_url, timeout=5)
                        
                        # Look for SQL error messages
                        sql_errors = [
                            'sql syntax', 'mysql_fetch', 'ORA-', 'Microsoft OLE DB',
                            'SQLSTATE', 'postgres', 'sqlite_', 'sql server'
                        ]
                        
                        response_lower = response.text.lower()
                        for error in sql_errors:
                            if error in response_lower:
                                vulnerabilities.append({
                                    'name': 'SQL Injection',
                                    'risk': 'Critical',
                                    'url': test_url,
                                    'description': 'The application appears to be vulnerable to SQL injection. Database errors were detected.',
                                    'solution': 'Use parameterized queries and prepared statements. Implement proper input validation.',
                                    'param': param
                                })
                                break
                                
                    except:
                        continue
                        
        except Exception as e:
            pass
            
        return vulnerabilities
    
    def scan_security_headers(self, target_url):
        """Check for missing security headers"""
        vulnerabilities = []
        
        try:
            response = self.session.get(target_url, timeout=10)
            headers = response.headers
            
            # Check for missing security headers
            security_headers = {
                'X-Frame-Options': 'Missing X-Frame-Options header allows clickjacking attacks',
                'X-Content-Type-Options': 'Missing X-Content-Type-Options header allows MIME sniffing',
                'X-XSS-Protection': 'Missing X-XSS-Protection header reduces XSS protection',
                'Strict-Transport-Security': 'Missing HSTS header allows protocol downgrade attacks',
                'Content-Security-Policy': 'Missing CSP header allows various injection attacks'
            }
            
            for header, description in security_headers.items():
                if header not in headers:
                    severity = 'High' if header in ['Content-Security-Policy', 'X-Frame-Options'] else 'Medium'
                    vulnerabilities.append({
                        'name': f'Missing Security Header: {header}',
                        'risk': severity,
                        'url': target_url,
                        'description': description,
                        'solution': f'Add the {header} header to your web server configuration.',
                        'param': ''
                    })
                    
        except Exception as e:
            pass
            
        return vulnerabilities
    
    def scan_directory_listing(self, target_url):
        """Check for directory listing vulnerabilities"""
        vulnerabilities = []
        
        common_dirs = [
            '/admin/', '/backup/', '/config/', '/db/', '/logs/', 
            '/temp/', '/test/', '/uploads/', '/files/', '/.git/'
        ]
        
        try:
            parsed_url = urlparse(target_url)
            base_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
            
            for directory in common_dirs:
                test_url = urljoin(base_url, directory)
                try:
                    response = self.session.get(test_url, timeout=5)
                    
                    # Check for directory listing indicators
                    listing_indicators = [
                        'Index of', 'Directory Listing', '<title>Index of',
                        'Parent Directory', '[DIR]', '[TXT]'
                    ]
                    
                    for indicator in listing_indicators:
                        if indicator in response.text:
                            vulnerabilities.append({
                                'name': 'Directory Listing Enabled',
                                'risk': 'Medium',
                                'url': test_url,
                                'description': f'Directory listing is enabled for {directory}, which may expose sensitive files.',
                                'solution': 'Disable directory listing in your web server configuration.',
                                'param': ''
                            })
                            break
                            
                except:
                    continue
                    
        except Exception as e:
            pass
            
        return vulnerabilities
    
    def scan_sensitive_files(self, target_url):
        """Check for sensitive file exposure"""
        vulnerabilities = []
        
        sensitive_files = [
            '/robots.txt', '/.env', '/config.php', '/wp-config.php',
            '/database.yml', '/settings.py', '/.htaccess', '/web.config',
            '/phpinfo.php', '/info.php', '/backup.sql', '/dump.sql'
        ]
        
        try:
            parsed_url = urlparse(target_url)
            base_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
            
            for file_path in sensitive_files:
                test_url = urljoin(base_url, file_path)
                try:
                    response = self.session.get(test_url, timeout=5)
                    
                    if response.status_code == 200 and len(response.text) > 50:
                        # Check for sensitive content patterns
                        sensitive_patterns = [
                            'password', 'secret', 'key', 'token', 'database',
                            'mysql', 'postgres', 'mongodb', 'redis'
                        ]
                        
                        content_lower = response.text.lower()
                        for pattern in sensitive_patterns:
                            if pattern in content_lower:
                                vulnerabilities.append({
                                    'name': 'Sensitive File Exposure',
                                    'risk': 'High',
                                    'url': test_url,
                                    'description': f'Sensitive file {file_path} is accessible and may contain confidential information.',
                                    'solution': 'Remove or restrict access to sensitive configuration files.',
                                    'param': ''
                                })
                                break
                                
                except:
                    continue
                    
        except Exception as e:
            pass
            
        return vulnerabilities

def start_real_scan_worker(job_id, target_url):
    """Background worker to handle real vulnerability scanning"""
    try:
        # Update job status
        JOBS[job_id]['status'] = 'running'
        JOBS[job_id]['progress'] = 0
        
        # Initialize scanner
        scanner = RealVulnScanner()
        
        # Check if target is accessible
        if not scanner.is_target_accessible(target_url):
            JOBS[job_id]['status'] = 'error'
            JOBS[job_id]['error'] = 'Target URL is not accessible'
            return
        
        all_vulnerabilities = []
        scan_progress = 0
        
        # Run different vulnerability tests
        scan_tests = [
            ('Checking for XSS vulnerabilities...', scanner.scan_xss_vulnerabilities),
            ('Testing for SQL injection...', scanner.scan_sql_injection),
            ('Analyzing security headers...', scanner.scan_security_headers),
            ('Checking directory listings...', scanner.scan_directory_listing),
            ('Scanning for sensitive files...', scanner.scan_sensitive_files)
        ]
        
        total_tests = len(scan_tests)
        
        for i, (message, test_func) in enumerate(scan_tests):
            JOBS[job_id]['message'] = message
            JOBS[job_id]['progress'] = int((i / total_tests) * 100)
            
            try:
                vulnerabilities = test_func(target_url)
                all_vulnerabilities.extend(vulnerabilities)
            except Exception as e:
                print(f"Error in {test_func.__name__}: {e}")
            
            time.sleep(2)  # Simulate realistic scan timing
        
        # Scan completed
        JOBS[job_id]['status'] = 'finished'
        JOBS[job_id]['progress'] = 100
        JOBS[job_id]['message'] = 'Scan completed'
        JOBS[job_id]['alerts'] = all_vulnerabilities
        
        # Save scan results to database
        user_id = JOBS[job_id].get('user_id', 1)
        save_scan_results_to_db(job_id, target_url, all_vulnerabilities, user_id)
        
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
        'message': 'Initializing scan...',
        'alerts': [],
        'error': None,
        'created_at': time.time(),
        'user_id': user_id
    }
    
    # Start background worker thread
    worker_thread = threading.Thread(
        target=start_real_scan_worker,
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
            VALUES (?, ?, ?, 'security_scan', 'completed', ?, ?, ?, ?, ?, ?, ?)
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
                alert.get('name', 'Unknown'),
                alert.get('risk', 'Low'),
                alert.get('url', target_url),
                alert.get('description', ''),
                alert.get('solution', '')
            ))
        
        conn.commit()
        conn.close()
        
        print(f"✅ Saved real scan results to database: {total_vulns} vulnerabilities found")
        
    except Exception as e:
        print(f"❌ Error saving scan results to database: {e}")