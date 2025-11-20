# Wapiti External Scanning Configuration Guide

## ⚠️ IMPORTANT LEGAL WARNING

**Scanning websites without authorization is ILLEGAL and can result in:**

- Criminal prosecution (Computer Fraud and Abuse Act, Computer Misuse Act, etc.)
- Civil lawsuits and financial damages
- Loss of professional credentials
- Imprisonment in severe cases

**Only scan websites if:**

1. ✅ You own the website
2. ✅ You have written authorization from the owner
3. ✅ The website is part of an approved bug bounty program
4. ✅ You're testing in a legal training environment

---

## 🔧 How to Configure External Scanning

### Step 1: Open Configuration File

Edit: `backend/scan_config.py`

### Step 2: Enable External Scanning

```python
# Change this from False to True
ENABLE_EXTERNAL_SCANNING = True
```

### Step 3: Add Your Authorized Domains

```python
AUTHORIZED_DOMAINS = [
    "localhost",
    "127.0.0.1",

    # Add YOUR domains here:
    "mywebsite.com",              # Your main domain
    "www.mywebsite.com",          # With www
    "staging.mywebsite.com",      # Staging server
    "api.mywebsite.com",          # API subdomain
]
```

### Step 4: Document Authorization (Recommended)

```python
SCAN_AUTHORIZATIONS = {
    "mywebsite.com": {
        "owner": "Your Name / Your Company",
        "authorization_date": "2025-11-19",
        "purpose": "Security vulnerability assessment",
        "notes": "Personal website - full ownership",
    },
    "clientsite.com": {
        "owner": "Client Company Name",
        "authorization_date": "2025-11-19",
        "contract": "Security Assessment Agreement #12345",
        "authorized_by": "John Doe (CTO)",
        "contact": "john.doe@clientsite.com",
        "expires": "2026-11-19",
        "scope": "Full website vulnerability scan",
    }
}
```

### Step 5: Restart Flask Server

```powershell
# Stop current server (Ctrl+C in the terminal)
# Then restart:
cd backend
python app.py
```

---

## 📋 Configuration Examples

### Example 1: Personal Website

```python
ENABLE_EXTERNAL_SCANNING = True

AUTHORIZED_DOMAINS = [
    "localhost",
    "127.0.0.1",
    "myblog.com",
    "www.myblog.com",
]

SCAN_AUTHORIZATIONS = {
    "myblog.com": {
        "owner": "John Doe",
        "authorization_date": "2025-11-19",
        "purpose": "Security assessment of personal blog",
        "notes": "I own this domain",
    }
}
```

### Example 2: Client Project (With Authorization)

```python
ENABLE_EXTERNAL_SCANNING = True

AUTHORIZED_DOMAINS = [
    "localhost",
    "127.0.0.1",
    "clientwebsite.com",
    "staging.clientwebsite.com",
]

SCAN_AUTHORIZATIONS = {
    "clientwebsite.com": {
        "owner": "ABC Corporation",
        "authorization_date": "2025-11-19",
        "contract": "Penetration Testing Agreement dated 2025-11-15",
        "authorized_by": "Jane Smith (CISO, ABC Corp)",
        "contact": "jane.smith@abccorp.com",
        "scope": "Full penetration testing of production and staging environments",
        "expires": "2025-12-31",
        "emergency_contact": "+1-555-0123",
    }
}
```

### Example 3: Bug Bounty Program

```python
ENABLE_EXTERNAL_SCANNING = True

AUTHORIZED_DOMAINS = [
    "localhost",
    "127.0.0.1",
    "bugbounty.company.com",  # Check program rules first!
]

SCAN_AUTHORIZATIONS = {
    "bugbounty.company.com": {
        "owner": "Company Name",
        "authorization_date": "2025-11-19",
        "program": "HackerOne Bug Bounty Program",
        "program_url": "https://hackerone.com/company",
        "scope": "As defined in bug bounty program rules",
        "notes": "Must follow program rules and scope",
    }
}
```

---

