# from flask import Flask, render_template, request, redirect, url_for, session
# from flask_mysqldb import MySQL
# import MySQLdb.cursors
# import re
# from datetime import datetime

# app = Flask(__name__)
# app.secret_key = 'change_this_secret'

# app.config['MYSQL_HOST'] = 'localhost'
# app.config['MYSQL_USER'] = 'root'
# app.config['MYSQL_PASSWORD'] = ''      # XAMPP default
# app.config['MYSQL_DB'] = 'erp_db'

# mysql = MySQL(app)

# # ---------- AUTH ----------

# @app.route('/', methods=['GET', 'POST'])
# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     msg = ''
#     if request.method == 'POST' and 'username' in request.form and 'password' in request.form:
#         username = request.form['username']
#         password = request.form['password']

#         cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
#         cursor.execute(
#             'SELECT * FROM users WHERE username = %s AND password = %s',
#             (username, password)
#         )
#         account = cursor.fetchone()

#         if account:
#             session['loggedin'] = True
#             session['id'] = account['id']
#             session['username'] = account['username']
#             return redirect(url_for('dashboard'))
#         else:
#             msg = 'Incorrect username / password!'
#     return render_template('login.html', msg=msg)


# @app.route('/register', methods=['GET', 'POST'])
# def register():
#     msg = ''
#     if request.method == 'POST':
#         username = request.form['username']
#         email = request.form['email']
#         password = request.form['password']

#         cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
#         cursor.execute('SELECT * FROM users WHERE username = %s', (username,))
#         account = cursor.fetchone()

#         if account:
#             msg = 'Account already exists!'
#         elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):
#             msg = 'Invalid email address!'
#         elif not re.match(r'[A-Za-z0-9]+', username):
#             msg = 'Username must contain only letters and numbers!'
#         elif not username or not password or not email:
#             msg = 'Please fill out the form!'
#         else:
#             cursor.execute(
#                 'INSERT INTO users (username, email, password) VALUES (%s, %s, %s)',
#                 (username, email, password)
#             )
#             mysql.connection.commit()
#             msg = 'You have successfully registered!'
#     return render_template('register.html', msg=msg)


# @app.route('/logout')
# def logout():
#     session.clear()
#     return redirect(url_for('login'))

# # ---------- DASHBOARD & PAGES ----------

# def login_required(fn):
#     from functools import wraps
#     @wraps(fn)
#     def wrapper(*args, **kwargs):
#         if 'loggedin' not in session:
#             return redirect(url_for('login'))
#         return fn(*args, **kwargs)
#     return wrapper


# @app.route('/dashboard')
# @login_required
# def dashboard():
#     return render_template('dashboard.html')


# @app.route('/syllabus')
# @login_required
# def syllabus():
#     cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
#     cursor.execute('SELECT * FROM syllabus')
#     rows = cursor.fetchall()
#     return render_template('syllabus.html', syllabus_rows=rows)


# @app.route('/subjects')
# @login_required
# def subjects():
#     cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
#     cursor.execute('SELECT * FROM subjects')
#     rows = cursor.fetchall()
#     return render_template('subject.html', subjects=rows)


# # 
# @app.route('/attendance', methods=['GET', 'POST'])
# def attendance():
#     if 'username' not in session:
#         return redirect(url_for('login'))
    
#     today_date = datetime.now().strftime('%Y-%m-%d')
    
#     if request.method == 'POST':
#         roll_no = request.form['roll_no']
#         subject = request.form['subject']
#         status = request.form['status']
        
#         conn = get_db_connection()
#         cursor = conn.cursor()
        
#         # Insert attendance record
#         query = """
#         INSERT INTO attendance (roll_no, student_name, subject, status, created_date) 
#         VALUES (%s, %s, %s, %s, %s)
#         """
        
#         # Get student name from students table (assuming you have one)
#         cursor.execute("SELECT name FROM students WHERE roll_no = %s", (roll_no,))
#         student = cursor.fetchone()
#         student_name = student[0] if student else "Unknown"
        
