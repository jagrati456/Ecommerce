import os
import mysql.connector
from datetime import datetime, timedelta
from flask import Flask, render_template, redirect, url_for, session, request, jsonify
from models.db import connect_db, get_user_by_email, get_all_users, add_user, edit_user_role, block_user, get_logs, get_role_permissions
from models.order_model import save_order  # Ensure this import matches your actual model path  
from flask import make_response
import traceback
from flask import Blueprint, session, redirect, url_for

# Controller Blueprints
from controller.users_api import users_api
from controller.admin_controller import admin_api
from controller.billing_controller import billing_bp
from controller.manager_controller import manager_api
from controller.retailer_controller import retailer_api
from controller.super_distributor_controller import super_distributor_api
from models.super_distributor_model import add_super_distributor
from models.db import get_connection
from controller.distributor_controller import distributor_api

# Create the Flask application
auth = Blueprint('auth', __name__)
app = Flask(__name__)
app.secret_key = 'supersecret123'  # Session security

# --- IMPORTANT: Match your actual MySQL schema name ---
# Your schema is 'recommendation_system' (lowercase), so keep it consistent.
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'Jagrati@123'
app.config['MYSQL_DB'] = 'recommendation_system'

# DB utilities
from models.db import (
    get_connection,
    get_user_by_email,
    connect_db,
    get_all_users,
    add_user,
    edit_user_role,
    block_user,
    get_logs,
    get_role_permissions
)

app.register_blueprint(users_api)
app.register_blueprint(admin_api)
app.register_blueprint(billing_bp)
app.register_blueprint(manager_api)
app.register_blueprint(retailer_api)
app.register_blueprint(super_distributor_api)
app.register_blueprint(distributor_api)
# Debug static asset check
print("Static folder path:", os.path.join(app.static_folder, 'scripts', 'main.js'))
print("Does file exist?", os.path.exists(os.path.join(app.static_folder, 'scripts', 'main.js')))

@auth.route("/logout")
def logout():
    # Clear session
    session.clear()
    # Redirect to login route
    return redirect(url_for("auth.login"))   # assumes you have an auth.login route

@app.after_request
def apply_cors(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type,Authorization"
    response.headers["Access-Control-Allow-Methods"] = "GET,POST,PUT,DELETE,OPTIONS"
    return response

# ------------------ ROUTES ------------------
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/homepage')
def homepage():
    return render_template('homepage.html')

@app.route('/accessories')
def accessories():
    return render_template('Product pages/Accessories/Accessories.html')

@app.route('/cameras')
def cameras():
    return render_template('Product pages/Cameras/Cameras.html')

@app.route('/earphones')
def earphones():
    return render_template('Product pages/Earphones/Earphones.html')

@app.route('/home-and-kitchen-appliances')
def home_and_kitchen_appliances():
    return render_template('Product pages/Home and Kitchen Appliances/Appliances.html')

@app.route('/laptops')
def laptops():
    return render_template('Product pages/Laptops/Laptops.html')

@app.route('/tv')
def tv():
    return render_template('Product pages/TV/TVs.html')

@app.route('/washing-machines')
def washing_machines():
    return render_template('Product pages/Washing Machines/Washing Machines.html')

@app.route('/billing')
def billing():
    return render_template('billing.html')

@app.route("/cart")
def cart():
    return render_template("cart.html")


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('index'))

