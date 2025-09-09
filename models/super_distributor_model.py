from models.db import get_connection
from datetime import datetime, timedelta
 
 
def add_super_distributor(name, region, sales, stock, due):
    """Insert a new super distributor into the distributors table."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO distributors (name, region, sales, stock, due, created_at)
        VALUES (%s, %s, %s, %s, %s, NOW())
    """, (name, region, sales, stock, due))
    conn.commit()
    cursor.close()
    conn.close()
 
def get_super_distributors_by_filter(filter_type, region):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    today = datetime.today()
 
    start_date, end_date = today, today
    if filter_type == "Yesterday":
        start_date = end_date = today - timedelta(days=1)
    elif filter_type == "This Week":
        start_date = today - timedelta(days=today.weekday())
    elif filter_type == "Last Week":
        start_date = today - timedelta(days=today.weekday() + 7)
        end_date = start_date + timedelta(days=6)
    elif filter_type == "This Month":
        start_date = today.replace(day=1)
    elif filter_type == "Last Month":
        first_day_this_month = today.replace(day=1)
        last_day_last_month = first_day_this_month - timedelta(days=1)
        start_date = last_day_last_month.replace(day=1)
        end_date = last_day_last_month
 
    query = "SELECT * FROM distributors WHERE DATE(created_at) BETWEEN %s AND %s"
    params = [start_date.date(), end_date.date()]
    if region != "All":
        query += " AND region = %s"
        params.append(region)
 
    cursor.execute(query, tuple(params))
    results = cursor.fetchall()
    conn.close()
    return results
 
def get_super_distributor_chart_data():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT region, sales, stock, due FROM distributors")
    rows = cursor.fetchall()
    conn.close()

    def clean(val):
        if val is None:
            return 0.0
        if isinstance(val, (int, float)):
            return float(val)
        return float(str(val).replace("₹", "").replace(",", "").strip())

    region_data = {}
    for r in rows:
        region = r["region"]
        sales = clean(r["sales"])
        stock = clean(r["stock"])
        due = clean(r["due"])
        if region not in region_data:
            region_data[region] = {"sales": 0, "stock": 0, "due": 0}
        region_data[region]["sales"] += sales
        region_data[region]["stock"] += stock
        region_data[region]["due"] += due

    # Flatten to list
    return [{"region": k, **v} for k, v in region_data.items()]

 
def get_super_distributor_by_id(distributor_id):
    """Fetch a single distributor by its ID."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM distributors WHERE id = %s", (distributor_id,))
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result
 
def update_super_distributor(name, region, sales, stock, due):
    """Update an existing super distributor in the distributors table."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE distributors
            SET region = %s,
                sales = %s,
                stock = %s,
                due = %s
            WHERE name = %s
        """, (region, sales, stock, due, name))
        conn.commit()
    finally:
        cursor.close()
        conn.close()
 
def delete_super_distributor(distributor_id):
    """Delete a super distributor from the distributors table by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM distributors WHERE id = %s", (distributor_id,))
        conn.commit()
    finally:
        cursor.close()
        conn.close()