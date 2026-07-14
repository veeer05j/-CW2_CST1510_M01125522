import streamlit as st
import time
import pandas as pd
from datetime import datetime
from app_model.users import get_all_users, delete_user, get_user, getfailed_attempts, getlast_login, migrate_add_columns
from app_model.db import get_connection
import io

st.set_page_config(page_title="Admin Panel", page_icon="🔐", layout="wide")

conn = get_connection()
migrate_add_columns(conn)

if 'admin_logged_in' not in st.session_state:
    st.session_state['admin_logged_in'] = False

if 'admin_pic' not in st.session_state:
    st.session_state['admin_pic'] = None

if not st.session_state['admin_logged_in']:
    st.error('You must log in as admin first.')
    if st.button('← Back to Home'):
        st.switch_page('home.py')
    st.stop()

with st.sidebar:
    st.write("👤 **Admin**")
    if st.session_state['admin_pic']:
        st.image(io.BytesIO(st.session_state['admin_pic']), width=100)
    uploaded_pic = st.file_uploader("Upload Profile Picture", type=["png", "jpg", "jpeg"], key="admin_pic_upload")
    if uploaded_pic:
        st.session_state['admin_pic'] = uploaded_pic.read()
        st.rerun()
    if st.button("📊 View Dashboard"):
        st.switch_page("pages/Dashboard.py")
    if st.button("🚪 Logout Admin"):
        st.session_state['admin_logged_in'] = False
        st.session_state['admin_pic'] = None
        st.switch_page("home.py")
    if st.button("← Back to Home"):
        st.switch_page("home.py")

st.title("🔐 Admin Panel")
st.divider()

tab_users, tab_attempts, tab_inactive, tab_cyber, tab_tickets, tab_metadata = st.tabs([
    "👥 All Users",
    "🔒 Login Attempts",
    "💤 Inactive/ Active Users",
    "🛡️ Cyber Incidents",
    "🎫 IT Tickets",
    "📊 Metadata"
])

with tab_users:
    st.subheader("All Users")
    users = get_all_users(conn)
    if not users:
        st.info('No users found.')
    else:
        data = []
        for user in users:
            id, user_name, user_hash, user_email, *_ = user
            attempts, locked_until = getfailed_attempts(conn, user_name)
            last_login = getlast_login(conn, user_name)
            if last_login:
                days_inactive = (datetime.now() - datetime.strptime(last_login, '%Y-%m-%d %H:%M:%S')).days
                status = 'Offline' if days_inactive >= 3 else 'Online'
            else:
                status = 'Offline'
            data.append({
                'ID': id,
                'Username': user_name,
                'Email': user_email,
                'Status': status,
                'Failed Attempts': attempts
            })
        st.dataframe(pd.DataFrame(data), use_container_width=True)

    st.divider()
    st.subheader("Delete User")
    name_to_delete = st.text_input("Enter username to delete", key="delete_username")
    if st.button("Delete User"):
        if not name_to_delete:
            st.error('Please enter a username.')
        elif not get_user(conn, name_to_delete):
            st.error('User not found.')
        else:
            delete_user(conn, name_to_delete)
            with open('DATA/users.txt', 'r') as f:
                users = f.readlines()
            updated = [u for u in users if u.strip().split(',')[0] != name_to_delete]
            with open('DATA/users.txt', 'w') as f:
                f.writelines(updated)
            st.success(f'User "{name_to_delete}" deleted successfully.')
            st.rerun()

with tab_attempts:
    st.subheader("Login Attempts")
    users = get_all_users(conn)
    if not users:
        st.info('No users found.')
    else:
        data = []
        for user in users:
            user_name = user[1]
            attempts, locked_until = getfailed_attempts(conn, user_name)
            locked = 'Yes' if attempts >= 3 and locked_until and locked_until > time.time() else 'No'
            data.append({
                'Username': user_name,
                'Failed Attempts': attempts,
                'Locked': locked
            })
        st.dataframe(pd.DataFrame(data), use_container_width=True)