@app.route('/dashboard/<role>')
def dashboard(role):
    if role.lower() == "customer":
        session['user'] = 'customer'
        return render_template('homepage.html')
    elif role.lower() == "admin":
        return render_template('admin.html')
    elif role.lower() == "distributor":
        return render_template('distributor.html')
    elif role.lower() == "super-distributor":
        return render_template('super_distributor.html')
    elif role.lower() == "manager":
        return render_template('manager.html')
    elif role.lower() == "retailer":
        try:
            con = connect_db()
            cur = con.cursor(dictionary=True)

               # --- Summary ---
            cur.execute("SELECT COUNT(*) AS total FROM retailers")
            total = cur.fetchone().get("total", 0)

            cur.execute("SELECT COUNT(*) AS active FROM retailers WHERE status='active'")
            active = cur.fetchone().get("active", 0)

            cur.execute("SELECT COUNT(*) AS inactive FROM retailers WHERE status='inactive'")
            inactive = cur.fetchone().get("inactive", 0)

            cur.execute("SELECT IFNULL(SUM(sale), 0) AS total_sales FROM retailers")
            sales = cur.fetchone().get("total_sales", 0)

            summary = {"total": total, "active": active, "inactive": inactive, "sales": sales}

            summary = {
                "total": total,
                "active": active,
                "inactive": inactive,
                "sales": sales
            }

             # --- Reports ---
            cur.execute("""
                SELECT id, name, sale, profit, revenue, status, region, inventory, due, date_created
                FROM retailers
                ORDER BY date_created DESC
            """)
            reports = cur.fetchall()

            # --- Customers per Region ---
            cur.execute("SELECT region, COUNT(*) AS count FROM customers_retailer GROUP BY region")
            region_rows = cur.fetchall()
            region_data = {row["region"]: row["count"] for row in region_rows}

            con.close()

            return render_template(
                'retailer.html',
                summary=summary,
                reports=reports,
                region_data=region_data
            )
        except Exception as e:
            print("❌ Error loading retailer dashboard:", e)
            return f"Error loading retailer dashboard: {e}", 500

    # If role is not handled above
    role_map = {
        "admin": "admin",
        "distributor": "distributor",
        "super-distributor": "super-distributor",
        "manager": "manager",
        "customer": "customer",
        "retailer": "retailer"
    }
    role_file = role_map.get(role.lower())
    if role_file:
        return render_template(f'{role_file}.html')
    return "Dashboard Not Found", 404

# ------------------ ADMIN API ------------------

# Users list — use connect_db() directly to guarantee same DB as inserts
@app.route('/admin/users/json')
def get_users_json():
    con = connect_db()
    cur = con.cursor(dictionary=True)
    cur.execute("SELECT id, name, email, role, status FROM users ORDER BY id DESC")
    users = cur.fetchall()
    con.close()
    return jsonify(users)

# Edit user role
@app.route('/admin/edit-user', methods=['POST'])
def edit_user():
    data = request.json or {}
    email = data.get('email')
    new_role = data.get('role')
    if not email or not new_role:
        return jsonify({'status': 'error', 'message': 'Email and role are required'}), 400

    con = connect_db()
    cur = con.cursor()
    cur.execute("UPDATE users SET role = %s WHERE email = %s", (new_role, email))
    con.commit()
    # Log
    cur.execute(
        "INSERT INTO logs (user, action) VALUES (%s, %s)",
        ("admin@example.com", f"Changed role for {email} to {new_role}")
    )
    con.commit()
    con.close()

    return jsonify({'status': 'updated'})

# Block user (explicit)
@app.route('/admin/block-user', methods=['POST'])
def block_user_route():
    data = request.json or {}
    email = data.get('email')
    if not email:
        return jsonify({'status': 'error', 'message': 'Email is required'}), 400

    con = connect_db()
    cur = con.cursor()
    cur.execute("UPDATE users SET status = 'blocked' WHERE email = %s", (email,))
    con.commit()
    # Log
    cur.execute(
        "INSERT INTO logs (user, action) VALUES (%s, %s)",
        ("admin@example.com", f"Blocked user {email}")
    )
    con.commit()
    con.close()

    return jsonify({'status': 'blocked'})

