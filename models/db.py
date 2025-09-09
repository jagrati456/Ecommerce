# models/database.py

import mysql.connector

# Connect to DB
def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Jagrati@123",
        database="Recommendation_System"
    )

# At bottom of db.py
def get_connection():
    return connect_db()

# Login User (you already had this)
def get_user_by_email(email):
    con = connect_db()
    cur = con.cursor(dictionary=True)
    cur.execute("SELECT email, password, role, status FROM users WHERE email = %s", (email,))
    user = cur.fetchone()
    con.close()
    return user
  
# ✅ Fetch all users for Admin table
def get_all_users():
    con = connect_db()
    cur = con.cursor(dictionary=True)
    cur.execute("SELECT id, email AS name, role, 'active' AS status FROM users")
    users = cur.fetchall()
    con.close()
    return users

# ✅ Add new user (via AJAX)
def add_user(email, password, role):
    con = connect_db()
    cur = con.cursor()
    cur.execute("SELECT id FROM users WHERE email = %s", (email,))
    if cur.fetchone():
        con.close()
        raise Exception("User already exists")
    cur.execute("INSERT INTO users (email, password, role) VALUES (%s, %s, %s)", (email, password, role))
    con.commit()
    con.close()
    log_action(email, f"User with role '{role}' added")

# ✅ Block user (toggle status: assume soft delete)
def block_user(email):
    con = connect_db()
    cur = con.cursor()
    cur.execute("UPDATE users SET status = 'blocked' WHERE email = %s", (email,))
    con.commit()
    con.close()
    log_action(email, "User blocked")


# ✅ Edit user role
def edit_user_role(email, new_role):
    con = connect_db()
    cur = con.cursor()
    cur.execute("UPDATE users SET role = %s WHERE email = %s", (new_role, email))
    con.commit()
    con.close()
    log_action(email, f"Role updated to {new_role}")

# ✅ Add a system log
def log_action(user, action):
    con = connect_db()
    cur = con.cursor()
    cur.execute("INSERT INTO logs (user, action) VALUES (%s, %s)", (user, action))
    con.commit()
    con.close()

# ✅ Get recent logs
def get_logs():
    con = connect_db()
    cur = con.cursor(dictionary=True)
    cur.execute("SELECT timestamp, user, action FROM logs ORDER BY timestamp DESC LIMIT 10")
    logs = cur.fetchall()
    con.close()
    return logs

# ✅ Get role access matrix
def get_role_permissions():
    con = connect_db()
    cur = con.cursor(dictionary=True)
    cur.execute("SELECT role_name AS role, can_read, can_write, can_delete FROM roles_permissions")
    roles = cur.fetchall()
    con.close()
    return roles


def toggle_user_status(email):
    con = connect_db()
    cur = con.cursor(dictionary=True)

    # Get current status
    cur.execute("SELECT status FROM users WHERE email = %s", (email,))
    row = cur.fetchone()
    if not row:
        con.close()
        raise Exception("User not found")

    new_status = 'blocked' if row['status'] == 'active' else 'active'

    # Update status
    cur.execute("UPDATE users SET status = %s WHERE email = %s", (new_status, email))
    con.commit()
    con.close()

    log_action(email, f"Status changed to {new_status}")
    return new_status

def test_connection():
    try:
        conn = connect_db()
        if conn.is_connected():
            print("Database connection successful")
            return True
        return False
    except Exception as e:
        print("Database connection failed:", e)
        return False
    finally:
        if conn:
            conn.close()

# Call this somewhere during app startup to verify
test_connection()