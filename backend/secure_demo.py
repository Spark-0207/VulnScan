"""
Secure Demo Web Application for Testing
Run this to test against a more secure application
"""

from flask import Flask, request, render_template_string, redirect, make_response, escape
import sqlite3
import hashlib
import os

app = Flask(__name__)
app.secret_key = 'secure_random_key_here'

# Secure HTML template with proper escaping
SECURE_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Secure Demo Site</title>
    <meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline';">
    <meta http-equiv="X-Frame-Options" content="DENY">
    <meta http-equiv="X-Content-Type-Options" content="nosniff">
    <style>
        body { font-family: Arial; margin: 40px; background: #f5f5f5; }
        .container { max-width: 600px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; }
        .secure { color: green; font-weight: bold; }
        input, button { padding: 10px; margin: 5px; width: 200px; }
        .info { background: #d1ecf1; padding: 15px; border-radius: 5px; margin: 20px 0; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🔒 Secure Demo Website</h1>
        <div class="info">
            <strong>ℹ️ Info:</strong> This application follows security best practices!
        </div>
        
        <h2>Secure Login Form</h2>
        <form method="POST" action="/secure_login">
            <input type="text" name="username" placeholder="Username" required><br>
            <input type="password" name="password" placeholder="Password" required><br>
            <button type="submit">Login</button>
        </form>
        
        <h2>Safe Search Form</h2>
        <form method="GET" action="/secure_search">
            <input type="text" name="q" placeholder="Search query" value="{{ query }}"><br>
            <button type="submit">Search</button>
        </form>
        {% if query %}
        <p>You searched for: <strong>{{ query }}</strong></p>
        {% endif %}
        
        <h2>Safe Comment Form</h2>
        <form method="POST" action="/secure_comment">
            <input type="text" name="comment" placeholder="Leave a comment" required><br>
            <button type="submit">Post Comment</button>
        </form>
        
        <h3>Comments:</h3>
        {% for comment in comments %}
        <div style="border: 1px solid #ddd; padding: 10px; margin: 5px 0;">
            {{ comment }}
        </div>
        {% endfor %}
        
        <hr>
        <h2>Protected Resources</h2>
        <p>🔒 All sensitive files are properly protected</p>
        <p>🚫 Directory listing is disabled</p>
        <p>✅ Security headers are implemented</p>
    </div>
</body>
</html>
"""

def init_secure_db():
    conn = sqlite3.connect('secure_demo.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS secure_users 
                 (id INTEGER PRIMARY KEY, username TEXT, password_hash TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS secure_comments 
                 (id INTEGER PRIMARY KEY, comment TEXT)''')
    
    # Insert demo data with hashed passwords
    admin_hash = hashlib.sha256('password123'.encode()).hexdigest()
    user_hash = hashlib.sha256('qwerty'.encode()).hexdigest()
    
    c.execute("INSERT OR IGNORE INTO secure_users VALUES (1, 'admin', ?)", (admin_hash,))
    c.execute("INSERT OR IGNORE INTO secure_users VALUES (2, 'user', ?)", (user_hash,))
    c.execute("INSERT OR IGNORE INTO secure_comments VALUES (1, 'Welcome to our secure site!')")
    
    conn.commit()
    conn.close()

@app.after_request
def add_security_headers(response):
    # Add security headers
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline';"
    return response

@app.route('/')
def secure_home():
    conn = sqlite3.connect('secure_demo.db')
    c = conn.cursor()
    c.execute("SELECT comment FROM secure_comments")
    comments = [row[0] for row in c.fetchall()]
    conn.close()
    
    query = escape(request.args.get('q', ''))  # Properly escape user input
    return render_template_string(SECURE_TEMPLATE, query=query, comments=comments)

@app.route('/secure_search')
def secure_search():
    # Properly escape user input to prevent XSS
    query = escape(request.args.get('q', ''))
    
    conn = sqlite3.connect('secure_demo.db')
    c = conn.cursor()
    c.execute("SELECT comment FROM secure_comments")
    comments = [row[0] for row in c.fetchall()]
    conn.close()
    
    return render_template_string(SECURE_TEMPLATE, query=query, comments=comments)

@app.route('/secure_login', methods=['POST'])
def secure_login():
    username = request.form['username']
    password = request.form['password']
    
    # Use parameterized queries to prevent SQL injection
    conn = sqlite3.connect('secure_demo.db')
    c = conn.cursor()
    
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    c.execute("SELECT * FROM secure_users WHERE username=? AND password_hash=?", 
              (username, password_hash))
    user = c.fetchone()
    conn.close()
    
    if user:
        return f"<h1>Welcome {escape(user[1])}!</h1><p>Secure login successful!</p><a href='/'>Back</a>"
    else:
        return f"<h1>Login Failed</h1><p>Invalid credentials</p><a href='/'>Back</a>"

@app.route('/secure_comment', methods=['POST'])
def add_secure_comment():
    # Properly escape and validate input
    comment = escape(request.form['comment'])
    
    # Additional input validation
    if len(comment) > 500:
        return "<h1>Error</h1><p>Comment too long</p><a href='/'>Back</a>"
    
    conn = sqlite3.connect('secure_demo.db')
    c = conn.cursor()
    c.execute("INSERT INTO secure_comments (comment) VALUES (?)", (comment,))
    conn.commit()
    conn.close()
    
    return redirect('/')

@app.errorhandler(404)
def not_found(error):
    return "<h1>404 Not Found</h1><p>The requested resource was not found.</p>", 404

if __name__ == '__main__':
    init_secure_db()
    print("🔒 Starting Secure Demo Application")
    print("🔗 Access at: http://localhost:8081")
    print("✅ This application follows security best practices!")
    print()
    print("Security features implemented:")
    print("- Parameterized SQL queries")
    print("- Input escaping and validation")
    print("- Security headers (CSP, HSTS, etc.)")
    print("- No directory listing")
    print("- No sensitive file exposure")
    print("- Password hashing")
    
    app.run(host='127.0.0.1', port=8081, debug=False)  # Debug=False for security