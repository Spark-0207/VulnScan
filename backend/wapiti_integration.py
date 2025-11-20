"""
Wapiti Integration Module
Provides vulnerability scanning using Wapiti CLI
Supports both localhost and authorized external domains
"""

import os
import json
import uuid
import subprocess
import threading
from datetime import datetime
from typing import Dict, Any, Optional
from urllib.parse import urlparse
from scan_config import is_scan_authorized, ENABLE_EXTERNAL_SCANNING

# Configuration
# Find wapiti.exe in user's AppData directory
WAPITI_BIN = os.path.join(os.getenv('APPDATA'), 'Python', 'Python313', 'Scripts', 'wapiti.exe')
if not os.path.exists(WAPITI_BIN):
    WAPITI_BIN = "wapiti"  # Fallback to PATH
RESULTS_DIR = "results"
MAX_TIMEOUT = 3600  # 1 hour max scan time

# In-memory job tracking
JOBS: Dict[str, Dict[str, Any]] = {}

def extract_domain(url: str) -> str:
    """Extract domain/hostname from URL"""
    try:
        parsed = urlparse(url)
        return parsed.hostname or parsed.netloc.split(':')[0]
    except Exception:
        return ""

def is_allowed_url(url: str) -> tuple[bool, str]:
    """
    Check if URL is allowed to be scanned
    Returns (is_allowed, reason_message)
    """
    domain = extract_domain(url)
    if not domain:
        return False, "Invalid URL format"
    
    return is_scan_authorized(domain)

def validate_scan_request(data: dict) -> tuple[Optional[str], Optional[dict]]:
    """Validate scan request and return (error_message, validated_data)"""
    url = data.get("url")
    
    if not url:
        return "Missing required field: url", None
    
    # Validate URL format
    if not url.startswith(("http://", "https://")):
        return "URL must start with http:// or https://", None
    
    # Check authorization
    is_allowed, reason = is_allowed_url(url)
    if not is_allowed:
        return f"Forbidden: {reason}", None
    
    # Validate optional parameters with safe defaults
    max_threads = data.get("max_threads", 4)
    delay = data.get("delay", 10)
    cookie = data.get("cookie", "")
    
    # Cap to safe values
    if max_threads > 10:
        max_threads = 10
    if max_threads < 1:
        max_threads = 1
    if delay > 30:
        delay = 30
    if delay < 10:
        delay = 10
    
    return None, {
        "url": url,
        "max_threads": max_threads,
        "delay": delay,
        "cookie": cookie
    }

