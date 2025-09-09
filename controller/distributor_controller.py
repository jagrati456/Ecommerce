from flask import Blueprint, request, jsonify
from models.distributor_model import (
    fetch_distributors,
    add_distributor,
    update_distributor,
    block_distributor,
)
from models.db import get_connection

distributor_api = Blueprint("distributor_api", __name__, url_prefix="/distributor")


@distributor_api.route("/api/retailers")
def get_retailers():
    filter_type = request.args.get("filter")
    conn = get_connection()
    try:
        with conn.cursor(dictionary=True) as cursor:
            query = "SELECT * FROM retailers WHERE 1"

            if filter_type == "this_month":
                query += " AND YEAR(date_created)=YEAR(CURDATE()) AND MONTH(date_created)=MONTH(CURDATE())"
            elif filter_type == "last_week":
                query += " AND YEARWEEK(date_created, 1) = YEARWEEK(CURDATE() - INTERVAL 1 WEEK, 1)"

            cursor.execute(query)
            data = cursor.fetchall()

        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()


@distributor_api.route("/api/chart-data")
def get_chart_data():
    filter_type = request.args.get("filter")
    conn = get_connection()
    try:
        with conn.cursor(dictionary=True) as cursor:
            query = """
                SELECT 
                    DATE(date_created) as date,
                    SUM(sale) as total_sales,
                    SUM(profit) as total_profit,
                    SUM(revenue) as total_revenue
                FROM retailers
                WHERE 1
            """

            if filter_type == "this_month":
                query += " AND YEAR(date_created)=YEAR(CURDATE()) AND MONTH(date_created)=MONTH(CURDATE())"
            elif filter_type == "last_week":
                query += " AND YEARWEEK(date_created, 1) = YEARWEEK(CURDATE() - INTERVAL 1 WEEK, 1)"
            elif filter_type == "today":
                query += " AND DATE(date_created)=CURDATE()"

            query += " GROUP BY DATE(date_created) ORDER BY date ASC"

            cursor.execute(query)
            data = cursor.fetchall()

        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()

@distributor_api.route("/add-user", methods=["POST"])
def add_user():
    data = request.json
    name = data.get("name")
    email = data.get("email")
    role = data.get("role")

    if not email or not role:
        return jsonify({"message": "Email and role are required"}), 400

    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO retailers (name, email, role, status, date_created) VALUES (%s,%s,%s,'active',NOW())",
                (name, email, role)
            )
            conn.commit()
        return jsonify({"message": "Distributor added successfully!"}), 201
    except Exception as e:
        return jsonify({"message": str(e)}), 500
    finally:
        conn.close()

@distributor_api.route("/edit-user", methods=["POST"])
def edit_user():
    data = request.json
    email = data.get("email")
    role = data.get("role")

    if not email or not role:
        return jsonify({"message": "Email and role are required"}), 400

    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE retailers SET role=%s WHERE email=%s",
                (role, email)
            )
            conn.commit()
        return jsonify({"message": "Distributor role updated!"}), 200
    except Exception as e:
        return jsonify({"message": str(e)}), 500
    finally:
        conn.close()
