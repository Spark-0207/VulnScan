# VulnScan - Advanced Web Vulnerability Scanner

![VulnScan Logo](https://img.shields.io/badge/VulnScan-Advanced%20Security-blue)
![Python](https://img.shields.io/badge/Python-3.8+-green)
![React](https://img.shields.io/badge/React-18.2-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

VulnScan is an advanced, intelligent, and user-friendly web vulnerability scanner built to identify and mitigate security flaws in websites and web applications. It's designed for cybersecurity professionals, developers, and system administrators who want to protect their digital assets with precision and automation.

## 🚀 Core Features

### ✅ Scan Scheduling

- Schedule one-time or recurring vulnerability scans
- Automate regular security checks to ensure continuous protection
- Support for daily, weekly, and monthly scan frequencies

### 🎯 Common Attack Simulation

- Tests against known web vulnerabilities:
  - SQL Injection
  - Cross-Site Scripting (XSS)
  - Cross-Site Request Forgery (CSRF)
  - Command Injection
  - Broken Authentication
  - Sensitive Data Exposure
  - Security Misconfiguration
  - XML External Entity (XXE)
  - Insecure Deserialization
  - And more...

### 📊 Real-Time Scanning Dashboard

- Live scan progress indicators
- Detailed vulnerability detection logs
- Interactive dashboard to monitor ongoing scans
- View results in real-time with WebSocket updates

### 📄 Reports & PDF Export

- Generates detailed vulnerability reports
- Highlights severity levels (Critical, High, Medium, Low)
- Lists affected URLs with descriptions
- Provides suggested fixes and recommendations
- Export results in PDF for sharing, auditing, or compliance

### 📧 Email Alerts

- Get instant email notifications when vulnerabilities are found
- Keep teams informed without constantly monitoring the dashboard
- Configurable alert settings per scheduled scan

### 🔄 Smart Attack Retry System

- If no vulnerabilities detected in initial scan
- Performs simulated deep attacks to uncover hidden flaws
- Ensures thorough security coverage

### 🔐 User Authentication System

- Secure login and access control powered by Flask-Login
- Only authorized users can perform or view scans
- Password hashing with Werkzeug security

### 🔌 API Mode

- RESTful endpoints for integration with CI/CD pipelines
- Ideal for automated security testing workflows
- JSON API responses for easy integration

## 🛠️ Technical Stack

### Frontend

- **React.js** 18.2 - Modern, animated UI with interactive dashboard
- **Framer Motion** - Smooth animations and transitions
- **Recharts** - Data visualization
- **Socket.IO Client** - Real-time updates
- **Axios** - HTTP client for API calls
- **React Router** - Client-side routing
- **React Toastify** - Beautiful notifications

### Backend

- **Flask** 2.3 - Lightweight Python web framework
- **Flask-SocketIO** - Real-time bidirectional communication
- **Flask-Login** - User session management
- **Flask-CORS** - Cross-Origin Resource Sharing support
- **SQLite** - Database for scan storage
- **FPDF** - PDF report generation

### External Tools (Optional Integration)

- **sqlmap** - SQL injection testing
- **nmap** - Network scanning
- **OWASP ZAP** - Web application security scanner
- **wfuzz** - Brute-force and fuzzing

## 📋 Prerequisites

- Python 3.8 or higher
- Node.js 14 or higher
- npm or yarn package manager

## 🔧 Installation

### 1. Clone the Repository

```bash
cd vulnscan-app
```

### 2. Backend Setup

```bash
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Initialize the database (automatic on first run)
python app.py
```

### 3. Frontend Setup

```bash
cd frontend

# Install Node.js dependencies
npm install

# Start the development server
npm start
```

## 🚀 Usage

### Starting the Application

1. **Start the Backend Server:**

```bash
cd backend
python app.py
```

The backend will run on `http://localhost:5000`

2. **Start the Frontend Development Server:**

```bash
cd frontend
npm start
```

The frontend will run on `http://localhost:3000`

### Using VulnScan

1. **Register/Login:**

   - Open `http://localhost:3000` in your browser
   - Create a new account or login with existing credentials

2. **Start a New Scan:**

   - Click "New Scan" from the dashboard
   - Enter the target URL (e.g., `https://example.com`)
   - Select scan type:
     - **Quick Scan** (5-10 minutes)
     - **Comprehensive Scan** (15-30 minutes)
     - **Custom Scan** (10-20 minutes)
   - Click "Start Scan"

3. **Monitor Real-Time Progress:**

   - Watch the scan progress in real-time
   - See vulnerabilities as they're detected
   - View detailed information about each vulnerability

4. **Schedule Automated Scans:**

   - Navigate to "Schedule" page
   - Click "Schedule New Scan"
   - Enter target URL and select frequency
   - Enable email notifications if desired

5. **View Reports:**
   - Go to "Reports" page
   - View all completed scans
   - Click "View Details" for in-depth analysis
   - Download PDF reports for documentation

## 📊 Dashboard Features

### Statistics Overview

- Total scans performed
- Total vulnerabilities found
- Critical vulnerabilities count
- Recent scan activity

### Quick Actions

- Start new scan
- Schedule automated scan
- View all reports

### Recent Scans

- Table view of latest scans
- Status indicators
- Vulnerability counts
- Quick access to details

## 🔒 Security Features

### Vulnerability Detection

- **SQL Injection** - Detects unsafe database queries
- **XSS (Cross-Site Scripting)** - Identifies unescaped user input
- **CSRF** - Checks for missing CSRF tokens
- **Security Headers** - Verifies presence of security headers
- **Directory Listing** - Detects exposed file structures
- **Sensitive Data Exposure** - Finds leaked information
- **Broken Authentication** - Tests authentication mechanisms
- **Command Injection** - Identifies system command vulnerabilities
- **Insecure Deserialization** - Checks for unsafe data handling
- **XXE (XML External Entity)** - Tests XML parsing security

### Severity Levels

- 🔴 **Critical** - Immediate action required
- 🟠 **High** - Should be fixed soon
- 🟡 **Medium** - Should be addressed
- 🟢 **Low** - Minor issue

## 📄 API Endpoints

### Authentication

- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/logout` - Logout user
- `GET /api/auth/user` - Get current user

### Scans

- `POST /api/scans/start` - Start new scan
- `GET /api/scans` - Get all user scans
- `GET /api/scans/<scan_id>` - Get scan details
- `GET /api/scans/<scan_id>/report/pdf` - Download PDF report

### Scheduled Scans

- `GET /api/scheduled-scans` - Get all scheduled scans
- `POST /api/scheduled-scans` - Create scheduled scan
- `DELETE /api/scheduled-scans/<id>` - Delete scheduled scan

### Dashboard

- `GET /api/dashboard/stats` - Get dashboard statistics

## 🔌 WebSocket Events

### Client → Server

- Connection established automatically

### Server → Client

- `scan_update` - Scan progress updates
- `vulnerability_found` - New vulnerability detected

## 🎨 Customization

### Modifying Vulnerability Tests

Edit `backend/app.py` to add or modify vulnerability patterns:

```python
VULNERABILITY_PATTERNS = {
    'Your Vulnerability Name': {
        'severity': 'Critical|High|Medium|Low',
        'description': 'Description of the vulnerability',
        'recommendation': 'How to fix it',
        'test_payloads': ['payload1', 'payload2']
    }
}
```

### Styling

Frontend styles are modular and located in:

- `frontend/src/App.css` - Global styles
- `frontend/src/pages/*.css` - Page-specific styles
- `frontend/src/components/*.css` - Component styles

## 🌐 OS Compatibility

- ✅ **Windows** (7, 8, 10, 11)
- ✅ **Linux** (Ubuntu, Debian, Kali Linux, etc.)
- ✅ **macOS** (10.15+)

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🎯 Use Cases

### For Ethical Hackers & Penetration Testers

- Comprehensive vulnerability assessment
- Automated reconnaissance
- Detailed exploit recommendations

### For Web Developers & DevSecOps Teams

- Pre-deployment security checks
- CI/CD pipeline integration
- Continuous security monitoring

### For Cybersecurity Researchers

- Vulnerability research
- Security testing automation
- Custom attack pattern testing

### For Organizations

- Regular web application audits
- Compliance reporting
- Security posture assessment

## ⚠️ Disclaimer

This tool is for educational and authorized security testing purposes only. Always obtain proper authorization before scanning any website or web application. Unauthorized scanning may be illegal in your jurisdiction.

## 📞 Support

For issues, questions, or suggestions:

- Open an issue on GitHub
- Email: support@vulnscan.example.com

## 🙏 Acknowledgments

- OWASP for security testing guidelines
- Flask and React communities
- All contributors and security researchers

---

**Built with ❤️ for a more secure web**

**VulnScan** - Find Vulnerabilities Before They Find You
