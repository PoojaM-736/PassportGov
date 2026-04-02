"""
Run this script once to:
1. Generate the correct admin password hash
2. Print the SQL to insert the admin account

Usage: python setup_admin.py
"""
from werkzeug.security import generate_password_hash

password = "admin123"
hashed = generate_password_hash(password)

sql = f"""USE passport_db;
INSERT INTO admins (name, username, password) VALUES
('Super Admin', 'admin', '{hashed}')
ON DUPLICATE KEY UPDATE password='{hashed}';
"""

print("=" * 60)
print("Copy and run this SQL in your MySQL client:")
print("=" * 60)
print(sql)
print("=" * 60)
print(f"Admin Login → Username: admin | Password: {password}")
print("=" * 60)
