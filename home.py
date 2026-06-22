import streamlit as st
import time
import random
import string
from datetime import datetime
from hashing import generate_hash, is_valid_hash, check_password_strength
from app_model.users import add_user, get_user
from app_model.db import get_connection

st.set_page_config(
    page_title="Home Page",
    page_icon="🏠",
    layout="wide")

st.title("Welcome to the home page 🏠")

conn = get_connection()

if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if 'login_attempts' not in st.session_state:
    st.session_state['login_attempts'] = {}

if 'last_login' not in st.session_state:
    st.session_state['last_login'] = {}

if 'locked_until' not in st.session_state:
    st.session_state['locked_until'] = None

if 'username_attempts' not in st.session_state:
    st.session_state['username_attempts'] = 0

if 'username_locked_until' not in st.session_state:
    st.session_state['username_locked_until'] = None

if 'register_password' not in st.session_state:
    st.session_state['register_password'] = ''

if 'from_login' not in st.session_state:
    st.session_state['from_login'] = False

if 'admin_logged_in' not in st.session_state:
    st.session_state['admin_logged_in'] = False

if 'admin_attempts' not in st.session_state:
    st.session_state['admin_attempts'] = 0

if 'admin_locked_until' not in st.session_state:
    st.session_state['admin_locked_until'] = None

ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'Admin@1234'

tab_login, tab_register, tab_admin = st.tabs(["Login", "Register", "Admin"])

