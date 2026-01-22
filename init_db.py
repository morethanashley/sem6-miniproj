import sqlite3

db = sqlite3.connect("database.db")
cur = db.cursor()

cur.execute("""
CREATE TABLE users (
    email TEXT PRIMARY KEY,
    password TEXT
)
""")

db.commit()
db.close()