# Toggle user active/blocked
@app.route('/admin/toggle-user', methods=['POST'])
def toggle_user_status():
    data = request.get_json() or {}
    email = data.get("email")
    if not email:
        return jsonify({'status': 'error', 'message': 'Email is required'}), 400

    con = connect_db()
    cur = con.cursor(dictionary=True)
    cur.execute("SELECT status FROM users WHERE email = %s", (email,))
    user = cur.fetchone()
    if not user:
        con.close()
        return jsonify({"status": "error", "message": "User not found"}), 404

    new_status = "blocked" if user["status"] == "active" else "active"
    cur.execute("UPDATE users SET status = %s WHERE email = %s", (new_status, email))
    con.commit()

    # Log
    cur.execute(
        "INSERT INTO logs (user, action) VALUES (%s, %s)",
        ("admin@example.com", f"Toggled {email} status to {new_status}")
    )
    con.commit()
    con.close()

    return jsonify({"status": "success", "new_status": new_status})

# Users table view (optional page)
@app.route('/admin/users')
def admin_users_view():
    return render_template("users_list.html")

# Logs endpoint for System Logs section
@app.route('/admin/logs/json')
def fetch_logs_route():
    con = connect_db()
    cur = con.cursor(dictionary=True)
    cur.execute("""
        SELECT DATE_FORMAT(timestamp, '%Y-%m-%d %H:%i:%s') AS timestamp, user, action
        FROM logs
        ORDER BY timestamp DESC
        LIMIT 20
    """)
    logs = cur.fetchall()
    con.close()
    return jsonify(logs)

@app.route('/admin/roles')
def fetch_roles_route():
    return jsonify(get_role_permissions())

@app.route('/retailer/add-user', methods=['POST'])
def add_user():
    data = request.json
    # your logic here
    return jsonify({"message": "User added successfully"}), 201

# Debug: confirm which DB is in use + quick user count
@app.route('/admin/debug/db')
def debug_db():
    con = connect_db()
    cur = con.cursor()
    cur.execute("SELECT DATABASE()")
    current_db = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM users")
    cnt = cur.fetchone()[0]
    con.close()
    return jsonify({"database": current_db, "users_count": cnt})

# ------------------ BILLING / ORDERS ------------------
@app.route('/api/place-order', methods=['POST'])
def place_order():
    data = request.json
    customer = data.get('customer', {})
    items = data.get('items', [])
    total = data.get('total', 0)
    method = data.get('paymentMethod', 'N/A')

    try:
        con = get_connection()
        cur = con.cursor()

        # Insert customer
        cur.execute("""
            INSERT INTO customers (name, phone, pincode, city, state, address)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            customer['name'], customer['phone'],
            customer['pincode'], customer['city'],
            customer['state'], customer['address']
        ))
        customer_id = cur.lastrowid

        # Insert order
        cur.execute("""
            INSERT INTO orders (customer_id, total_amount, payment_method)
            VALUES (%s, %s, %s)
        """, (customer_id, total, method))
        order_id = cur.lastrowid

        # Insert order items
        for item in items:
            cur.execute("""
                INSERT INTO order_items (order_id, name, quantity, price, protect_fee)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                order_id, item['name'], item['quantity'],
                item['price'], item.get('protectFee', 0)
            ))

        con.commit()
        return jsonify({"status": "success", "order_id": order_id})

    except Exception as e:
        print("❌ Error saving order:", e)
        return jsonify({"status": "error", "message": str(e)}), 500
    

# ======================================================
# =============== DISTRIBUTOR ROUTES ==================
# ======================================================
def apply_date_filter(query_base, filter_type, params):
    today = datetime.today().date()
    if filter_type == "today":
        query_base += " WHERE DATE(updated_at) = %s"
        params.append(today)
    elif filter_type == "yesterday":
        query_base += " WHERE DATE(updated_at) = %s"
        params.append(today - timedelta(days=1))
    elif filter_type == "this_week":
        start = today - timedelta(days=today.weekday())
        query_base += " WHERE DATE(updated_at) >= %s"
        params.append(start)
    elif filter_type == "last_week":
        start = today - timedelta(days=today.weekday() + 7)
        end = start + timedelta(days=6)
        query_base += " WHERE DATE(updated_at) BETWEEN %s AND %s"
        params.extend([start, end])
    elif filter_type == "this_month":
        start = today.replace(day=1)
        query_base += " WHERE DATE(updated_at) >= %s"
        params.append(start)
    elif filter_type == "last_month":
        first_this_month = today.replace(day=1)
        last_month_end = first_this_month - timedelta(days=1)
        last_month_start = last_month_end.replace(day=1)
        query_base += " WHERE DATE(updated_at) BETWEEN %s AND %s"
        params.extend([last_month_start, last_month_end])
    elif filter_type == "custom":
        pass
    return query_base, params



    
