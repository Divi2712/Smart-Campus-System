from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

# Database Setup Function
def init_db():
    conn = sqlite3.connect('campus.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS complaints
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, room TEXT, issue TEXT, category TEXT, status TEXT)''')
    conn.commit()
    conn.close()

# THE SMART LOGIC: Auto-Categorize based on keywords
def smart_categorize(issue_text):
    text = issue_text.lower()
    if any(word in text for word in ['fan', 'light', 'switch', 'power', 'ac']):
        return "Electrical"
    elif any(word in text for word in ['water', 'pipe', 'leak', 'washroom', 'tap']):
        return "Plumbing"
    elif any(word in text for word in ['wifi', 'internet', 'projector', 'computer', 'network']):
        return "IT & Network"
    elif any(word in text for word in ['bench', 'chair', 'board', 'door']):
        return "Carpentry"
    else:
        return "General Maintenance"

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        name = request.form['name']
        room = request.form['room']
        issue = request.form['issue']
        
        # Applying our Smart Logic
        category = smart_categorize(issue)
        status = "Pending"

        # Save to Database
        conn = sqlite3.connect('campus.db')
        c = conn.cursor()
        c.execute("INSERT INTO complaints (name, room, issue, category, status) VALUES (?, ?, ?, ?, ?)", 
                  (name, room, issue, category, status))
        conn.commit()
        conn.close()
        
        return redirect('/dashboard') # Redirect to see the magic
    
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    conn = sqlite3.connect('campus.db')
    c = conn.cursor()
    c.execute("SELECT * FROM complaints ORDER BY id DESC")
    complaints = c.fetchall()
    conn.close()
    return render_template('dashboard.html', complaints=complaints)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)