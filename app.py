from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = 'helpdesk_secret_123'

def create_database():
    conn = sqlite3.connect('tickets.db')
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_name TEXT,
            description TEXT,
            priority TEXT,
            status TEXT DEFAULT 'Open'
        )
    ''')
    cursor.execute("PRAGMA table_info(tickets)")
    columns = [column[1] for column in cursor.fetchall()]

    if "status" not in columns:
        cursor.execute("ALTER TABLE tickets ADD COLUMN status TEXT DEFAULT 'Open'")

    if "assigned_to" not in columns:
            cursor.execute("ALTER TABLE tickets ADD COLUMN assigned_to TEXT")

    conn.commit()
    conn.close() 

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST': 
        username = request.form.get('username') 
        password = request.form.get('password')

        if username == 'admin' and password == '1234':
            session['logged_in'] = True
            return redirect('/dashboard') 
        else:
            return "Invalid Username or Password!"
    return render_template('login.html') 
@app.route('/logout') 
def logout():
    session.pop('logged_in', None)
    return redirect('/') 
    

@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        return redirect('/')

    conn = sqlite3.connect('tickets.db')
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM tickets")
    total_tickets = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tickets WHERE status = 'Open'")
    open_tickets = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tickets WHERE status = 'In Progress'")
    in_progress_tickets = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tickets WHERE status = 'Closed'")
    closed_tickets = cursor.fetchone()[0]

    conn.close()

    return render_template(
        'dashboard.html',
        total_tickets=total_tickets,
        open_tickets=open_tickets,
        in_progress_tickets=in_progress_tickets,
        closed_tickets=closed_tickets
    ) 
@app.route('/tickets')
def view_tickets():
    search = request.args.get('q', '').strip() 
    status = request.args.get('status', '').strip()

    conn = sqlite3.connect('tickets.db')
    cursor = conn.cursor() 

    query = "SELECT id, employee_name, description, priority, status, assigned_to FROM tickets WHERE 1=1" 
    params = []

    if search:
        query += " AND (employee_name LIKE ? OR description LIKE ?)"
        params.extend([f'%{search}%', f'%{search}%'])

    if status:
        query += " AND status = ?"
        params.append(status)

    cursor.execute(query, params)
    tickets = cursor.fetchall()

    conn.close()

    return render_template('tickets.html', tickets=tickets) 
@app.route('/create_ticket', methods=['POST'])
def create_ticket():
    employee_name = request.form.get('employee_name')
    description = request.form.get('description')
    priority = request.form.get('priority') 

    conn = sqlite3.connect('tickets.db')
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO tickets (employee_name, description, priority) VALUES (?, ?, ?)",
        (employee_name, description, priority)
    )

    conn.commit()
    conn.close()

    return f"""
    <h1>Ticket Submitted Successfully!</h1>
    <p>Employee: {employee_name}</p>
    <p>Issue: {description}</p>
    <p>Priority: {priority}</p>
    <a href="/dashboard">Back to Dashboard</a>
    """



@app.route('/update_status/<int:ticket_id>', methods=['POST'])
def update_status(ticket_id):
    new_status = request.form['status']

    conn = sqlite3.connect('tickets.db')
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE tickets SET status = ? WHERE id = ?",
        (new_status, ticket_id)
    )

    conn.commit()
    conn.close()

    return redirect('/tickets')
@app.route('/assign_ticket/<int:ticket_id>', methods=['POST'])    
def assign_ticket(ticket_id):
    assigned_to = request.form['assigned_to']

    conn = sqlite3.connect('tickets.db')
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE tickets SET assigned_to = ? WHERE id = ?",
        (assigned_to, ticket_id)
    )

    conn.commit()
    conn.close()

    return redirect('/tickets')   
if __name__ == "__main__":
   create_database()
   app.run(debug=True) 