with tab_inactive:
    st.subheader("Inactive/ Active Users (Offline if 3+ days)")
    users = get_all_users(conn)
    if not users:
        st.info('No users found.')
    else:
        data = []
        for user in users:
            user_name = user[1]
            last_login = getlast_login(conn, user_name)
            if last_login:
                last_dt = datetime.strptime(last_login, '%Y-%m-%d %H:%M:%S')
                days_inactive = (datetime.now() - last_dt).days
                status = 'Offline' if days_inactive >= 3 else 'Online'
            else:
                last_login = 'Never'
                status = 'Offline'
            data.append({
                'Username': user_name,
                'Last Login': last_login,
                'Status': status
            })
        st.dataframe(pd.DataFrame(data), use_container_width=True)

with tab_cyber:
    cyber = False
    st.subheader("🛡️ Manage Cyber Incidents")
    cyber_df = pd.read_csv('DATA/cyber_incidents.csv')
    st.dataframe(cyber_df, use_container_width=True)

    st.divider()
    st.subheader("Delete Row")
    cyber_delete_id = st.text_input("Enter Incident ID to delete", key="cyber_delete_id")
    if st.button("Delete Row", key="cyber_delete_btn"):
        if not cyber_delete_id:
            st.error("Please enter an Incident ID.")
        else:
            try:
                cyber_delete_id = int(cyber_delete_id)
            except ValueError:
                st.error("Incident ID must be a whole number, not a decimal or text.")
                cyber = True
            if cyber_delete_id not in cyber_df['incident_id'].values:
                st.error(f"Incident ID {cyber_delete_id} not found.")
            else:
                cyber_df = cyber_df[cyber_df['incident_id'] != cyber_delete_id]
                cyber_df.to_csv('DATA/cyber_incidents.csv', index=False)
                st.success(f'Incident ID {cyber_delete_id} deleted successfully.')
                st.rerun()

    st.divider()
    st.subheader("Update Row")
    cyber_update_id = st.text_input("Enter Incident ID to update", key="cyber_update_id")
    col1, col2 = st.columns(2)
    with col1:
        new_severity = st.selectbox("New Severity", cyber_df['severity'].unique(), key="cyber_severity")
    with col2:
        new_category = st.selectbox("New Category", cyber_df['category'].unique(), key="cyber_category")
    new_status = st.selectbox("New Status", cyber_df['status'].unique(), key="cyber_status")
    new_description = st.text_input("New Description", key="cyber_description")
    if st.button("Update Row", key="cyber_update_btn"):
        if not cyber_update_id:
            st.error("Please enter an Incident ID.")
        else:
            try:
                cyber_update_id = int(cyber_update_id)
            except ValueError:
                st.error("Incident ID must be a whole number, not a decimal or text.")
                cyber = True
            if cyber_update_id not in cyber_df['incident_id'].values:
                st.error(f"Incident ID {cyber_update_id} not found.")
            else:
                cyber_df.loc[cyber_df['incident_id'] == cyber_update_id, 'severity'] = new_severity
                cyber_df.loc[cyber_df['incident_id'] == cyber_update_id, 'category'] = new_category
                cyber_df.loc[cyber_df['incident_id'] == cyber_update_id, 'status'] = new_status
                if new_description:
                    cyber_df.loc[cyber_df['incident_id'] == cyber_update_id, 'description'] = new_description
                cyber_df.to_csv('DATA/cyber_incidents.csv', index=False)
                st.success(f'Incident ID {cyber_update_id} updated successfully.')
                st.rerun()

    st.divider()
    st.subheader("Add Row")
    col1, col2, col3 = st.columns(3)
    with col1:
        new_timestamp = st.text_input("Timestamp (YYYY-MM-DD HH:MM:SS)", key="cyber_new_timestamp")
    with col2:
        new_severity_add = st.text_input("Severity", key="cyber_new_severity")
    with col3:
        new_category_add = st.text_input("Category", key="cyber_new_category")
    col4, col5 = st.columns(2)
    with col4:
        new_status_add = st.text_input("Status", key="cyber_new_status")
    with col5:
        new_description_add = st.text_input("Description", key="cyber_new_description")
    if st.button("Add Row", key="cyber_add_btn"):
        if not new_timestamp or not new_severity_add or not new_category_add or not new_status_add or not new_description_add:
            st.error("Please fill in all fields.")
        else:
            try:
                datetime.strptime(new_timestamp, '%Y-%m-%d %H:%M:%S')
            except ValueError:
                st.error("Invalid timestamp format. Use YYYY-MM-DD HH:MM:SS (e.g. 2024-01-15 10:30:00)")
                cyber = True
            valid_severities = [s.lower() for s in cyber_df['severity'].unique()]
            if new_severity_add.lower() not in valid_severities:
                st.error(f"Invalid severity. Choose from: {', '.join(cyber_df['severity'].unique())}")
                cyber = True
            valid_categories = [c.lower() for c in cyber_df['category'].unique()]
            if new_category_add.lower() not in valid_categories:
                st.error(f"Invalid category. Choose from: {', '.join(cyber_df['category'].unique())}")
                cyber = True
            valid_statuses = [s.lower() for s in cyber_df['status'].unique()]
            if new_status_add.lower() not in valid_statuses:
                st.error(f"Invalid status. Choose from: {', '.join(cyber_df['status'].unique())}")
                cyber = True
            new_id = int(cyber_df['incident_id'].max()) + 1
            new_row = {
                'incident_id': new_id,
                'timestamp': new_timestamp,
                'severity': new_severity_add,
                'category': new_category_add,
                'status': new_status_add,
                'description': new_description_add
            }
            cyber_df = pd.concat([cyber_df, pd.DataFrame([new_row])], ignore_index=True)
            cyber_df.to_csv('DATA/cyber_incidents.csv', index=False)
            st.success(f"Row added successfully with ID {new_id}.")
            st.rerun()