with tab_login:
    login_username = st.text_input("Username", key="login_username")
    login_password = st.text_input("Password", type="password", key="login_password")

    if st.button("Log in"):

        if st.session_state['username_locked_until']:
            remaining = st.session_state['username_locked_until'] - time.time()
            if remaining > 0:
                mins = int(remaining // 60)
                secs = int(remaining % 60)
                st.error(f'Too many failed attempts. Try again in {mins} min {secs} sec.')
                st.stop()
            else:
                st.session_state['username_locked_until'] = None
                st.session_state['username_attempts'] = 0

        if not login_username or not login_password:
            st.error('Please enter both username and password.')
        else:
            user = get_user(conn, login_username)

            if not user:
                st.session_state['username_attempts'] += 1
                attempts_left = 3 - st.session_state['username_attempts']
                if st.session_state['username_attempts'] >= 3:
                    st.session_state['username_locked_until'] = time.time() + 600
                    st.error('Too many failed attempts. Account locked for 10 minutes.')
                else:
                    st.error(f'User not found. {attempts_left} attempt(s) left.')
            else:
                id, user_name, user_hash, user_email = user

                if login_username in st.session_state['login_attempts']:
                    attempts, lockout_time = st.session_state['login_attempts'][login_username]
                    if attempts >= 3:
                        remaining = lockout_time - time.time()
                        if remaining > 0:
                            mins = int(remaining // 60)
                            secs = int(remaining % 60)
                            st.error(f'Account locked. Try again in {mins} min {secs} sec.')
                            st.stop()
                        else:
                            del st.session_state['login_attempts'][login_username]

                if is_valid_hash(login_password, user_hash):
                    st.session_state['logged_in'] = True
                    st.session_state['username'] = user_name
                    st.session_state['login_attempts'].pop(login_username, None)
                    st.session_state['last_login'][user_name] = datetime.now()
                    st.success(f'Welcome back, {user_name}!')
                    st.switch_page("pages/Dashboard.py")
                else:
                    if login_username in st.session_state['login_attempts']:
                        attempts, _ = st.session_state['login_attempts'][login_username]
                        new_attempts = attempts + 1
                    else:
                        new_attempts = 1

                    if new_attempts >= 3:
                        st.session_state['login_attempts'][login_username] = (new_attempts, time.time() + 600)
                        st.error('Too many failed attempts. Account locked for 10 minutes.')
                    else:
                        st.session_state['login_attempts'][login_username] = (new_attempts, time.time() + 600)
                        attempts_left = 3 - new_attempts
                        st.error(f'Incorrect password. {attempts_left} attempt(s) left.')

    if st.button("Forgot Password?"):
        st.session_state['from_login'] = True
        st.switch_page("pages/ForgotPassword.py")

with tab_register:
    register_username = st.text_input("New Username", key="register_username")
    if register_username and get_user(conn, register_username):
        st.error('Username already taken.')
    if register_username and len(register_username) < 8:
        st.warning("Username should be at least 8 characters.")

    register_email = st.text_input("New Email", key="register_email")
    email_taken = False
    if register_email:
        with open('DATA/users.txt', 'r') as f:
            users = f.readlines()
        email_taken = any(user.strip().split(',')[1] == register_email for user in users)
        if email_taken:
            st.error('Email already registered.')

    col1, col2 = st.columns(2)
    with col1:
        register_password = st.text_input("New Password", type="password",
                                          key="register_password_input",
                                          value=st.session_state['register_password'])
        if register_password and len(register_password) < 8:
            st.warning("Password should be at least 8 characters.")
        if register_password and len(register_password) > 256:
            st.error("Password too long. Must be 256 characters or less.")

    with col2:
        st.write("")
        st.write("")
        if st.button("Generate Strong Password"):
            chars = string.ascii_letters + string.digits + '!@#$%^&*'
            generated = ''.join(random.choices(chars, k=12))
            st.session_state['register_password'] = generated
            st.rerun()

    if st.session_state['register_password']:
        st.info(f"Generated password: `{st.session_state['register_password']}` — copy and paste it into the field above!")

    if register_password:
        strength = check_password_strength(register_password)
        if strength == 'Weak':
            st.error(f'Password strength: {strength} — must be Strong to register.')
        elif strength == 'Medium':
            st.warning(f'Password strength: {strength} — must be Strong to register.')
        else:
            st.success(f'Password strength: {strength}')

    if st.button("Register"):
        password_to_use = st.session_state['register_password'] or register_password
        if not register_username or not register_email or not password_to_use:
            st.error('Please fill in all fields.')
        elif len(register_username) < 8:
            st.error('Username must be at least 8 characters.')
        elif len(password_to_use) < 8:
            st.error('Password must be at least 8 characters.')
        elif len(password_to_use) > 256:
            st.error('Password too long. Please use a password with 256 characters or less.')
        elif check_password_strength(password_to_use) != 'Strong':
            st.error('Password must be Strong to register.')
        elif get_user(conn, register_username):
            st.error('Username already taken.')
        elif email_taken:
            st.error('Email already registered.')
        else:
            hash_password = generate_hash(password_to_use)
            add_user(conn, register_username, register_email, hash_password)
            with open('DATA/users.txt', 'a') as f:
                f.write(f'{register_username},{register_email},{hash_password}\n')
            st.session_state['register_password'] = ''
            st.success('Registration successful! Please log in to access your data.')

with tab_admin:
    if not st.session_state['admin_logged_in']:
        st.subheader("🔐 Admin Login")

        if st.session_state['admin_locked_until']:
            remaining = st.session_state['admin_locked_until'] - time.time()
            if remaining > 0:
                mins = int(remaining // 60)
                secs = int(remaining % 60)
                st.error(f'Admin panel locked. Try again in {mins} min {secs} sec.')
                st.stop()
            else:
                st.session_state['admin_locked_until'] = None
                st.session_state['admin_attempts'] = 0

        admin_username = st.text_input("Admin Username", key="admin_username")
        admin_password = st.text_input("Admin Password", type="password", key="admin_password")

        if st.button("Admin Login"):
            if not admin_username or not admin_password:
                st.error('Please enter both username and password.')
            elif admin_username != ADMIN_USERNAME or admin_password != ADMIN_PASSWORD:
                st.session_state['admin_attempts'] += 1
                attempts_left = 3 - st.session_state['admin_attempts']
                if st.session_state['admin_attempts'] >= 3:
                    st.session_state['admin_locked_until'] = time.time() + 600
                    st.error('Too many failed attempts. Admin panel locked for 10 minutes.')
                else:
                    st.error(f'Invalid credentials. {attempts_left} attempt(s) left.')
            else:
                st.session_state['admin_logged_in'] = True
                st.session_state['admin_attempts'] = 0
                st.switch_page("pages/Admin.py")
    else:
        st.switch_page("pages/Admin.py")