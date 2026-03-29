from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_mysqldb import MySQL
import MySQLdb.cursors
import os
from werkzeug.utils import secure_filename
import uuid

app = Flask(__name__)

# Secret key for session management
app.secret_key = 'your_secret_key_here'

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'
app.config['MYSQL_DB'] = 'cloudedusolve'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx'}

mysql = MySQL(app)

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ==================== ROUTES ====================

@app.route('/')
def index():
    if 'loggedin' in session:
        if session['user_type'] == 'student':
            return redirect(url_for('student_dashboard'))
        else:
            return redirect(url_for('teacher_dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    msg = ''
    if request.method == 'POST':
        user_type = request.form['user_type']
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        phone = request.form['phone']
        branch = request.form['branch']
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        if user_type == 'teacher':
            subject = request.form['subject']
            cursor.execute('SELECT * FROM teachers WHERE email = %s', (email,))
            account = cursor.fetchone()
            if account:
                msg = 'Account already exists!'
            else:
                cursor.execute('INSERT INTO teachers (name, email, password, phone, branch, subject) VALUES (%s, %s, %s, %s, %s, %s)',
                              (name, email, password, phone, branch, subject))
                mysql.connection.commit()
                msg = 'Teacher registration successful! Please login.'
        else:
            cursor.execute('SELECT * FROM students WHERE email = %s', (email,))
            account = cursor.fetchone()
            if account:
                msg = 'Account already exists!'
            else:
                cursor.execute('INSERT INTO students (name, email, password, phone, branch) VALUES (%s, %s, %s, %s, %s)',
                              (name, email, password, phone, branch))
                mysql.connection.commit()
                msg = 'Student registration successful! Please login.'
        
        cursor.close()
    
    return render_template('register.html', msg=msg)

@app.route('/login', methods=['GET', 'POST'])
def login():
    msg = ''
    if request.method == 'POST':
        user_type = request.form['user_type']
        email = request.form['email']
        password = request.form['password']
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        
        if user_type == 'student':
            cursor.execute('SELECT * FROM students WHERE email = %s AND password = %s', (email, password))
            account = cursor.fetchone()
            if account:
                session['loggedin'] = True
                session['id'] = account['id']
                session['name'] = account['name']
                session['email'] = account['email']
                session['user_type'] = 'student'
                session['branch'] = account['branch']
                return redirect(url_for('student_dashboard'))
            else:
                msg = 'Invalid email or password!'
        else:
            cursor.execute('SELECT * FROM teachers WHERE email = %s AND password = %s', (email, password))
            account = cursor.fetchone()
            if account:
                session['loggedin'] = True
                session['id'] = account['id']
                session['name'] = account['name']
                session['email'] = account['email']
                session['user_type'] = 'teacher'
                session['subject'] = account['subject']
                session['branch'] = account['branch']
                return redirect(url_for('teacher_dashboard'))
            else:
                msg = 'Invalid email or password!'
        
        cursor.close()
    
    return render_template('login.html', msg=msg)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# ==================== STUDENT ROUTES ====================

@app.route('/student/dashboard')
def student_dashboard():
    if 'loggedin' not in session or session['user_type'] != 'student':
        return redirect(url_for('login'))
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('SELECT * FROM teachers GROUP BY subject')
    subjects = cursor.fetchall()
    cursor.close()
    
    return render_template('student_dashboard.html', subjects=subjects)

@app.route('/student/submit_doubt', methods=['POST'])
def submit_doubt():
    if 'loggedin' not in session or session['user_type'] != 'student':
        return redirect(url_for('login'))
    
    subject = request.form['subject']
    description = request.form['description']
    
    # Handle file upload
    file_path = None
    if 'file' in request.files:
        file = request.files['file']
        if file and allowed_file(file.filename):
            filename = secure_filename(str(uuid.uuid4()) + '_' + file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            file_path = filename
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('INSERT INTO doubts (student_id, student_name, subject, description, file_path, branch) VALUES (%s, %s, %s, %s, %s, %s)',
                  (session['id'], session['name'], subject, description, file_path, session['branch']))
    mysql.connection.commit()
    cursor.close()
    
    flash('Doubt submitted successfully!')
    return redirect(url_for('student_my_doubts'))

@app.route('/student/my_doubts')
def student_my_doubts():
    if 'loggedin' not in session or session['user_type'] != 'student':
        return redirect(url_for('login'))
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('''SELECT d.*, 
                     (SELECT COUNT(*) FROM responses WHERE doubt_id = d.id) as response_count 
                     FROM doubts d 
                     WHERE d.student_id = %s 
                     ORDER BY d.created_at DESC''', (session['id'],))
    doubts = cursor.fetchall()
    
    # Get responses for each doubt
    for doubt in doubts:
        cursor.execute('SELECT * FROM responses WHERE doubt_id = %s ORDER BY created_at ASC', (doubt['id'],))
        doubt['responses'] = cursor.fetchall()
    
    cursor.close()
    return render_template('student_my_doubts.html', doubts=doubts)

# ==================== TEACHER ROUTES ====================

@app.route('/teacher/dashboard')
def teacher_dashboard():
    if 'loggedin' not in session or session['user_type'] != 'teacher':
        return redirect(url_for('login'))
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('''SELECT d.*, 
                     (SELECT COUNT(*) FROM responses WHERE doubt_id = d.id) as response_count 
                     FROM doubts d 
                     WHERE d.subject = %s 
                     ORDER BY d.created_at DESC''', (session['subject'],))
    doubts = cursor.fetchall()
    
    # Get responses for each doubt
    for doubt in doubts:
        cursor.execute('SELECT * FROM responses WHERE doubt_id = %s ORDER BY created_at ASC', (doubt['id'],))
        doubt['responses'] = cursor.fetchall()
    
    cursor.close()
    return render_template('teacher_dashboard.html', doubts=doubts)

@app.route('/teacher/respond/<int:doubt_id>', methods=['POST'])
def teacher_respond(doubt_id):
    if 'loggedin' not in session or session['user_type'] != 'teacher':
        return redirect(url_for('login'))
    
    description = request.form['description']
    
    # Handle file upload
    file_path = None
    if 'file' in request.files:
        file = request.files['file']
        if file and allowed_file(file.filename):
            filename = secure_filename(str(uuid.uuid4()) + '_' + file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            file_path = filename
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('INSERT INTO responses (doubt_id, teacher_id, teacher_name, description, file_path) VALUES (%s, %s, %s, %s, %s)',
                  (doubt_id, session['id'], session['name'], description, file_path))
    mysql.connection.commit()
    cursor.close()
    
    flash('Response submitted successfully!')
    return redirect(url_for('teacher_dashboard'))

@app.route('/teacher/my_responses')
def teacher_my_responses():
    if 'loggedin' not in session or session['user_type'] != 'teacher':
        return redirect(url_for('login'))
    
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('''SELECT r.*, d.subject, d.description as doubt_description 
                     FROM responses r 
                     JOIN doubts d ON r.doubt_id = d.id 
                     WHERE r.teacher_id = %s 
                     ORDER BY r.created_at DESC''', (session['id'],))
    responses = cursor.fetchall()
    cursor.close()
    
    return render_template('teacher_responses.html', responses=responses)

if __name__ == '__main__':
    app.run(debug=True)