@app.route('/admin/add-user', methods=['POST'])
def add_user_route():
    data = request.json or {}
    name = (data.get('name') or "").strip()
    email = (data.get('email') or "").strip().lower()
    role = (data.get('role') or "").strip()
    password = (data.get('password') or "default123").strip()

    if not email or not role:
        return jsonify({'status': 'error', 'message': 'Email and role are required'}), 400

    try:
        current_user = session.get('user_email', 'unknown@example.com')  # Now gets real email
        con = connect_db()
        cur = con.cursor()

        cur.execute("""
            INSERT INTO users (name, email, password, role)
            VALUES (%s, %s, %s, %s)
        """, (name, email, password, role))
        con.commit()

        # Log the action
        cur.execute(
            "INSERT INTO logs (user, action, timestamp) VALUES (%s, %s, NOW())",
            (current_user, f"Added user {email} with role {role}")
        )
        con.commit()
        con.close()

        return jsonify({'status': 'success'})

    except mysql.connector.IntegrityError:
        return jsonify({'status': 'error', 'message': 'Email already exists'}), 409
    except Exception as e:
        print("❌ Error adding user:", traceback.format_exc())
        try:
            con.rollback()
        except:
            pass
        try:
            con.close()
        except:
            pass
        return jsonify({'status': 'error', 'message': str(e)}), 500
    
@app.route("/api/regions")
def get_regions():
    try:
        con = connect_db()
        cur = con.cursor(dictionary=True)
        cur.execute("SELECT DISTINCT region FROM retailers ORDER BY region")
        regions = [row['region'] for row in cur.fetchall()]
        con.close()
        return jsonify({"regions": regions})
    except Exception as e:
        return jsonify({"error": str(e)}), 500    


@app.route("/api/reports")
def api_reports():
    region = request.args.get("region", "")
    customer = request.args.get("customer", "")
    filter_type = request.args.get("filter", "today")
    custom_date = request.args.get("custom_date", "")

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Base query from retailers
    query = """
        SELECT 
            name,
            region,
            sale AS sales,
            inventory,
            due,
            date_created
        FROM retailers
        WHERE 1=1
    """
    params = []

    # Region filter
    if region:
        query += " AND region = %s"
        params.append(region)

    # Customer filter
    if customer:
        query += " AND name = %s"
        params.append(customer)

    # Date filters
    if filter_type == "today":
        query += " AND DATE(date_created) = CURDATE()"
    elif filter_type == "yesterday":
        query += " AND DATE(date_created) = CURDATE() - INTERVAL 1 DAY"
    elif filter_type == "this_week":
        query += " AND YEARWEEK(date_created, 1) = YEARWEEK(CURDATE(), 1)"
    elif filter_type == "last_week":
        query += " AND YEARWEEK(date_created, 1) = YEARWEEK(CURDATE(), 1) - 1"
    elif filter_type == "this_month":
        query += " AND MONTH(date_created) = MONTH(CURDATE()) AND YEAR(date_created) = YEAR(CURDATE())"
    elif filter_type == "last_month":
        query += " AND MONTH(date_created) = MONTH(CURDATE() - INTERVAL 1 MONTH) AND YEAR(date_created) = YEAR(CURDATE() - INTERVAL 1 MONTH)"
    elif filter_type == "custom" and custom_date:
        query += " AND DATE(date_created) = %s"
        params.append(custom_date)

    cursor.execute(query, params)
    results = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify(results)

