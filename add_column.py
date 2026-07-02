import sqlite3
conn = sqlite3.connect('DATA/project_data.db')
conn.execute('ALTER TABLE users ADD COLUMN profile_pic BLOB DEFAULT NULL')
conn.commit()
conn.close()
print('Done!')