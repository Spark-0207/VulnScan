# VulnScan - Quick Setup Guide

## 🚀 Quick Start (5 Minutes)

### Step 1: Install Python Dependencies

Open a terminal/command prompt in the `backend` folder:

```bash
cd backend
pip install -r requirements.txt
```

**Expected output:** All packages installed successfully

### Step 2: Install Node.js Dependencies

Open a NEW terminal/command prompt in the `frontend` folder:

```bash
cd frontend
npm install
```

**Expected output:** Dependencies installed (this may take 2-3 minutes)

### Step 3: Start the Application

#### Option A: Using Startup Scripts (Recommended)

**On Windows:**

```bash
start.bat
```

**On Linux/Mac:**

```bash
chmod +x start.sh
./start.sh
```

#### Option B: Manual Start

**Terminal 1 (Backend):**

```bash
cd backend
python app.py
```

**Terminal 2 (Frontend):**

```bash
cd frontend
npm start
```

### Step 4: Access the Application

Open your browser and go to:

```
http://localhost:3000
```

## ✅ First Time Setup

1. **Create Account:**

   - Click "Sign Up" button
   - Enter your name, email, and password
   - Click "Create Account"

2. **Start Your First Scan:**

   - You'll be redirected to the Dashboard
   - Click "New Scan" button
   - Enter a URL (e.g., `https://example.com`)
   - Select scan type (Quick recommended for first scan)
   - Click "Start Scan"

3. **Watch Real-Time Progress:**
   - See the scan progress bar update in real-time
   - Vulnerabilities appear as they're detected
   - Get instant notifications

## 🔍 Common Issues & Solutions

### Issue: "Port already in use"

**Solution:**

- Backend (Port 5000): Kill the process using port 5000
- Frontend (Port 3000): The app will offer to use port 3001

### Issue: "Module not found" in Python

**Solution:**

```bash
cd backend
pip install -r requirements.txt --force-reinstall
```

### Issue: "npm ERR!" during installation

**Solution:**

```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Issue: Database errors

**Solution:**
Delete `vulnscan.db` file in backend folder and restart the backend server. The database will be recreated automatically.

## 📊 Testing the Application

### Test Account (Optional)

You can create a test account with:

- Email: test@vulnscan.com
- Password: TestPassword123!
- Name: Test User

### Test URLs for Scanning

Try scanning these URLs (for demonstration):

- `https://example.com` (Safe test site)
- `https://testphp.vulnweb.com` (Intentionally vulnerable test site)
- Your own website

## 🎯 Next Steps

1. **Schedule Automated Scans:**

   - Go to "Schedule" page
   - Set up daily/weekly scans for your important websites

2. **Explore Reports:**

   - View detailed vulnerability reports
   - Download PDF reports for documentation

3. **Customize Settings:**
   - Enable email notifications
   - Configure scan preferences

## 📱 Application Features Overview

### Dashboard

- View scan statistics
- See recent scan activity
- Quick access to all features

### New Scan

- Real-time scanning with progress tracking
- Instant vulnerability detection
- Live updates via WebSocket

### Schedule

- Automate recurring scans
- Set daily, weekly, or monthly frequency
- Email notifications for findings

### Reports

- View all completed scans
- Detailed vulnerability information
- Download PDF reports

## 🛠️ Development Mode

If you're developing/modifying the application:

1. **Backend Auto-Reload:**

   - Flask automatically reloads on code changes
   - Just save your Python files

2. **Frontend Hot-Reload:**

   - React automatically updates in browser
   - No need to refresh manually

3. **Database Inspection:**
   - Use SQLite browser to view database
   - Database file: `backend/vulnscan.db`

## 🔒 Security Notes

### For Production Deployment:

1. Change the Flask secret key in `backend/app.py`:

```python
app.config['SECRET_KEY'] = 'your-secure-random-key-here'
```

2. Use environment variables for sensitive data

3. Set up proper HTTPS/SSL certificates

4. Configure CORS for production domain

5. Use a production-grade database (PostgreSQL/MySQL)

6. Set up proper email SMTP configuration

## 📞 Getting Help

- Check the main README.md for detailed documentation
- Review STRUCTURE.md for project architecture
- Open an issue on GitHub for bugs
- Email support for questions

## 🎉 You're All Set!

Your VulnScan application is now running and ready to secure your web applications!

**Backend:** http://localhost:5000
**Frontend:** http://localhost:3000

Happy Scanning! 🛡️
