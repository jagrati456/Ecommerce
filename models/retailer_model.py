# models/retailer_model.py
from models.db import get_connection

# ---------------- Reports ----------------
def get_reports(region=None, filter="today", custom_date=None):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
        SELECT 
            name,
            region,
            sale AS sales,
            inventory AS stock,
            due,
            date_created AS created_at
        FROM retailers
        WHERE 1=1
    """
    params = []

    if region:
        query += " AND region = %s"
        params.append(region)

    if filter == "today":
        query += " AND DATE(date_created) = CURDATE()"
    elif filter == "yesterday":
        query += " AND DATE(date_created) = CURDATE() - INTERVAL 1 DAY"
    elif filter == "this_week":
        query += " AND YEARWEEK(date_created, 1) = YEARWEEK(CURDATE(), 1)"
    elif filter == "last_week":
        query += " AND YEARWEEK(date_created, 1) = YEARWEEK(CURDATE(), 1) - 1"
    elif filter == "this_month":
        query += " AND MONTH(date_created) = MONTH(CURDATE()) AND YEAR(date_created) = YEAR(CURDATE())"
    elif filter == "last_month":
        query += " AND MONTH(date_created) = MONTH(CURDATE() - INTERVAL 1 MONTH) AND YEAR(date_created) = YEAR(CURDATE() - INTERVAL 1 MONTH)"
    elif filter == "custom" and custom_date:
        query += " AND DATE(date_created) = %s"
        params.append(custom_date)

    cursor.execute(query, params)
    rows = cursor.fetchall()

    cursor.close()
    conn.close()
    return rows


# ---------------- Customer Overview ----------------
def get_customers():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            name,
            region,
            COALESCE(status, CASE WHEN sale > 0 THEN 'Active' ELSE 'Inactive' END) AS status
        FROM retailers
    """)
    rows = cursor.fetchall()

    cursor.close()
    conn.close()
    return rows


# ---------------- Analytics ----------------
def get_customer_sales():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT name, SUM(sale) AS total_sales
        FROM retailers
        GROUP BY name
        ORDER BY total_sales DESC
    """)
    rows = cursor.fetchall()

    cursor.close()
    conn.close()
    return rows


def get_region_customers():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT region, COUNT(DISTINCT name) AS customer_count
        FROM retailers
        GROUP BY region
    """)
    rows = cursor.fetchall()

    cursor.close()
    conn.close()
    return rows


# ---------------- Summary ----------------
def get_summary():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(DISTINCT name) AS total FROM retailers")
    total = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(DISTINCT name) AS active FROM retailers WHERE sale > 0")
    active = cursor.fetchone()["active"]

    cursor.execute("SELECT COUNT(DISTINCT name) AS inactive FROM retailers WHERE sale = 0")
    inactive = cursor.fetchone()["inactive"]

    cursor.execute("SELECT IFNULL(SUM(sale),0) AS total_sales FROM retailers")
    sales = cursor.fetchone()["total_sales"]

    cursor.close()
    conn.close()

    return {
        "total": total,
        "active": active,
        "inactive": inactive,
        "sales": sales
    }
