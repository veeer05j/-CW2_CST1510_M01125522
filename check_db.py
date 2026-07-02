import sqlite3
conn = sqlite3.connect('DATA/project_data.db')
cur = conn.cursor()
cur.execute("SELECT username, last_login, failed_attempts, locked_until FROM users")
print(cur.fetchall())
conn.close()