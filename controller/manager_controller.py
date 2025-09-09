from flask import Blueprint, request, jsonify
from models.db import get_connection
from models.manager_model import get_reports


manager_api = Blueprint('manager_api', __name__)

# ------------------ Reports Filter API ------------------
@manager_api.route('/api/reports', methods=['POST'])
def reports_api():
    data = request.json or {}
    date_filter = data.get('date_filter')
    user_type = data.get('user_type')
    region = data.get('region')
    custom_date = data.get('custom_date')

    reports = get_reports(date_filter, user_type, region, custom_date)  # ✅ use model function
    return jsonify(reports)


# ------------------ Update Finance (sales/stock/due) ------------------
@manager_api.route('/api/update-finance', methods=['POST'])
def update_finance():
    data = request.json
    record_id = data.get('id')
    sales = data.get('sales')
    stock = data.get('stock')
    due = data.get('due')

    if not all([record_id, sales, stock, due]):
        return jsonify({"error": "Missing fields"}), 400

    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE users_reports SET sales = %s, stock = %s, due = %s WHERE id = %s",
                (sales, stock, due, record_id)
            )
            conn.commit()
        conn.close()
        return jsonify({"message": "Updated successfully"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ------------------ Edit User Info (Name, Type, Region) ------------------
@manager_api.route('/api/edit-user', methods=['POST'])
def edit_user():
    data = request.json
    user_id = data.get('id')
    name = data.get('name')
    user_type = data.get('user_type')
    region = data.get('region')

    if not all([user_id, name, user_type, region]):
        return jsonify({'error': 'Missing required fields'}), 400

    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE users_reports SET name=%s, user_type=%s, region=%s WHERE id=%s",
                (name, user_type, region, user_id)
            )
            conn.commit()
        conn.close()
        return jsonify({'message': 'User updated successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ------------------ Analytics Data API (Sales & Region) ------------------
@manager_api.route('/api/analytics-data', methods=['GET'])
def get_analytics_data():
    try:
        conn = get_connection()
        with conn.cursor(dictionary=True) as cursor:
            # 1️⃣ Sales grouped by user_type
            cursor.execute("""
                SELECT user_type, SUM(sales) AS total_sales
                FROM users_reports
                GROUP BY user_type
            """)
            sales_data = cursor.fetchall()

            # 2️⃣ Region-wise user count
            cursor.execute("""
                SELECT region, COUNT(*) AS count
                FROM users_reports
                GROUP BY region
            """)
            region_data = cursor.fetchall()

        conn.close()
        return jsonify({
            "sales": sales_data,
            "region": region_data
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500