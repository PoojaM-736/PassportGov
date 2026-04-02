from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_mysqldb import MySQL
import MySQLdb.cursors
import os
import re
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
import uuid

app = Flask(__name__)
app.secret_key = 'passport_secret_key_2024'

# MySQL Configuration – XAMPP Windows Default
app.config['MYSQL_HOST'] = '127.0.0.1'  # Use IP instead of 'localhost' to avoid socket error
app.config['MYSQL_PORT'] = 3306
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''       # XAMPP default = empty password
app.config['MYSQL_DB'] = 'passport_db'
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'

# File Upload Config
UPLOAD_FOLDER = os.path.join('static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB max

mysql = MySQL(app)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_file(file, prefix='doc'):
    if file and allowed_file(file.filename):
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{prefix}_{uuid.uuid4().hex[:8]}.{ext}"
        path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        file.save(path)
        return filename
    return None

# ─── HOME ───────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

# ─── USER AUTH ───────────────────────────────────────────────────────────────
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name     = request.form['name'].strip()
        email    = request.form['email'].strip()
        phone    = request.form['phone'].strip()
        password = request.form['password']

        cur = mysql.connection.cursor()
        cur.execute("SELECT id FROM users WHERE email = %s", (email,))
        if cur.fetchone():
            flash('Email already registered.', 'danger')
            return redirect(url_for('register'))

        hashed = generate_password_hash(password)
        cur.execute("INSERT INTO users (name, email, phone, password) VALUES (%s,%s,%s,%s)",
                    (name, email, phone, hashed))
        mysql.connection.commit()
        cur.close()
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('user_login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def user_login():
    if request.method == 'POST':
        email    = request.form['email'].strip()
        password = request.form['password']
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
        cur.close()
        if user and check_password_hash(user['password'], password):
            session['user_id']   = user['id']
            session['user_name'] = user['name']
            session['role']      = 'user'
            flash(f"Welcome back, {user['name']}!", 'success')
            return redirect(url_for('user_dashboard'))
        flash('Invalid credentials.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('index'))

# ─── USER DASHBOARD ──────────────────────────────────────────────────────────
@app.route('/dashboard')
def user_dashboard():
    if 'user_id' not in session or session.get('role') != 'user':
        return redirect(url_for('user_login'))
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM applications WHERE user_id = %s ORDER BY created_at DESC",
                (session['user_id'],))
    apps = cur.fetchall()
    cur.close()
    return render_template('user_dashboard.html', applications=apps)

# ─── NEW APPLICATION ─────────────────────────────────────────────────────────
@app.route('/apply', methods=['GET', 'POST'])
def apply():
    if 'user_id' not in session or session.get('role') != 'user':
        return redirect(url_for('user_login'))

    if request.method == 'POST':
        full_name   = request.form['full_name'].strip()
        dob         = request.form['dob']
        gender      = request.form['gender']
        nationality = request.form['nationality'].strip()
        address     = request.form['address'].strip()
        passport_type = request.form['passport_type']
        emergency_contact = request.form['emergency_contact'].strip()

        # File uploads
        photo    = save_file(request.files.get('photo'),    'photo')
        id_proof = save_file(request.files.get('id_proof'), 'id')
        dob_cert = save_file(request.files.get('dob_cert'), 'dob')

        app_id = f"PAS{uuid.uuid4().hex[:8].upper()}"

        cur = mysql.connection.cursor()
        cur.execute("""INSERT INTO applications
            (app_id, user_id, full_name, dob, gender, nationality, address,
             passport_type, emergency_contact, photo, id_proof, dob_cert, status)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'Pending')""",
            (app_id, session['user_id'], full_name, dob, gender, nationality,
             address, passport_type, emergency_contact, photo, id_proof, dob_cert))
        mysql.connection.commit()
        cur.close()
        flash(f'Application submitted! Your ID: {app_id}', 'success')
        return redirect(url_for('user_dashboard'))
    return render_template('apply.html')

# ─── TRACK STATUS ─────────────────────────────────────────────────────────────
@app.route('/track', methods=['GET', 'POST'])
def track():
    result = None
    if request.method == 'POST':
        app_id = request.form['app_id'].strip().upper()
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM applications WHERE app_id = %s", (app_id,))
        result = cur.fetchone()
        cur.close()
        if not result:
            flash('Application ID not found.', 'danger')
    return render_template('track.html', result=result)

# ─── ADMIN AUTH ───────────────────────────────────────────────────────────────
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM admins WHERE username = %s", (username,))
        admin = cur.fetchone()
        cur.close()
        if admin and check_password_hash(admin['password'], password):
            session['admin_id']   = admin['id']
            session['admin_name'] = admin['name']
            session['role']       = 'admin'
            return redirect(url_for('admin_dashboard'))
        flash('Invalid admin credentials.', 'danger')
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('admin_login'))

# ─── ADMIN DASHBOARD ─────────────────────────────────────────────────────────
@app.route('/admin/dashboard')
def admin_dashboard():
    if session.get('role') != 'admin':
        return redirect(url_for('admin_login'))
    cur = mysql.connection.cursor()
    cur.execute("SELECT COUNT(*) as total FROM applications")
    total = cur.fetchone()['total']
    cur.execute("SELECT COUNT(*) as cnt FROM applications WHERE status='Pending'")
    pending = cur.fetchone()['cnt']
    cur.execute("SELECT COUNT(*) as cnt FROM applications WHERE status='Approved'")
    approved = cur.fetchone()['cnt']
    cur.execute("SELECT COUNT(*) as cnt FROM applications WHERE status='Rejected'")
    rejected = cur.fetchone()['cnt']
    cur.execute("""SELECT a.*, u.name as uname, u.email FROM applications a
                   JOIN users u ON a.user_id=u.id ORDER BY a.created_at DESC""")
    applications = cur.fetchall()
    cur.close()
    return render_template('admin_dashboard.html',
                           total=total, pending=pending,
                           approved=approved, rejected=rejected,
                           applications=applications)

# ─── ADMIN: VIEW APPLICATION ──────────────────────────────────────────────────
@app.route('/admin/application/<int:aid>')
def view_application(aid):
    if session.get('role') != 'admin':
        return redirect(url_for('admin_login'))
    cur = mysql.connection.cursor()
    cur.execute("""SELECT a.*, u.name as uname, u.email, u.phone
                   FROM applications a JOIN users u ON a.user_id=u.id
                   WHERE a.id=%s""", (aid,))
    appl = cur.fetchone()
    cur.close()
    if not appl:
        flash('Application not found.', 'danger')
        return redirect(url_for('admin_dashboard'))
    return render_template('view_application.html', appl=appl)

# ─── ADMIN: UPDATE STATUS ─────────────────────────────────────────────────────
@app.route('/admin/update_status/<int:aid>', methods=['POST'])
def update_status(aid):
    if session.get('role') != 'admin':
        return redirect(url_for('admin_login'))
    status  = request.form['status']
    remarks = request.form.get('remarks', '').strip()
    cur = mysql.connection.cursor()
    cur.execute("UPDATE applications SET status=%s, remarks=%s, updated_at=NOW() WHERE id=%s",
                (status, remarks, aid))
    mysql.connection.commit()
    cur.close()
    flash(f'Application status updated to {status}.', 'success')
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    app.run(debug=True)