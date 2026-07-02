def create_user_table(conn):

    cur = conn.cursor()
    sql = '''CREATE TABLE users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    email         TEXT    NOT NULL UNIQUE
    profile_pic   BLOB    DEFAULT NULL
    );
    '''
    cur.execute(sql)
    conn.commit()