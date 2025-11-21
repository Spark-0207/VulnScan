"""
Local Vulnerable Web Application for Testing
Run this on port 8080 to test your scanner locally
"""

from flask import Flask, request, render_template_string, redirect, make_response
import sqlite3
import os

app = Flask(__name__)

# Vulnerable HTML templates
VULNERABLE_LOGIN = """
<!DOCTYPE html>
<html>
<head>
    <title>Vulnerable Demo Site</title>
    <style>
        body { font-family: Arial; margin: 40px; background: #f5f5f5; }
        .container { max-width: 600px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; }
        .vulnerable { color: red; font-weight: bold; }
        input, button { padding: 10px; margin: 5px; width: 200px; }
        .warning { background: #fff3cd; padding: 15px; border-radius: 5px; margin: 20px 0; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚨 Vulnerable Demo Website</h1>
        <div class="warning">
            <strong>⚠️ Warning:</strong> This is intentionally vulnerable for security testing purposes only!
        </div>
        
        <h2>Login Form (SQL Injection Vulnerable)</h2>
        <form method="POST" action="/login">
            <input type="text" name="username" placeholder="Username" required><br>
            <input type="password" name="password" placeholder="Password" required><br>
            <button type="submit">Login</button>
        </form>
        
        <h2>Search Form (XSS Vulnerable)</h2>
        <form method="GET" action="/search">
            <input type="text" name="q" placeholder="Search query" value="{{ query }}"><br>
            <button type="submit">Search</button>
        </form>
        {% if query %}
        <p>You searched for: {{ query|safe }}</p>
        {% endif %}
        
        <h2>Comment Form (Stored XSS)</h2>
        <form method="POST" action="/comment">
            <input type="text" name="comment" placeholder="Leave a comment" required><br>
            <button type="submit">Post Comment</button>
        </form>
        
        <h3>Comments:</h3>
        {% for comment in comments %}
        <div style="border: 1px solid #ddd; padding: 10px; margin: 5px 0;">
            {{ comment|safe }}
        </div>
        {% endfor %}
        
        <hr>
        <h2>File Directory</h2>
        <p><a href="/files/">Browse Files</a> (Directory Listing Enabled)</p>
        <p><a href="/admin/">Admin Panel</a></p>
        <p><a href="/config.txt">Configuration File</a></p>
        <p><a href="/backup/">Backup Directory</a></p>
    </div>
</body>
</html>
"""

# Initialize database
def init_db():
    conn = sqlite3.connect('vulnerable_demo.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (id INTEGER PRIMARY KEY, username TEXT, password TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS comments 
                 (id INTEGER PRIMARY KEY, comment TEXT)''')
    
    # Insert demo data
    c.execute("INSERT OR IGNORE INTO users VALUES (1, 'admin', 'password123')")
    c.execute("INSERT OR IGNORE INTO users VALUES (2, 'user', 'qwerty')")
    c.execute("INSERT OR IGNORE INTO comments VALUES (1, 'Welcome to our site!')")
    
    conn.commit()
    conn.close()

@app.route('/')
def home():
    # Get comments for display
    conn = sqlite3.connect('vulnerable_demo.db')
    c = conn.cursor()
    c.execute("SELECT comment FROM comments")
    comments = [row[0] for row in c.fetchall()]
    conn.close()
    
    query = request.args.get('q', '')
    return render_template_string(VULNERABLE_LOGIN, query=query, comments=comments)

@app.route('/search')
def search():
    # XSS Vulnerability - reflects user input without sanitization
    query = request.args.get('q', '')
    
    conn = sqlite3.connect('vulnerable_demo.db')
    c = conn.cursor()
    c.execute("SELECT comment FROM comments")
    comments = [row[0] for row in c.fetchall()]
    conn.close()
    
    return render_template_string(VULNERABLE_LOGIN, query=query, comments=comments)

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    
    # SQL Injection Vulnerability - unsafe query construction
    conn = sqlite3.connect('vulnerable_demo.db')
    c = conn.cursor()
    
    # Vulnerable query - allows SQL injection
    query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
    print(f"Executing query: {query}")  # For demonstration
    
    try:
        c.execute(query)
        user = c.fetchone()
        conn.close()
        
        if user:
            return f"<h1>Welcome {user[1]}!</h1><p>Login successful!</p><a href='/'>Back</a>"
        else:
            return f"<h1>Login Failed</h1><p>Invalid credentials</p><a href='/'>Back</a>"
    except Exception as e:
        conn.close()
        return f"<h1>Database Error</h1><p>{str(e)}</p><a href='/'>Back</a>"

@app.route('/comment', methods=['POST'])
def add_comment():
    # Stored XSS Vulnerability - stores unsanitized input
    comment = request.form['comment']
    
    conn = sqlite3.connect('vulnerable_demo.db')
    c = conn.cursor()
    c.execute("INSERT INTO comments (comment) VALUES (?)", (comment,))
    conn.commit()
    conn.close()
    
    return redirect('/')

@app.route('/files/')
def files():
    # Directory listing vulnerability
    return """
    <h1>File Directory</h1>
    <ul>
        <li><a href="config.txt">config.txt</a></li>
        <li><a href="database.sql">database.sql</a></li>
        <li><a href="passwords.txt">passwords.txt</a></li>
    </ul>
    <a href="/">Back to Home</a>
    """

@app.route('/admin/')
def admin():
    # Admin directory with directory listing
    return """
    <h1>Admin Directory</h1>
    <ul>
        <li><a href="users.txt">users.txt</a></li>
        <li><a href="config.php">config.php</a></li>
        <li><a href="backup.sql">backup.sql</a></li>
    </ul>
    <a href="/">Back to Home</a>
    """

@app.route('/config.txt')
def config():
    # Sensitive file exposure
    return """
    # Configuration File
    DATABASE_URL=mysql://admin:supersecret@localhost/mydb
    API_KEY=sk-1234567890abcdef
    SECRET_KEY=my_super_secret_key_123
    ADMIN_PASSWORD=admin123
    """

@app.route('/backup/')
def backup():
    return """
    <h1>Backup Directory</h1>
    <ul>
        <li><a href="backup_2024.sql">backup_2024.sql</a></li>
        <li><a href="users_backup.txt">users_backup.txt</a></li>
    </ul>
    <a href="/">Back to Home</a>
    """

if __name__ == '__main__':
    init_db()
    print("🚨 Starting Vulnerable Demo Application")
    print("🔗 Access at: http://localhost:8080")
    print("⚠️  This application is INTENTIONALLY vulnerable for testing!")
    print()
    print("Vulnerabilities included:")
    print("- SQL Injection in login form")
    print("- Reflected XSS in search")
    print("- Stored XSS in comments")
    print("- Directory listing enabled")
    print("- Sensitive file exposure")
    print("- Missing security headers")
    
    app.run(host='127.0.0.1', port=8080, debug=True)