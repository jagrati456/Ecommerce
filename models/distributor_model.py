from models.db import get_connection


def fetch_distributors(filter_by=None, region=None, distributor=None):
    conn = get_connection()
    with conn.cursor(dictionary=True) as cursor:
        query = "SELECT * FROM distributors WHERE 1=1"
        params = []

        if region:
            query += " AND region = %s"
            params.append(region)
        if distributor:
            query += " AND name = %s"
            params.append(distributor)

        if filter_by == "today":
            query += " AND DATE(created_at) = CURDATE()"
        elif filter_by == "yesterday":
            query += " AND DATE(created_at) = CURDATE() - INTERVAL 1 DAY"
        elif filter_by == "this_week":
            query += " AND YEARWEEK(created_at,1) = YEARWEEK(CURDATE(),1)"
        elif filter_by == "last_week":
            query += " AND YEARWEEK(created_at,1) = YEARWEEK(CURDATE(),1)-1"
        elif filter_by == "this_month":
            query += " AND MONTH(created_at) = MONTH(CURDATE()) AND YEAR(created_at)=YEAR(CURDATE())"
        elif filter_by == "last_month":
            query += " AND created_at >= DATE_SUB(CURDATE(), INTERVAL 1 MONTH) " \
                     "AND MONTH(created_at) != MONTH(CURDATE())"

        cursor.execute(query, params)
        rows = cursor.fetchall()

    conn.close()
    return rows


def add_distributor(name, region, sales, stock, due):
    conn = get_connection()
    with conn.cursor() as cursor:
        cursor.execute(
            "INSERT INTO distributors (name, region, sales, stock, due) VALUES (%s,%s,%s,%s,%s)",
            (name, region, sales, stock, due)
        )
        conn.commit()
    conn.close()


def update_distributor(id, name, region, sales, stock, due, status):
    conn = get_connection()
    with conn.cursor() as cursor:
        cursor.execute(
            "UPDATE distributors SET name=%s, region=%s, sales=%s, stock=%s, due=%s, status=%s WHERE id=%s",
            (name, region, sales, stock, due, status, id)
        )
        conn.commit()
    conn.close()


def block_distributor(id):
    conn = get_connection()
    with conn.cursor() as cursor:
        cursor.execute("UPDATE distributors SET status='blocked' WHERE id=%s", (id,))
        conn.commit()
    conn.close()