with tab_tickets:
    tickets = False
    st.subheader("🎫 Manage IT Tickets")
    tickets_df = pd.read_csv('DATA/it_tickets.csv')
    st.dataframe(tickets_df, use_container_width=True)

    st.divider()
    st.subheader("Delete Row")
    tickets_delete_id = st.text_input("Enter Ticket ID to delete", key="tickets_delete_id")
    if st.button("Delete Row", key="tickets_delete_btn"):
        if not tickets_delete_id:
            st.error("Please enter a Ticket ID.")
        else:
            try:
                tickets_delete_id = int(tickets_delete_id)
            except ValueError:
                st.error("Ticket ID must be a whole number, not a decimal or text.")
                tickets = True
            if tickets_delete_id not in tickets_df['ticket_id'].values:
                st.error(f"Ticket ID {tickets_delete_id} not found.")
            else:
                tickets_df = tickets_df[tickets_df['ticket_id'] != tickets_delete_id]
                tickets_df.to_csv('DATA/it_tickets.csv', index=False)
                st.success(f'Ticket ID {tickets_delete_id} deleted successfully.')
                st.rerun()

    st.divider()
    st.subheader("Update Row")
    tickets_update_id = st.text_input("Enter Ticket ID to update", key="tickets_update_id")
    col1, col2 = st.columns(2)
    with col1:
        new_priority = st.selectbox("New Priority", tickets_df['priority'].unique(), key="tickets_priority")
    with col2:
        new_status = st.selectbox("New Status", tickets_df['status'].unique(), key="tickets_status")
    new_resolution = st.text_input("New Resolution Time (hours)", key="tickets_resolution")
    if st.button("Update Row", key="tickets_update_btn"):
        if not tickets_update_id:
            st.error("Please enter a Ticket ID.")
        else:
            try:
                tickets_update_id = int(tickets_update_id)
            except ValueError:
                st.error("Ticket ID must be a whole number, not a decimal or text.")
                tickets = True
            if tickets_update_id not in tickets_df['ticket_id'].values:
                st.error(f"Ticket ID {tickets_update_id} not found.")
            else:
                if new_resolution:
                    try:
                        new_resolution = int(new_resolution)
                        if new_resolution < 0:
                            st.error("Resolution time cannot be negative.")
                            tickets = True
                    except ValueError:
                        st.error("Resolution time must be a whole number, not a decimal or text.")
                        tickets = True
                    tickets_df.loc[tickets_df['ticket_id'] == tickets_update_id, 'resolution_time_hours'] = new_resolution
                tickets_df.loc[tickets_df['ticket_id'] == tickets_update_id, 'priority'] = new_priority
                tickets_df.loc[tickets_df['ticket_id'] == tickets_update_id, 'status'] = new_status
                tickets_df.to_csv('DATA/it_tickets.csv', index=False)
                st.success(f'Ticket ID {tickets_update_id} updated successfully.')
                st.rerun()

    st.divider()
    st.subheader("Add Row")
    col1, col2 = st.columns(2)
    with col1:
        new_priority_add = st.text_input("Priority", key="tickets_new_priority")
        new_status_add = st.text_input("Status", key="tickets_new_status")
        new_assigned_to = st.text_input("Assigned To", key="tickets_new_assigned_to")
    with col2:
        new_created_at = st.text_input("Created At (YYYY-MM-DD HH:MM:SS)", key="tickets_new_created_at")
        new_resolution_add = st.text_input("Resolution Time (hours)", key="tickets_new_resolution")
    new_description_add = st.text_input("Description", key="tickets_new_description")
    if st.button("Add Row", key="tickets_add_btn"):
        if not new_priority_add or not new_status_add or not new_created_at or not new_description_add or not new_assigned_to or not new_resolution_add:
            st.error("Please fill in all fields.")
        else:
            try:
                datetime.strptime(new_created_at, '%Y-%m-%d %H:%M:%S')
            except ValueError:
                st.error("Invalid date format. Use YYYY-MM-DD HH:MM:SS (e.g. 2024-01-15 10:30:00)")
                tickets = True
            try:
                new_resolution_add = int(new_resolution_add)
                if new_resolution_add < 0:
                    st.error("Resolution time cannot be negative.")
                    tickets = True
            except ValueError:
                st.error("Resolution time must be a whole number, not a decimal or text.")
                tickets = True
            valid_priorities = [p.lower() for p in tickets_df['priority'].unique()]
            if new_priority_add.lower() not in valid_priorities:
                st.error(f"Invalid priority. Choose from: {', '.join(tickets_df['priority'].unique())}")
                tickets = True
            valid_statuses = [s.lower() for s in tickets_df['status'].unique()]
            if new_status_add.lower() not in valid_statuses:
                st.error(f"Invalid status. Choose from: {', '.join(tickets_df['status'].unique())}")
                tickets = True
            new_id = int(tickets_df['ticket_id'].max()) + 1
            new_row = {
                'ticket_id': new_id,
                'priority': new_priority_add,
                'description': new_description_add,
                'status': new_status_add,
                'assigned_to': new_assigned_to,
                'created_at': new_created_at,
                'resolution_time_hours': new_resolution_add
            }
            tickets_df = pd.concat([tickets_df, pd.DataFrame([new_row])], ignore_index=True)
            tickets_df.to_csv('DATA/it_tickets.csv', index=False)
            st.success(f"Row added successfully with ID {new_id}.")
            st.rerun()

