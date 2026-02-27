import sqlite3

conn = sqlite3.connect("eventhive.db")
cur = conn.cursor()

# 🚨 Delete old broken admins table if it exists
cur.execute("DROP TABLE IF EXISTS admins")

# ✅ Create new working table
cur.execute("""
CREATE TABLE admins (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")

# ✅ Insert admin safely (correct syntax)
cur.execute("INSERT INTO admins (email, password) VALUES (?, ?)",
            ("eventhive@gmail.com", "eventhive157"))

conn.commit()
conn.close()

print("✅ Admin table reset successfully with email eventhive@gmail.com / password eventhive157")
