import sqlite3

# Connect to your actual database file
conn = sqlite3.connect("eventhive.db")
cur = conn.cursor()

try:
    cur.execute("ALTER TABLE users ADD COLUMN phone TEXT;")
    print("✅ Added 'phone' column successfully!")
except Exception as e:
    print("⚠️ Skipped:", e)

conn.commit()
conn.close()