#         cursor.execute(query, (roll_no, student_name, subject, status, today_date))
#         conn.commit()
#         cursor.close()
#         conn.close()
        
#         flash(f'{status} marked successfully for {roll_no}!', 'success')
#         return redirect(url_for('attendance'))
    
#     # Get today's attendance stats
#     conn = get_db_connection()
#     cursor = conn.cursor()
    
#     cursor.execute("""
#         SELECT status, COUNT(*) 
#         FROM attendance 
#         WHERE created_date = %s 
#         GROUP BY status
#     """, (today_date,))
    
#     stats = cursor.fetchall()
#     cursor.close()
#     conn.close()
    
#     # Calculate stats (Present:28, Absent:4, Late:2, Total:34)
#     present = next((count for status, count in stats if status == 'Present'), 0)
#     absent = next((count for status, count in stats if status == 'Absent'), 0)
#     late = next((count for status, count in stats if status == 'Late'), 0)
#     total = present + absent + late
    
#     return render_template('attendance.html', 
#                          today_date=today_date,
#                          present=present, absent=absent, late=late, total=total)

# @app.route('/attendance/mark', methods=['POST'])
# def mark_attendance():
#     """AJAX endpoint for marking attendance"""
#     data = request.json
#     roll_no = data['roll_no']
#     subject = data['subject']
#     status = data['status']
    
#     conn = get_db_connection()
#     cursor = conn.cursor()
    
#     today_date = datetime.now().strftime('%Y-%m-%d')
#     cursor.execute("SELECT name FROM students WHERE roll_no = %s", (roll_no,))
#     student = cursor.fetchone()
#     student_name = student[0] if student else "Unknown"
    
#     query = """
#     INSERT INTO attendance (roll_no, student_name, subject, status, created_date) 
#     VALUES (%s, %s, %s, %s, %s)
#     """
    
#     cursor.execute(query, (roll_no, student_name, subject, status, today_date))
#     conn.commit()
#     cursor.close()
#     conn.close()
    
#     return {'status': 'success', 'message': f'{status} marked for {roll_no}'}


# @app.route('/personal-details', methods=['GET', 'POST'])
# @login_required
# def personal_details():
#     cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

#     if request.method == 'POST':
#         full_name = request.form['full_name']
#         phone = request.form['phone']
#         department = request.form['department']

#         cursor.execute(
#             'UPDATE users SET full_name=%s, phone=%s, department=%s WHERE id=%s',
#             (full_name, phone, department, session['id'])
#         )
#         mysql.connection.commit()

#     cursor.execute('SELECT * FROM users WHERE id = %s', (session['id'],))
#     user = cursor.fetchone()
#     return render_template('personal_details.html', user=user)


# if __name__ == '__main__':
#     app.run(debug=True)

from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
import MySQLdb.cursors
import re
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'change_this_secret'

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''  # XAMPP default
app.config['MYSQL_DB'] = 'erp_db'

mysql = MySQL(app)

# ---------- AUTH ----------
@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    msg = ''
    if request.method == 'POST' and 'username' in request.form and 'password' in request.form:
        username = request.form['username']
        password = request.form['password']

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute(
            'SELECT * FROM users WHERE username = %s AND password = %s',
            (username, password)
        )
        account = cursor.fetchone()

        if account:
            session['loggedin'] = True
            session['id'] = account['id']
            session['username'] = account['username']
            return redirect(url_for('dashboard'))
        else:
            msg = 'Incorrect username / password!'
    return render_template('login.html', msg=msg)

@app.route('/register', methods=['GET', 'POST'])
def register():
    msg = ''
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM users WHERE username = %s', (username,))
        account = cursor.fetchone()

        if account:
            msg = 'Account already exists!'
        elif not re.match(r'[^@]+@[^@]+\.[^@]+', email):
            msg = 'Invalid email address!'
        elif not re.match(r'[A-Za-z0-9]+', username):
            msg = 'Username must contain only letters and numbers!'
        elif not username or not password or not email:
            msg = 'Please fill out the form!'
        else:
            cursor.execute(
                'INSERT INTO users (username, email, password) VALUES (%s, %s, %s)',
                (username, email, password)
            )
            mysql.connection.commit()
            msg = 'You have successfully registered!'
    return render_template('register.html', msg=msg)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ---------- DASHBOARD & PAGES ----------
