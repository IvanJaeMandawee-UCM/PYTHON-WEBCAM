"""Adds the new column  secretkey  to the users table of an EXISTING school.db.
Your students and users are kept.   Run it once from the project folder:   py db/add_secretkey.py
Every user gets the secret key  secret123  (stored hashed: scrypt:..., like a password hash)."""
import os
from sqlite3 import connect
from werkzeug.security import generate_password_hash

path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "school.db")
conn = connect(path)
c = conn.cursor()
cols = [row[1] for row in c.execute("PRAGMA table_info(users)")]
if "secretkey" not in cols:
    c.execute("ALTER TABLE users ADD COLUMN secretkey TEXT")
    print("column secretkey added")
else:
    print("column secretkey already exists")
for (uid,) in c.execute("SELECT id FROM users WHERE secretkey IS NULL OR secretkey=''").fetchall():
    c.execute("UPDATE users SET secretkey=? WHERE id=?", (generate_password_hash('secret123'), uid))
conn.commit()
conn.close()
print("done")
