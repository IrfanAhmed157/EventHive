import sqlite3

conn = sqlite3.connect("eventhive.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    name TEXT,
    email TEXT PRIMARY KEY,
    phone TEXT,
    registered_on TEXT,
    last_login TEXT
)
""")

# Add missing columns if they do not already exist
try:
    cur.execute("ALTER TABLE events ADD COLUMN created_at TEXT;")
except:
    pass

try:
    cur.execute("ALTER TABLE events ADD COLUMN is_default INTEGER DEFAULT 1;")
except:
    pass

conn.commit()
conn.close()

print("✅ Database columns fixed successfully!")
