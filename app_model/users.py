def add_user(conn, name, email, hash):
    cur = conn.cursor()
    sql = '''INSERT INTO users (username, password_hash, email) VALUES (?, ?, ?)'''
    param = (name, hash, email)
    cur.execute(sql, param)
    conn.commit()

def migrate_users(conn):
    with open('DATA/users.txt', 'r') as f:
        users = f.readlines()
        for user in users:
            name, email, hash = user.strip().split(',')
            add_user(conn, name, email, hash)
            
def migrate_add_columns(conn):
    cur = conn.cursor()
    try:
        cur.execute('ALTER TABLE users ADD COLUMN last_login TEXT')
    except:
        pass
    try:
        cur.execute('ALTER TABLE users ADD COLUMN failed_attempts INTEGER DEFAULT 0')
    except:
        pass
    try:
        cur.execute('ALTER TABLE users ADD COLUMN locked_until REAL DEFAULT 0')
    except:
        pass
    try:
        cur.execute('ALTER TABLE users ADD COLUMN profile_picture BLOB')
    except:
        pass
    try:
        cur.execute('ALTER TABLE users ADD COLUMN ip_address TEXT')
    except:
        pass
    conn.commit()


        
def get_all_users(conn):
    cur = conn.cursor()  
    sql = '''SELECT * FROM users'''
    cur.execute(sql)
    users = cur.fetchall()
    return(users)

def get_user(conn, name):
    cur = conn.cursor()
    sql = '''SELECT * FROM users WHERE username = ?'''
    param = (name,)
    cur.execute(sql, param)
    user = cur.fetchone()

    return(user)

def update_user(conn, old_name, new_name):
    cur = conn.cursor()
    sql = '''UPDATE users SET username = ? WHERE username = ?'''
    param = (new_name, old_name)
    cur.execute(sql, param)
    conn.commit()

def delete_user(conn, user_name):
    cur = conn.cursor()
    sql = '''DELETE FROM users WHERE username = ?'''
    param = (user_name,)
    cur.execute(sql, param)
    conn.commit()

def addprofile_pic(conn, username, pic_data):
    conn.execute('UPDATE users SET profile_pic = ? WHERE username = ?', (pic_data, username))
    conn.commit()

def getprofile_pic(conn, username):
    result = conn.execute('SELECT profile_pic FROM users WHERE username = ?', (username,)).fetchone()
    return result[0] if result else None

def getfailed_attempts(conn, username):
    cur = conn.cursor()
    cur.execute('SELECT failed_attempts, locked_until FROM users WHERE username = ?', (username,))
    result = cur.fetchone()
    return result if result else (0, 0)

def getlast_login(conn, username):
    cur = conn.cursor()
    cur.execute('SELECT last_login FROM users WHERE username = ?', (username,))
    result = cur.fetchone()
    return result[0] if result else None

def setfailed_attempts(conn, username, attempts, locked_until=0):
    cur = conn.cursor()
    cur.execute('UPDATE users SET failed_attempts = ?, locked_until = ? WHERE username = ?',
                (attempts, locked_until, username))
    conn.commit()

def setlast_login(conn, username):
    cur = conn.cursor()
    from datetime import datetime
    cur.execute('UPDATE users SET last_login = ? WHERE username = ?',
                (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), username))
    conn.commit()
def updateip_address(conn, username, ip):
    cur = conn.cursor()
    cur.execute('UPDATE users SET ip_address = ? WHERE username = ?', (ip, username))
    conn.commit()

def ip_address(conn, username):
    cur = conn.cursor()
    cur.execute('SELECT ip_address FROM users WHERE username = ?', (username,))
    result = cur.fetchone()
    return result[0] if result else None