## ✅ Testing Your Configuration

### 1. Check Current Configuration

Visit: `http://127.0.0.1:5000/scan/config`

You'll see:

```json
{
  "external_scanning_enabled": true,
  "authorized_domains": ["localhost", "127.0.0.1", "mywebsite.com"],
  "localhost_always_allowed": true
}
```

### 2. Test Localhost (Always Works)

- URL: `http://localhost:3000`
- Should always be allowed

### 3. Test Authorized Domain

- URL: `https://mywebsite.com`
- Should work if added to AUTHORIZED_DOMAINS

### 4. Test Unauthorized Domain

- URL: `https://random-site.com`
- Should be rejected with error message

---

## 🛡️ Best Practices

### 1. Start Conservatively

```python
# Start with low intensity
# In Wapiti UI:
Parallel Tasks: 1-2
Timeout: 20-30 seconds
```

### 2. Scan During Off-Peak Hours

- Avoid busy times (9 AM - 5 PM)
- Weekend or night scanning is better
- Monitor server load

### 3. Keep Records

- Save authorization documents
- Log all scan activities
- Store scan results securely
- Document any findings immediately

### 4. Have Emergency Contact

```python
SCAN_AUTHORIZATIONS = {
    "clientsite.com": {
        # ...
        "emergency_contact": "+1-555-0123",
        "emergency_email": "security@clientsite.com",
    }
}
```

### 5. Respect Rate Limits

- Use reasonable timeout values
- Don't overwhelm target servers
- Stop if you notice any disruption

---

## 🚨 What to Do If Something Goes Wrong

### 1. Stop Immediately

- Close Wapiti UI
- Press Ctrl+C in Flask terminal
- Document what happened

### 2. Contact Site Owner

- Use emergency contact info
- Explain what you were doing
- Provide scan logs

### 3. Document Everything

- Timestamp of issue
- What you were scanning
- Any error messages
- Actions taken

---

## 📚 Legal Resources

### Get Written Authorization Template:

```
SECURITY ASSESSMENT AUTHORIZATION

I, [Name], [Title] of [Company], hereby authorize [Your Name/Company]
to perform security vulnerability assessments on:

Domains: [list domains]
IP Ranges: [if applicable]
Period: [start date] to [end date]

Scope:
- Vulnerability scanning
- [other activities]

Out of Scope:
- Social engineering
- Denial of service testing
- [other restrictions]

Signature: _______________
Date: _______________
Contact: [email/phone]
```

### Bug Bounty Programs:

- HackerOne: https://hackerone.com
- Bugcrowd: https://bugcrowd.com
- Intigriti: https://intigriti.com
- YesWeHack: https://yeswehack.com

### Training Platforms (Legal Practice):

- HackTheBox: https://hackthebox.com
- TryHackMe: https://tryhackme.com
- PentesterLab: https://pentesterlab.com
- OWASP WebGoat: https://owasp.org/www-project-webgoat/

---

## 🔍 Quick Start for YOUR Website

If you're scanning your own website:

```python
# backend/scan_config.py

ENABLE_EXTERNAL_SCANNING = True

AUTHORIZED_DOMAINS = [
    "localhost",
    "127.0.0.1",
    "your-actual-domain.com",  # ← Change this!
]

SCAN_AUTHORIZATIONS = {
    "your-actual-domain.com": {
        "owner": "Your Name",
        "authorization_date": "2025-11-19",
        "purpose": "Security testing of my own website",
        "notes": "I am the owner of this domain",
    }
}
```

Then restart Flask and scan: `https://your-actual-domain.com`

---

## ❓ Need Help?

1. **Configuration issues**: Check `backend/scan_config.py` syntax
2. **Permission errors**: Verify ENABLE_EXTERNAL_SCANNING = True
3. **Domain not working**: Ensure exact domain match in AUTHORIZED_DOMAINS
4. **Wapiti errors**: Check scan logs in Flask terminal

---

**Remember: With great power comes great responsibility. Scan ethically and legally! 🛡️**