with tab_metadata:
    meta = False
    st.subheader("📊 Manage Metadata")
    metadata_df = pd.read_csv('DATA/datasets_metadata.csv')
    st.dataframe(metadata_df, use_container_width=True)

    st.divider()
    st.subheader("Delete Row")
    metadata_delete_id = st.text_input("Enter Dataset ID to delete", key="metadata_delete_id")
    if st.button("Delete Row", key="metadata_delete_btn"):
        if not metadata_delete_id:
            st.error("Please enter a Dataset ID.")
        else:
            try:
                metadata_delete_id = int(metadata_delete_id)
            except ValueError:
                st.error("Dataset ID must be a whole number, not a decimal or text.")
                meta = True
            if metadata_delete_id not in metadata_df['dataset_id'].values:
                st.error(f"Dataset ID {metadata_delete_id} not found.")
            else:
                metadata_df = metadata_df[metadata_df['dataset_id'] != metadata_delete_id]
                metadata_df.to_csv('DATA/datasets_metadata.csv', index=False)
                st.success(f'Dataset ID {metadata_delete_id} deleted successfully.')
                st.rerun()

    st.divider()
    st.subheader("Update Row")
    metadata_update_id = st.text_input("Enter Dataset ID to update", key="metadata_update_id")
    col1, col2 = st.columns(2)
    with col1:
        new_name_update = st.text_input("New Name", key="metadata_name_update")
        new_rows_update = st.text_input("New Rows", key="metadata_rows_update")
    with col2:
        new_uploaded_by_update = st.text_input("New Uploaded By", key="metadata_uploaded_by_update")
        new_columns_update = st.text_input("New Columns", key="metadata_columns_update")
    if st.button("Update Row", key="metadata_update_btn"):
        if not metadata_update_id:
            st.error("Please enter a Dataset ID.")
        else:
            try:
                metadata_update_id = int(metadata_update_id)
            except ValueError:
                st.error("Dataset ID must be a whole number, not a decimal or text.")
                meta = True
            if metadata_update_id not in metadata_df['dataset_id'].values:
                st.error(f"Dataset ID {metadata_update_id} not found.")
            else:
                if new_rows_update:
                    try:
                        new_rows_update = int(new_rows_update)
                        if new_rows_update <= 0:
                            st.error("Rows must be greater than 0.")
                            meta = True
                    except ValueError:
                        st.error("Rows must be a whole number, not a decimal or text.")
                        meta = True
                    metadata_df.loc[metadata_df['dataset_id'] == metadata_update_id, 'rows'] = new_rows_update
                if new_columns_update:
                    try:
                        new_columns_update = int(new_columns_update)
                        if new_columns_update <= 0:
                            st.error("Columns must be greater than 0.")
                            meta = True
                    except ValueError:
                        st.error("Columns must be a whole number, not a decimal or text.")
                        meta = True
                    metadata_df.loc[metadata_df['dataset_id'] == metadata_update_id, 'columns'] = new_columns_update
                if new_name_update:
                    metadata_df.loc[metadata_df['dataset_id'] == metadata_update_id, 'name'] = new_name_update
                if new_uploaded_by_update:
                    metadata_df.loc[metadata_df['dataset_id'] == metadata_update_id, 'uploaded_by'] = new_uploaded_by_update
                metadata_df.to_csv('DATA/datasets_metadata.csv', index=False)
                st.success(f'Dataset ID {metadata_update_id} updated successfully.')
                st.rerun()

    st.divider()
    st.subheader("Add Row")
    col1, col2 = st.columns(2)
    with col1:
        new_name_add = st.text_input("Dataset Name", key="metadata_new_name")
        new_rows_add = st.text_input("Rows", key="metadata_new_rows")
    with col2:
        new_uploaded_by_add = st.text_input("Uploaded By", key="metadata_new_uploaded_by")
        new_columns_add = st.text_input("Columns", key="metadata_new_columns")
    new_upload_date = st.text_input("Upload Date (YYYY-MM-DD)", key="metadata_new_upload_date")
    if st.button("Add Row", key="metadata_add_btn"):
        if not new_name_add or not new_uploaded_by_add or not new_upload_date or not new_rows_add or not new_columns_add:
            st.error("Please fill in all fields.")
        else:
            try:
                datetime.strptime(new_upload_date, '%Y-%m-%d')
            except ValueError:
                st.error("Invalid date format. Use YYYY-MM-DD (e.g. 2024-01-15)")
                meta = True
            try:
                new_rows_add = int(new_rows_add)
                if new_rows_add <= 0:
                    st.error("Rows must be greater than 0.")
                    meta = True
            except ValueError:
                st.error("Rows must be a whole number, not a decimal or text.")
                meta = True
            try:
                new_columns_add = int(new_columns_add)
                if new_columns_add <= 0:
                    st.error("Columns must be greater than 0.")
                    meta = True
            except ValueError:
                st.error("Columns must be a whole number, not a decimal or text.")
                meta = True
            if metadata_df['name'].str.lower().eq(new_name_add.lower()).any():
                st.error(f"Dataset name '{new_name_add}' already exists.")
                meta = True
            new_id = int(metadata_df['dataset_id'].max()) + 1
            new_row = {
                'dataset_id': new_id,
                'name': new_name_add,
                'rows': new_rows_add,
                'columns': new_columns_add,
                'uploaded_by': new_uploaded_by_add,
                'upload_date': new_upload_date
            }
            metadata_df = pd.concat([metadata_df, pd.DataFrame([new_row])], ignore_index=True)
            metadata_df.to_csv('DATA/datasets_metadata.csv', index=False)
            st.success(f"Row added successfully with ID {new_id}.")
            st.rerun()