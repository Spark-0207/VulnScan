# 🚀 Quick Start: Scan Your Own Website

## Step 1: Edit Configuration (2 minutes)

Open: `backend/scan_config.py`

Change these lines:

```python
# Line 11: Enable external scanning
ENABLE_EXTERNAL_SCANNING = True  # ← Change False to True

# Lines 15-24: Add your domain
AUTHORIZED_DOMAINS = [
    "localhost",
    "127.0.0.1",
    "yourwebsite.com",  # ← Add your actual domain here
    "www.yourwebsite.com",  # ← Add with www if needed
]
```

## Step 2: Document Your Authorization (Optional but Recommended)

```python
# Lines 28-40: Add authorization info
SCAN_AUTHORIZATIONS = {
    "yourwebsite.com": {
        "owner": "Your Name",
        "authorization_date": "2025-11-19",
        "purpose": "Security testing my own website",
        "notes": "I own this domain",
    }
}
```

## Step 3: Restart Flask

```powershell
# In terminal, press Ctrl+C to stop Flask
# Then restart:
python app.py
```

## Step 4: Start Scanning!

1. Open: `http://127.0.0.1:5000`
2. Enter your website URL: `https://yourwebsite.com`
3. Click "🚀 Start Scan"
4. Wait for results (5-30 minutes)

---

## 🎯 Alternative: Use Setup Script

Run this for guided configuration:

```powershell
cd backend
python configure_scanning.py
```

Follow the prompts to automatically generate configuration.

---

## ✅ Verify Configuration

Check if external scanning is enabled:

- Visit: `http://127.0.0.1:5000/scan/config`
- Should show: `"external_scanning_enabled": true`

---

## 📋 Example for YOUR Site

If your website is `example.com`:

```python
ENABLE_EXTERNAL_SCANNING = True

AUTHORIZED_DOMAINS = [
    "localhost",
    "127.0.0.1",
    "example.com",          # ← Your domain
    "www.example.com",      # ← With www
]

SCAN_AUTHORIZATIONS = {
    "example.com": {
        "owner": "Your Name",
        "authorization_date": "2025-11-19",
        "purpose": "Security assessment",
        "notes": "My personal website",
    }
}
```

---

## ⚠️ Important Reminders

1. ✅ Only scan websites YOU OWN
2. ✅ External scanning is YOUR RESPONSIBILITY
3. ✅ Keep authorization documents
4. ✅ Start with low-intensity scans
5. ⛔ NEVER scan sites without permission

---

**That's it! You're ready to scan your own website! 🎉**

For detailed information, see: `EXTERNAL_SCANNING_GUIDE.md`
