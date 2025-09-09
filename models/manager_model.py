from models.db import get_connection

# Predefined SQL snippets for date filters
DATE_FILTERS = {
    "today": "DATE(date_created) = CURDATE()",
    "yesterday": "DATE(date_created) = CURDATE() - INTERVAL 1 DAY",
    "this_week": "YEARWEEK(date_created, 1) = YEARWEEK(CURDATE(), 1)",
    "last_week": "YEARWEEK(date_created, 1) = YEARWEEK(CURDATE() - INTERVAL 1 WEEK, 1)",
    "this_month": "YEAR(date_created) = YEAR(CURDATE()) AND MONTH(date_created) = MONTH(CURDATE())",
    "last_month": """
        YEAR(date_created) = YEAR(CURDATE() - INTERVAL 1 MONTH) 
        AND MONTH(date_created) = MONTH(CURDATE() - INTERVAL 1 MONTH)
    """
}

def get_reports(date_filter=None, user_type=None, region=None, custom_date=None):
    conn = get_connection()
    try:
        with conn.cursor(dictionary=True) as cursor:
            query = "SELECT * FROM users_reports WHERE 1"
            params = []

            # Filter by user_type
            if user_type:
                query += " AND user_type = %s"
                params.append(user_type)

            # Filter by region
            if region:
                query += " AND region = %s"
                params.append(region)

            # Filter by date
            if date_filter in DATE_FILTERS:
                query += f" AND {DATE_FILTERS[date_filter]}"
            elif date_filter == "custom" and custom_date:
                query += " AND DATE(date_created) = %s"
                params.append(custom_date)

            cursor.execute(query, params)
            return cursor.fetchall()
    finally:
        conn.close()
