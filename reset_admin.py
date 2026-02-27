import sqlite3

conn = sqlite3.connect("eventhive.db")
cur = conn.cursor()

# Create the admins table if it doesn’t exist
cur.execute("""
CREATE TABLE IF NOT EXISTS admins (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")

# Delete existing admins (optional if you want only one admin)
cur.execute("DELETE FROM admins")

# Insert the correct admin credentials safely
cur.execute("INSERT INTO admins (email, password) VALUES (?, ?)", 
            ("eventhive@gmail.com", "eventhive157"))

conn.commit()
conn.close()

print("✅ Admin reset successful: eventhive@gmail.com / eventhive157")