@app.route("/super-distributor/api/distributors/add", methods=["POST"])
def add_super_distributor_route():
    data = request.json
    try:
        add_super_distributor(
            data["name"],
            data["region"],
            data["sales"],
            data["stock"],
            data["due"]
        )
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/super-distributor/add-user', methods=['POST'])
def add_super_distributor_user():
    data = request.json or {}
    name = (data.get('name') or "").strip()
    email = (data.get('email') or "").strip().lower()
    role = (data.get('role') or "").strip()
    password = (data.get('password') or "default123").strip()

    if not email or not role:
        return jsonify({'status': 'error', 'message': 'Email and role are required'}), 400

    try:
        current_user = session.get('user_email', 'superdist@example.com')
        con = connect_db()
        cur = con.cursor()

        # Insert into users table
        cur.execute("""
            INSERT INTO users (name, email, password, role)
            VALUES (%s, %s, %s, %s)
        """, (name, email, password, role))
        con.commit()

        # Log action
        cur.execute(
            "INSERT INTO logs (user, action, timestamp) VALUES (%s, %s, NOW())",
            (current_user, f"Super Distributor added user {email} with role {role}")
        )
        con.commit()
        con.close()

        return jsonify({'status': 'success'})

    except mysql.connector.IntegrityError:
        return jsonify({'status': 'error', 'message': 'Email already exists'}), 409
    except Exception as e:
        print("❌ Error adding user (super-distributor):", traceback.format_exc())
        try:
            con.rollback()
        except:
            pass
        try:
            con.close()
        except:
            pass
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/super-distributor/edit-user', methods=['POST'])
def retailer_edit_user():
    data = request.json or {}
    email = data.get('email')
    new_role = data.get('role')
    status = data.get('status')

    if not email:
        return jsonify({'status': 'error', 'message': 'Email is required'}), 400

    try:
        con = connect_db()
        cur = con.cursor()

        # Update role and/or status if provided
        if new_role and status:
            cur.execute("UPDATE users SET role=%s, status=%s WHERE email=%s", (new_role, status, email))
        elif new_role:
            cur.execute("UPDATE users SET role=%s WHERE email=%s", (new_role, email))
        elif status:
            cur.execute("UPDATE users SET status=%s WHERE email=%s", (status, email))
        else:
            return jsonify({'status': 'error', 'message': 'Nothing to update'}), 400

        con.commit()

        # Log action
        cur.execute(
            "INSERT INTO logs (user, action, timestamp) VALUES (%s, %s, NOW())",
            ("superdist@example.com", f"Updated user {email} (role={new_role}, status={status})")
        )
        con.commit()
        con.close()

        return jsonify({'status': 'success'})

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/distributor/add-user', methods=['POST'])
def add_distributor_user():
    data = request.json or {}
    name = (data.get('name') or "").strip()
    email = (data.get('email') or "").strip().lower()
    role = (data.get('role') or "").strip()
    password = (data.get('password') or "default123").strip()

    if not email or not role:
        return jsonify({'status': 'error', 'message': 'Email and role are required'}), 400

    try:
        current_user = session.get('user_email', 'distributor@example.com')
        con = connect_db()
        cur = con.cursor()

        # Insert into users table
        cur.execute("""
            INSERT INTO users (name, email, password, role)
            VALUES (%s, %s, %s, %s)
        """, (name, email, password, role))
        con.commit()

        # Log action
        cur.execute(
            "INSERT INTO logs (user, action, timestamp) VALUES (%s, %s, NOW())",
            (current_user, f"Distributor added user {email} with role {role}")
        )
        con.commit()
        con.close()

        return jsonify({'status': 'success'})

    except mysql.connector.IntegrityError:
        return jsonify({'status': 'error', 'message': 'Email already exists'}), 409
    except Exception as e:
        print("❌ Error adding user (super-distributor):", traceback.format_exc())
        try:
            con.rollback()
        except:
            pass
        try:
            con.close()
        except:
            pass
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/distributor/edit-user', methods=['POST'])
def distributor_edit_user():
    data = request.json or {}
    email = data.get('email')
    new_role = data.get('role')
    status = data.get('status')

    if not email:
        return jsonify({'status': 'error', 'message': 'Email is required'}), 400

    try:
        con = connect_db()
        cur = con.cursor()

        # Update role and/or status if provided
        if new_role and status:
            cur.execute("UPDATE users SET role=%s, status=%s WHERE email=%s", (new_role, status, email))
        elif new_role:
            cur.execute("UPDATE users SET role=%s WHERE email=%s", (new_role, email))
        elif status:
            cur.execute("UPDATE users SET status=%s WHERE email=%s", (status, email))
        else:
            return jsonify({'status': 'error', 'message': 'Nothing to update'}), 400

        con.commit()

        # Log action
        cur.execute(
            "INSERT INTO logs (user, action, timestamp) VALUES (%s, %s, NOW())",
            ("distributor@example.com", f"Updated user {email} (role={new_role}, status={status})")
        )
        con.commit()
        con.close()

        return jsonify({'status': 'success'})

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/manager/add-user', methods=['POST'])
def add_manager_user():
    data = request.json or {}
    name = (data.get('name') or "").strip()
    email = (data.get('email') or "").strip().lower()
    role = (data.get('role') or "").strip()
    password = (data.get('password') or "default123").strip()

    if not email or not role:
        return jsonify({'status': 'error', 'message': 'Email and role are required'}), 400

    try:
        current_user = session.get('user_email', 'manager@example.com')
        con = connect_db()
        cur = con.cursor()

        # Insert into users table
        cur.execute("""
            INSERT INTO users (name, email, password, role)
            VALUES (%s, %s, %s, %s)
        """, (name, email, password, role))
        con.commit()

        # Log action
        cur.execute(
            "INSERT INTO logs (user, action, timestamp) VALUES (%s, %s, NOW())",
            (current_user, f"Distributor added user {email} with role {role}")
        )
        con.commit()
        con.close()

        return jsonify({'status': 'success'})

    except mysql.connector.IntegrityError:
        return jsonify({'status': 'error', 'message': 'Email already exists'}), 409
    except Exception as e:
        print("❌ Error adding user (super-distributor):", traceback.format_exc())
        try:
            con.rollback()
        except:
            pass
        try:
            con.close()
        except:
            pass
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/manager/edit-user', methods=['POST'])
def manager_edit_user():
    data = request.json or {}
    email = data.get('email')
    new_role = data.get('role')
    status = data.get('status')

    if not email:
        return jsonify({'status': 'error', 'message': 'Email is required'}), 400

    try:
        con = connect_db()
        cur = con.cursor()

        # Update role and/or status if provided
        if new_role and status:
            cur.execute("UPDATE users SET role=%s, status=%s WHERE email=%s", (new_role, status, email))
        elif new_role:
            cur.execute("UPDATE users SET role=%s WHERE email=%s", (new_role, email))
        elif status:
            cur.execute("UPDATE users SET status=%s WHERE email=%s", (status, email))
        else:
            return jsonify({'status': 'error', 'message': 'Nothing to update'}), 400

        con.commit()

        # Log action
        cur.execute(
            "INSERT INTO logs (user, action, timestamp) VALUES (%s, %s, NOW())",
            ("manager@example.com", f"Updated user {email} (role={new_role}, status={status})")
        )
        con.commit()
        con.close()

        return jsonify({'status': 'success'})

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500
    
@app.route('/login')
def login():
    return render_template('login.html')



# ------------------ START APP ------------------
if __name__ == "__main__":
    app.run(debug=True)
