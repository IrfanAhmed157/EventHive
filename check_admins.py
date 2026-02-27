import sqlite3

conn = sqlite3.connect("eventhive.db")
cur = conn.cursor()

cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
print("📋 Tables in DB:", cur.fetchall())

try:
    cur.execute("SELECT * FROM admins;")
    print("✅ Admins:", cur.fetchall())
except Exception as e:
    print("⚠️ Error reading admins table:", e)

conn.close()