def login_required(fn):
    from functools import wraps
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if 'loggedin' not in session:
            return redirect(url_for('login'))
        return fn(*args, **kwargs)
    return wrapper

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

@app.route('/syllabus')
@login_required
def syllabus():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('SELECT * FROM syllabus')
    rows = cursor.fetchall()
    return render_template('syllabus.html', syllabus_rows=rows)

@app.route('/subjects')
@login_required
def subjects():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('SELECT * FROM subjects')
    rows = cursor.fetchall()
    return render_template('subject.html', subjects=rows)

# ---------- FIXED ATTENDANCE ROUTES ----------
@app.route('/attendance', methods=['GET', 'POST'])
@login_required
def attendance():
    today_date = datetime.now().strftime('%Y-%m-%d')
    
    if request.method == 'POST':
        roll_no = request.form['roll_no']
        subject = request.form['subject']
        status = request.form['status']
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        # Get student name from students table
        cursor.execute("SELECT name FROM students WHERE roll_no = %s", (roll_no,))
        student = cursor.fetchone()
        student_name = student['name'] if student else "Unknown"
        
        # Insert attendance record
        query = """
        INSERT INTO attendance (roll_no, student_name, subject, status, created_date) 
        VALUES (%s, %s, %s, %s, %s)
        """
        cursor.execute(query, (roll_no, student_name, subject, status, today_date))
        mysql.connection.commit()
        cursor.close()
        
        flash(f'{status} marked successfully for {roll_no}!', 'success')
        return redirect(url_for('attendance'))
    
    # Get today's attendance stats
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("""
        SELECT status, COUNT(*) as count 
        FROM attendance 
        WHERE created_date = %s 
        GROUP BY status
    """, (today_date,))
    stats = cursor.fetchall()
    cursor.close()
    
    # Calculate stats
    present = next((stat['count'] for stat in stats if stat['status'] == 'Present'), 0)
    absent = next((stat['count'] for stat in stats if stat['status'] == 'Absent'), 0)
    late = next((stat['count'] for stat in stats if stat['status'] == 'Late'), 0)
    
    # Get total students (you can adjust this query based on your students table)
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute("SELECT COUNT(*) as total FROM students")
    total_students = cursor.fetchone()['total']
    cursor.close()
    
    return render_template('attendance.html', 
                         today_date=today_date,
                         present=present, absent=absent, late=late, 
                         total=total_students)

@app.route('/attendance/mark', methods=['POST'])
def mark_attendance():
    """AJAX endpoint for marking attendance"""
    data = request.get_json()
    roll_no = data['roll_no']
    subject = data['subject']
    status = data['status']
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    
    today_date = datetime.now().strftime('%Y-%m-%d')
    cursor.execute("SELECT name FROM students WHERE roll_no = %s", (roll_no,))
    student = cursor.fetchone()
    student_name = student['name'] if student else "Unknown"
    
    query = """
    INSERT INTO attendance (roll_no, student_name, subject, status, created_date) 
    VALUES (%s, %s, %s, %s, %s)
    """
    
    cursor.execute(query, (roll_no, student_name, subject, status, today_date))
    mysql.connection.commit()
    cursor.close()
    
    return {'status': 'success', 'message': f'{status} marked for {roll_no}'}

@app.route('/personal-details', methods=['GET', 'POST'])
@login_required
def personal_details():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

    if request.method == 'POST':
        full_name = request.form['full_name']
        phone = request.form['phone']
        department = request.form['department']

        cursor.execute(
            'UPDATE users SET full_name=%s, phone=%s, department=%s WHERE id=%s',
            (full_name, phone, department, session['id'])
        )
        mysql.connection.commit()

    cursor.execute('SELECT * FROM users WHERE id = %s', (session['id'],))
    user = cursor.fetchone()
    cursor.close()
    return render_template('personal_details.html', user=user)

if __name__ == '__main__':
    app.run(debug=True)

