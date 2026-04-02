# 🛂 Passport Automation System

A full-featured **Passport Application & Management System** built with **Flask + MySQL**.

---

## 📁 Project Structure

```
passport_system/
├── app.py                  ← Flask application (routes & logic)
├── schema.sql              ← MySQL database schema
├── setup_admin.py          ← Run once to create admin account
├── requirements.txt        ← Python dependencies
├── templates/
│   ├── base.html           ← Shared layout & navbar
│   ├── index.html          ← Landing page
│   ├── login.html          ← User login
│   ├── register.html       ← User registration
│   ├── admin_login.html    ← Admin login
│   ├── user_dashboard.html ← User's application list
│   ├── apply.html          ← New application form
│   ├── track.html          ← Public status tracker
│   ├── admin_dashboard.html← Admin overview & table
│   └── view_application.html← Admin: review & approve/reject
└── static/
    └── uploads/            ← Uploaded documents (auto-created)
```

---

## ⚙️ Setup Instructions

### 1. Install Python dependencies
```bash
pip install -r requirements.txt
```

> **Note:** `mysqlclient` requires MySQL development libraries.
> - Ubuntu/Debian: `sudo apt-get install libmysqlclient-dev`
> - macOS: `brew install mysql`
> - Windows: Install from https://www.lfd.uci.edu/~gohlke/pythonlibs/#mysqlclient

### 2. Create the MySQL database
Open MySQL and run:
```bash
mysql -u root -p < schema.sql
```
Or paste the contents of `schema.sql` into phpMyAdmin.

### 3. Generate Admin Password
```bash
python setup_admin.py
```
Copy the SQL output and run it in MySQL to create the admin account.

### 4. Configure MySQL in app.py
Edit these lines in `app.py`:
```python
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'YOUR_PASSWORD_HERE'
app.config['MYSQL_DB'] = 'passport_db'
```

### 5. Run the application
```bash
python app.py
```
Visit: **http://127.0.0.1:5000**

---

## 🔐 Login Credentials

### User
- Register at `/register` with any email

### Admin
- URL: `/admin/login`
- Username: `admin`
- Password: `admin123`

---

## ✨ Features

| Feature | Details |
|---|---|
| 🏠 Landing Page | Animated hero, passport card, steps |
| 👤 User Registration/Login | Hashed passwords with Werkzeug |
| 📝 New Application | Multi-field form with file upload |
| 📄 Document Upload | Photo, ID Proof, Birth Certificate |
| 📊 User Dashboard | View all own applications + status |
| 🔍 Status Tracker | Public tracker by Application ID |
| 🛡️ Admin Login | Separate admin authentication |
| 📋 Admin Dashboard | Stats, filter, search applications |
| ✅ Approve / Reject | Admin can set status + add remarks |
| 📁 Document Viewer | Admin can view uploaded files |

---

## 🎨 Design

- **Color Scheme:** Deep Navy + Gold (passport-themed)
- **Fonts:** Playfair Display (headings) + DM Sans (body)
- **Style:** Luxury government portal aesthetic
- **Animations:** Fade-up, floating card, marquee

---

## 🔒 Security

- Passwords hashed with `werkzeug.security`
- Session-based authentication (user vs admin roles)
- File type validation for uploads
- SQL injection prevention via parameterized queries
