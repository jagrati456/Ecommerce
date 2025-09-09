import sqlite3

con = sqlite3.connect("project.db")
cur = con.cursor()
cur.execute("""
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL
)
""")

cur.execute("INSERT INTO users (email, password, role) VALUES (?, ?, ?)", 
            ("admin@example.com", "admin123", "Admin"))

con.commit()
con.close()
