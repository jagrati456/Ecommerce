from flask import Blueprint, request, jsonify, render_template
from models.db import get_connection
from datetime import datetime, timedelta, date
 
super_distributor_api = Blueprint('super_distributor', __name__, url_prefix="/super-distributor")
 
# Dashboard Page
@super_distributor_api.route('/dashboard')
def super_distributor_dashboard():
    return render_template('super_distributor.html')
 
# ✅ API endpoint for distributors list (with date filters + custom date)
@super_distributor_api.route("/api/distributors")
def get_distributors_api():
    filter_type = request.args.get("filter", "today")
    region = request.args.get("region", "All")
    distributors = get_distributors_by_filter(filter_type, region)
    return jsonify(distributors)
 
# Helper function: Fetch distributors from MySQL
# controller/super_distributor_controller.py

def get_distributors_by_filter(period, region="All", custom_date=None):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    today = datetime.today()

    start_date = today.date()
    end_date = today.date()

    if period == "yesterday":
        start_date = end_date = (today - timedelta(days=1)).date()
    elif period == "this_week":
        start_date = (today - timedelta(days=today.weekday())).date()
        end_date = today.date()
    elif period == "last_week":
        start_date = (today - timedelta(days=today.weekday() + 7)).date()
        end_date = start_date + timedelta(days=6)  # ✅ fixed (no .date())
    elif period == "this_month":
        start_date = today.replace(day=1).date()
        end_date = today.date()
    elif period == "last_month":
        first_day_this_month = today.replace(day=1)
        last_day_last_month = first_day_this_month - timedelta(days=1)
        start_date = last_day_last_month.replace(day=1).date()
        end_date = last_day_last_month.date()
    elif period == "custom" and custom_date:
        try:
            parsed_date = datetime.strptime(custom_date, "%Y-%m-%d").date()
            start_date = end_date = parsed_date
        except ValueError:
            pass

    query = """
    SELECT id, name, region, sales, stock, due, created_at
    FROM distributors
    WHERE DATE(created_at) BETWEEN %s AND %s
    """
    params = [start_date, end_date]
    if region and region != "All":
        query += " AND region = %s"
        params.append(region)

    cursor.execute(query, tuple(params))
    results = cursor.fetchall()
    cursor.close()
    conn.close()

   # format created_at properly
    for r in results:
       if isinstance(r["created_at"], (datetime, date)):
           r["created_at"] = r["created_at"].strftime("%Y-%m-%d %H:%M")

    return results

 
# ✅ API endpoint for all distributor names (dropdowns)
@super_distributor_api.route('/api/distributors/names', methods=['GET'])
def get_all_distributor_names():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT DISTINCT name FROM distributors ORDER BY name ASC")
    names = [row['name'] for row in cursor.fetchall()]
    cursor.close()
    conn.close()
    return jsonify(names)
 
# ✅ Analytics Chart Data (from real MySQL distributor table)
@super_distributor_api.route("/api/chart-data")
def get_chart_data_api():
    filter_type = request.args.get("filter", "today")
    region = request.args.get("region", "All")

    distributors = get_distributors_by_filter(filter_type, region)

    if not distributors:
        return jsonify({
            "bar": {"labels": [], "values": []},
            "pie": {"labels": [], "values": []}
        })

    # --- Helper to clean ₹ strings ---
    def clean_number(val):
        if val is None:
            return 0.0
        if isinstance(val, (int, float)):
            return float(val)
        return float(str(val).replace("₹", "").replace(",", "").strip())

    # --- Bar chart: Sales per distributor ---
    bar_labels = [d["name"] for d in distributors]
    bar_values = [clean_number(d["sales"]) for d in distributors]

    # --- Pie chart: Region totals ---
    pie_data = {}
    for d in distributors:
        sales_val = clean_number(d["sales"])
        pie_data[d["region"]] = pie_data.get(d["region"], 0) + sales_val

    response = {
        "bar": {"labels": bar_labels, "values": bar_values},
        "pie": {"labels": list(pie_data.keys()), "values": list(pie_data.values())}
    }

    print("DEBUG Chart API Response:", response)  # ✅ debug log

    return jsonify(response)