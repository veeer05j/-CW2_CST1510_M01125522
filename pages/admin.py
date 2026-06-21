import streamlit as st
import time
import pandas as pd
from datetime import datetime
from app_model.users import get_all_users, delete_user, get_user
from app_model.db import get_connection

st.set_page_config(page_title="Admin Panel", page_icon="🔐", layout="wide")

conn = get_connection()

# ─────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────

if 'admin_logged_in' not in st.session_state:
    st.session_state['admin_logged_in'] = False

if 'login_attempts' not in st.session_state:
    st.session_state['login_attempts'] = {}

if 'last_login' not in st.session_state:
    st.session_state['last_login'] = {}

# ─────────────────────────────────────────────
# CHECK IF ADMIN IS LOGGED IN
# ─────────────────────────────────────────────

if not st.session_state['admin_logged_in']:
    st.error('You must log in as admin first.')
    if st.button('← Back to Home'):
        st.switch_page('home.py')
    st.stop()

# ─────────────────────────────────────────────
# ADMIN PANEL
# ─────────────────────────────────────────────

st.title("🔐 Admin Panel")

col1, col2 = st.columns(2)
with col1:
    if st.button("Logout Admin"):
        st.session_state['admin_logged_in'] = False
        st.switch_page('home.py')
with col2:
    if st.button("← Back to Home"):
        st.switch_page('home.py')

st.divider()

tab_users, tab_attempts, tab_inactive = st.tabs([
    "👥 All Users",
    "🔒 Login Attempts",
    "💤 Inactive Users"
])

# ─────────────────────────────────────────────
# ALL USERS TAB
# ─────────────────────────────────────────────

with tab_users:
    st.subheader("All Users")
    users = get_all_users(conn)
    if not users:
        st.info('No users found.')
    else:
        data = []
        for user in users:
            id, user_name, user_hash, user_email = user
            if user_name in st.session_state['login_attempts']:
                attempts = st.session_state['login_attempts'][user_name][0]
            else:
                attempts = 0
            if user_name in st.session_state['last_login']:
                days_inactive = (datetime.now() - st.session_state['last_login'][user_name]).days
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
            st.session_state['login_attempts'].pop(name_to_delete, None)
            st.session_state['last_login'].pop(name_to_delete, None)
            st.success(f'User "{name_to_delete}" deleted successfully.')
            st.rerun()

# ─────────────────────────────────────────────
# LOGIN ATTEMPTS TAB
# ─────────────────────────────────────────────

with tab_attempts:
    st.subheader("Login Attempts")
    users = get_all_users(conn)
    if not users:
        st.info('No users found.')
    else:
        data = []
        for user in users:
            id, user_name, user_hash, user_email = user
            if user_name in st.session_state['login_attempts']:
                attempts, lockout_time = st.session_state['login_attempts'][user_name]
                locked = 'Yes' if attempts >= 3 and lockout_time > time.time() else 'No'
            else:
                attempts = 0
                locked = 'No'
            data.append({
                'Username': user_name,
                'Failed Attempts': attempts,
                'Locked': locked
            })
        st.dataframe(pd.DataFrame(data), use_container_width=True)

# ─────────────────────────────────────────────
# INACTIVE USERS TAB
# ─────────────────────────────────────────────

with tab_inactive:
    st.subheader("Inactive Users (Offline if 3+ days)")
    users = get_all_users(conn)
    if not users:
        st.info('No users found.')
    else:
        data = []
        for user in users:
            id, user_name, user_hash, user_email = user
            if user_name in st.session_state['last_login']:
                last = st.session_state['last_login'][user_name]
                days_inactive = (datetime.now() - last).days
                last_str = last.strftime('%Y-%m-%d %H:%M:%S')
                status = 'Offline' if days_inactive >= 3 else 'Online'
            else:
                last_str = 'Never'
                status = 'Offline'
            data.append({
                'Username': user_name,
                'Last Login': last_str,
                'Status': status
            })
        st.dataframe(pd.DataFrame(data), use_container_width=True)