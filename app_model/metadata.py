import pandas as pd

def migrate_datasets_metadata(conn):
    data = pd.read_csv('DATA/datasets_metadata.csv')
    data.to_sql('datasets_metadata', conn)

def get_all_datasets_metadata(conn):
    sql = 'SELECT * FROM datasets_metadata'
    data = pd.read_sql(sql, conn)
    return(data)

def add_dataset_metadata(conn, name, rows, columns, uploaded_by):
    cur = conn.cursor()
    # Get next dataset_id
    cur.execute('SELECT MAX(dataset_id) FROM datasets_metadata')
    result = cur.fetchone()
    next_id = (result[0] or 0) + 1
    
    sql = '''INSERT INTO datasets_metadata (dataset_id, name, rows, columns, uploaded_by, upload_date)
             VALUES (?, ?, ?, ?, ?, ?)'''
    cur.execute(sql, (next_id, name, rows, columns, uploaded_by))
    conn.commit()
    return next_id

def delete_dataset_metadata(conn, dataset_id):
    cur = conn.cursor()
    sql = 'DELETE FROM datasets_metadata WHERE dataset_id = ?'
    cur.execute(sql, (dataset_id,))
    conn.commit()

def update_dataset_metadata(conn, dataset_id, name=None, rows=None, columns=None, uploaded_by=None):
    cur = conn.cursor()
    updates = []
    values = []
    
    if name is not None:
        updates.append('name = ?')
        values.append(name)
    if rows is not None:
        updates.append('rows = ?')
        values.append(rows)
    if columns is not None:
        updates.append('columns = ?')
        values.append(columns)
    if uploaded_by is not None:
        updates.append('uploaded_by = ?')
        values.append(uploaded_by)
    
    if not updates:
        return  # nothing to update
    
    values.append(dataset_id)
    sql = f'UPDATE datasets_metadata SET {", ".join(updates)} WHERE dataset_id = ?'
    cur.execute(sql, values)
    conn.commit()