def run_wapiti_scan(job_id: str, url: str, options: dict):
    """Run Wapiti scan in background thread using per-job directory output."""
    try:
        JOBS[job_id]["status"] = "running"
        JOBS[job_id]["started_at"] = datetime.now().isoformat()

        # Ensure base results directory exists
        os.makedirs(RESULTS_DIR, exist_ok=True)

        # Create per-job output directory (Wapiti expects a directory for -o when format is json)
        out_dir = os.path.join(RESULTS_DIR, job_id)
        os.makedirs(out_dir, exist_ok=True)

        # Build Wapiti command (output directory instead of file)
        cmd = [
            WAPITI_BIN,
            "-u", url,
            "-f", "json",
            "-o", out_dir,
            "--scope", "url",  # Fast: Only scan the exact URL (not folder/domain)
            "-v", "1",  # Verbose level 1
            "-d", "2",  # Limit crawl depth
            "--max-links-per-page", "20",  # Limit links per page
            "-m", "sql,xss,exec,file"  # Only test critical vulnerabilities (fast)
        ]

        # Add optional parameters (using correct Wapiti arguments)
        if options.get("max_threads"):
            cmd.extend(["--tasks", str(min(options["max_threads"], 8))])  # Cap at 8 for speed

        if options.get("delay"):
            cmd.extend(["-t", str(max(options["delay"], 5))])  # Reduced min to 5 seconds

        if options.get("cookie"):
            cmd.extend(["-C", options["cookie"]])

        print(f"[Wapiti] Starting FAST scan {job_id} for {url}")
        print(f"[Wapiti] Command: {' '.join(cmd)}")

        # Set environment to handle Unicode output properly
        env = os.environ.copy()
        env['PYTHONIOENCODING'] = 'utf-8'
        env['PYTHONUTF8'] = '1'

        # Execute Wapiti with timeout
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=MAX_TIMEOUT,
            env=env,
            encoding='utf-8',
            errors='ignore'  # Ignore encoding errors instead of crashing
        )

        # Always capture stdout/stderr for diagnostics
        JOBS[job_id]["stdout"] = result.stdout
        JOBS[job_id]["stderr"] = result.stderr

        # Discover JSON report file produced by Wapiti
        json_report_path = None
        if os.path.isdir(out_dir):
            for entry in os.listdir(out_dir):
                if entry.lower().endswith(".json"):
                    json_report_path = os.path.join(out_dir, entry)
                    break

        if result.returncode == 0 and json_report_path and os.path.exists(json_report_path):
            try:
                with open(json_report_path, 'r', encoding='utf-8') as f:
                    scan_result = json.load(f)
            except Exception as read_err:
                JOBS[job_id]["status"] = "error"
                JOBS[job_id]["error"] = f"Failed to read JSON report: {read_err}"
                JOBS[job_id]["completed_at"] = datetime.now().isoformat()
                print(f"[Wapiti] Scan {job_id} JSON read error: {read_err}")
                return

            JOBS[job_id]["status"] = "finished"
            JOBS[job_id]["result_path"] = json_report_path
            JOBS[job_id]["result"] = scan_result
            JOBS[job_id]["completed_at"] = datetime.now().isoformat()

            # Count vulnerabilities (structure may vary; handle dict of lists)
            vuln_count = 0
            vulns = scan_result.get("vulnerabilities")
            if isinstance(vulns, dict):
                for vuln_type_list in vulns.values():
                    if isinstance(vuln_type_list, list):
                        vuln_count += len(vuln_type_list)
            JOBS[job_id]["vulnerability_count"] = vuln_count

            print(f"[Wapiti] Scan {job_id} completed successfully. Found {vuln_count} vulnerabilities.")
        else:
            # Determine specific failure reason
            failure_reason = []
            if result.returncode != 0:
                failure_reason.append(f"return code {result.returncode}")
            if not json_report_path:
                failure_reason.append("no JSON report produced")
            JOBS[job_id]["status"] = "error"
            JOBS[job_id]["error"] = "Wapiti scan failed: " + ", ".join(failure_reason)
            JOBS[job_id]["completed_at"] = datetime.now().isoformat()
            print(f"[Wapiti] Scan {job_id} failed: {'; '.join(failure_reason)}")

    except subprocess.TimeoutExpired:
        JOBS[job_id]["status"] = "error"
        JOBS[job_id]["error"] = f"Scan timeout after {MAX_TIMEOUT} seconds"
        JOBS[job_id]["completed_at"] = datetime.now().isoformat()
        print(f"[Wapiti] Scan {job_id} timed out")

    except FileNotFoundError:
        JOBS[job_id]["status"] = "error"
        JOBS[job_id]["error"] = "Wapiti binary not found. Please install wapiti3 or set WAPITI_BIN correctly."
        JOBS[job_id]["completed_at"] = datetime.now().isoformat()
        print(f"[Wapiti] Wapiti binary not found for job {job_id}")

    except Exception as e:
        JOBS[job_id]["status"] = "error"
        JOBS[job_id]["error"] = str(e)
        JOBS[job_id]["completed_at"] = datetime.now().isoformat()
        print(f"[Wapiti] Scan {job_id} error: {str(e)}")

def create_scan_job(data: dict) -> tuple[str, int]:
    """Create new scan job and return (job_id, status_code)"""
    # Validate request
    error, validated_data = validate_scan_request(data)
    if error:
        return error, 403 if "Forbidden" in error else 400
    
    # Create job
    job_id = str(uuid.uuid4())
    
    JOBS[job_id] = {
        "job_id": job_id,
        "target": validated_data["url"],
        "status": "queued",
        "created_at": datetime.now().isoformat(),
        "options": {
            "max_threads": validated_data["max_threads"],
            "delay": validated_data["delay"],
            "cookie": validated_data["cookie"]
        }
    }
    
    # Start scan in background thread
    thread = threading.Thread(
        target=run_wapiti_scan,
        args=(job_id, validated_data["url"], validated_data),
        daemon=True
    )
    thread.start()
    
    return job_id, 202

def get_job_status(job_id: str) -> tuple[Optional[dict], int]:
    """Get job status by ID"""
    if job_id not in JOBS:
        return None, 404
    
    job = JOBS[job_id]
    
    # Return status without full result data
    status_data = {
        "job_id": job["job_id"],
        "target": job["target"],
        "status": job["status"],
        "created_at": job.get("created_at"),
        "started_at": job.get("started_at"),
        "completed_at": job.get("completed_at")
    }
    
    if job["status"] == "finished":
        status_data["result_path"] = job.get("result_path")
        status_data["vulnerability_count"] = job.get("vulnerability_count", 0)
    
    if job["status"] == "error":
        status_data["error"] = job.get("error")
        status_data["stderr"] = job.get("stderr")
    
    return status_data, 200

def get_job_result_file(job_id: str) -> tuple[Optional[str], int]:
    """Get path to result JSON file"""
    if job_id not in JOBS:
        return None, 404
    
    job = JOBS[job_id]
    
    if job["status"] != "finished":
        return None, 400  # Not ready yet
    
    result_path = job.get("result_path")
    if not result_path or not os.path.exists(result_path):
        return None, 404
    
    return result_path, 200
