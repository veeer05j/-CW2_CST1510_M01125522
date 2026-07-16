import pandas as pd

def migrate_it_tickets(conn):
    data = pd.read_csv('DATA/it_tickets.csv')
    data.to_sql('it_tickets', conn)

def get_all_it_tickets(conn):
    sql = 'SELECT * FROM it_tickets'
    data = pd.read_sql(sql, conn)
    return(data)

def add_it_ticket(conn, priority, description, status, assigned_to, created_at, resolution_time_hours):
    cur = conn.cursor()
    # Get next ticket_id
    cur.execute('SELECT MAX(ticket_id) FROM it_tickets')
    result = cur.fetchone()
    next_id = (result[0] or 0) + 1
    
    sql = '''INSERT INTO it_tickets (ticket_id, priority, description, status, assigned_to, created_at, resolution_time_hours)
             VALUES (?, ?, ?, ?, ?, ?, ?)'''
    cur.execute(sql, (next_id, priority, description, status, assigned_to, created_at, resolution_time_hours))
    conn.commit()
    return next_id

def delete_it_ticket(conn, ticket_id):
    cur = conn.cursor()
    sql = 'DELETE FROM it_tickets WHERE ticket_id = ?'
    cur.execute(sql, (ticket_id,))
    conn.commit()

def update_it_ticket(conn, ticket_id, priority, status, resolution_time_hours=None):
    cur = conn.cursor()
    if resolution_time_hours is not None:
        sql = '''UPDATE it_tickets 
                 SET priority = ?, status = ?, resolution_time_hours = ?
                 WHERE ticket_id = ?'''
        cur.execute(sql, (priority, status, resolution_time_hours, ticket_id))
    else:
        sql = '''UPDATE it_tickets 
                 SET priority = ?, status = ?
                 WHERE ticket_id = ?'''
        cur.execute(sql, (priority, status, ticket_id))
    conn.commit()