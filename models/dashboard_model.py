from models.db import connect_db

# DB Connection
def get_connection():
    return connect_db()

# Fetch reports with optional filters
def get_reports(user_type=None, region=None):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            query = "SELECT * FROM users_reports WHERE 1"
            params = []
            if user_type:
                query += " AND user_type=%s"
                params.append(user_type)
            if region:
                query += " AND region=%s"
                params.append(region)
            cursor.execute(query, params)
            return cursor.fetchall()
    finally:
        conn.close()
