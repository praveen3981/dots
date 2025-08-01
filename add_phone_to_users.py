import sqlite3

conn = sqlite3.connect('posts.db')
cursor = conn.cursor()

try:
    cursor.execute("ALTER TABLE users ADD COLUMN phone TEXT")
    conn.commit()
    print("Phone column added to users table.")
except:
    print("Phone column already exists.")

conn.close()
