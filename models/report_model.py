from db import get_connection

def fetch_reports_by_filters(date_filter, user_type, region):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = "SELECT * FROM reports WHERE 1=1"
    params = []

    if user_type and user_type != "Select User Type":
        query += " AND user_type = %s"
        params.append(user_type)
    if region and region != "Select Region":
        query += " AND region = %s"
        params.append(region)

    if date_filter == "Today":
        query += " AND DATE(created_at) = CURDATE()"
    elif date_filter == "Yesterday":
        query += " AND DATE(created_at) = CURDATE() - INTERVAL 1 DAY"
    elif date_filter == "This Week":
        query += " AND YEARWEEK(created_at, 1) = YEARWEEK(CURDATE(), 1)"
    elif date_filter == "Last Week":
        query += " AND YEARWEEK(created_at, 1) = YEARWEEK(CURDATE(), 1) - 1"
    elif date_filter == "This Month":
        query += " AND MONTH(created_at) = MONTH(CURDATE()) AND YEAR(created_at) = YEAR(CURDATE())"
    elif date_filter == "Last Month":
        query += " AND MONTH(created_at) = MONTH(CURDATE() - INTERVAL 1 MONTH) AND YEAR(created_at) = YEAR(CURDATE() - INTERVAL 1 MONTH)"

    cursor.execute(query, params)
    result = cursor.fetchall()
    conn.close()
    return result