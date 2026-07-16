import pandas as pd


def migrate_cyber_incidents(conn):
    data = pd.read_csv('DATA/cyber_incidents.csv')
    data.to_sql('cyber_incidents', conn)


def get_all_cyber_incidents(conn):
    sql = 'SELECT * FROM cyber_incidents'
    data = pd.read_sql(sql, conn)
    return data


def add_cyber_incident(conn, timestamp, severity, category, status, description):
    cur = conn.cursor()
    cur.execute('SELECT MAX(incident_id) FROM cyber_incidents')
    result = cur.fetchone()
    next_id = (result[0] or 0) + 1

    sql = '''INSERT INTO cyber_incidents (incident_id, timestamp, severity, category, status, description)
             VALUES (?, ?, ?, ?, ?, ?)'''
    cur.execute(sql, (next_id, timestamp, severity, category, status, description))
    conn.commit()
    return next_id


def delete_cyber_incident(conn, incident_id):
    cur = conn.cursor()
    sql = 'DELETE FROM cyber_incidents WHERE incident_id = ?'
    cur.execute(sql, (incident_id,))
    conn.commit()


def update_cyber_incident(conn, incident_id, severity, category, status, description=None):
    cur = conn.cursor()
    if description:
        sql = '''UPDATE cyber_incidents 
                 SET severity = ?, category = ?, status = ?, description = ?
                 WHERE incident_id = ?'''
        cur.execute(sql, (severity, category, status, description, incident_id))
    else:
        sql = '''UPDATE cyber_incidents 
                 SET severity = ?, category = ?, status = ?
                 WHERE incident_id = ?'''
        cur.execute(sql, (severity, category, status, incident_id))
    conn.commit()