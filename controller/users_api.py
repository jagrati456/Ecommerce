from flask import Blueprint, request, jsonify, session
from models.db import get_user_by_email, get_connection  # Ensure both are defined
from datetime import datetime, timedelta
# Blueprint for users-related APIs
users_api = Blueprint('users_api', __name__)
reports_api = Blueprint('reports_api', __name__)

# ---------------- LOGIN API ----------------
@users_api.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    user = get_user_by_email(email)

    # Check if user exists
    if not user:
        return jsonify({"status": "error", "message": "User not found"}), 404

    # Check if user is blocked
    if user['status'] == 'blocked':
        return jsonify({"status": "error", "message": "User is blocked"}), 403

    # Check if password matches
    if user['password'] == password:
        # ✅ Save to Flask session
        session['email'] = user['email']
        session['role'] = user['role']
        return jsonify({
            "status": "success",
            "email": user['email'],
            "role": user['role']
        }), 200

    # If password does not match
    return jsonify({ "error": "Invalid credentials" }), 401


# ---------------- LOGOUT API ----------------
@users_api.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({"status": "success", "message": "Logged out"}), 200


# ---------------- ADD USER API (Reports Table) ----------------
@users_api.route('/api/add-user', methods=['POST'])
def add_user():
    data = request.json
    name = data.get('name')
    user_type = data.get('user_type')
    region = data.get('region')
    sales = data.get('sales', 0)
    stock = data.get('stock', 0)
    due = data.get('due', 0)

    # Validation
    if not all([name, user_type, region]):
        return jsonify({"error": "Missing required fields"}), 400

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO reports (user_type, name, region, sales, stock, due) VALUES (%s, %s, %s, %s, %s, %s)",
            (user_type, name, region, sales, stock, due)
        )
        conn.commit()
        return jsonify({"message": "User added successfully"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()

@reports_api.route("/api/reports", methods=["GET"])
def get_reports():
    period = request.args.get("period")  # today, yesterday, this_week, last_week, this_month, last_month, custom
    region = request.args.get("region")
    start_date = request.args.get("start_date")
    end_date = request.args.get("end_date")

    query = "SELECT name, region, sales, stock as inventory, due, created_at FROM reports WHERE 1=1"
    params = []

    # 🔹 Handle date filters
    today = datetime.today().date()
    if period == "today":
        query += " AND DATE(created_at) = %s"
        params.append(today)
    elif period == "yesterday":
        query += " AND DATE(created_at) = %s"
        params.append(today - timedelta(days=1))
    elif period == "this_week":
        monday = today - timedelta(days=today.weekday())
        query += " AND DATE(created_at) >= %s"
        params.append(monday)
    elif period == "last_week":
        monday = today - timedelta(days=today.weekday()+7)
        sunday = monday + timedelta(days=6)
        query += " AND DATE(created_at) BETWEEN %s AND %s"
        params.extend([monday, sunday])
    elif period == "this_month":
        first_day = today.replace(day=1)
        query += " AND DATE(created_at) >= %s"
        params.append(first_day)
    elif period == "last_month":
        first_day = today.replace(day=1) - timedelta(days=1)
        last_month_first = first_day.replace(day=1)
        query += " AND DATE(created_at) BETWEEN %s AND %s"
        params.extend([last_month_first, first_day])
    elif period == "custom" and start_date and end_date:
        query += " AND DATE(created_at) BETWEEN %s AND %s"
        params.extend([start_date, end_date])

    # 🔹 Region filter
    if region and region != "Select Region":
        query += " AND region = %s"
        params.append(region)

    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()

    return jsonify(rows)