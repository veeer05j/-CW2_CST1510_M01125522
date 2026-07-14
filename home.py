import streamlit as st
import time
import random
import string
from otp import send_system_email
from datetime import datetime, date
from hashing import generate_hash, is_valid_hash, check_password_strength
from app_model.users import add_user, get_user, migrate_add_columns, getfailed_attempts, setfailed_attempts, setlast_login
from app_model.db import get_connection

st.set_page_config(
    page_title="Home Page",
    page_icon="🏠",
    layout="wide")

st.title("Welcome to the home page 🏠")

conn = get_connection()
migrate_add_columns(conn)

if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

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
    current_user_locked = False

    if st.button("Log in"):
        #check if the user is currently locked out
        if st.session_state['username_locked_until']:
            remaining = st.session_state['username_locked_until'] - time.time()
            if remaining > 0:
                mins, secs = int(remaining // 60), int(remaining % 60)
                st.error(f'Too many failed attempts. Try again in {mins} min {secs} sec.')
                current_user_locked = True
            else:
                #after session lockout time has passed, reset the lockout state
                st.session_state['username_locked_until'] = None
                st.session_state['username_attempts'] = 0
                if login_username:
                    setfailed_attempts(conn, login_username, 0, 0)
# ask the user to enter both username and password if they are not locked out
        if not current_user_locked:
            if not login_username or not login_password:
                st.error('Please enter both username and password.')
            else:
                user = get_user(conn, login_username)

                if not user:
                    st.session_state['username_attempts'] += 1
                    attempts_left = 3 - st.session_state['username_attempts']
                    if st.session_state['username_attempts'] >= 3:
                        st.session_state['username_locked_until'] = time.time() + 600
                        st.error('Too many failed attempts. Login disabled for 10 minutes.')
                    else:
                        st.error(f'User not found. {attempts_left} attempt(s) left.')
                else:
                    id, user_name, user_hash, user_email, *_ = user

                    if is_valid_hash(login_password, user_hash):
                       #after login reset failed attempts to 0
                        st.session_state['username_attempts'] = 0
                        st.session_state['username_locked_until'] = None
                        setfailed_attempts(conn, user_name, 0, 0)
                        
                        setlast_login(conn, user_name)
                        st.session_state['logged_in'] = True
                        st.session_state['username'] = user_name
                        st.success(f'Welcome back, {user_name}!')
                        st.switch_page("pages/Dashboard.py")
                    else:
                        st.session_state['username_attempts'] += 1
                        
                        if st.session_state['username_attempts'] >= 3:
                            st.session_state['username_locked_until'] = time.time() + 600
                            #sync database  to locked state
                            setfailed_attempts(conn, user_name, 3, time.time() + 600)
                            
                            subject = "⚠️ Security Alert: Account Locked"
                            body = f"Hello {user_name},\n\nYour account access has been restricted on this device for 10 minutes due to 3 failed login attempts."
                            send_system_email(user_email, subject, body)
                            st.error('Too many failed attempts. Login disabled for 10 minutes. A security email has been sent.')
                        else:
                            # sync database to current failed attempts
                            setfailed_attempts(conn, user_name, st.session_state['username_attempts'], 0)
                            attempts_left = 3 - st.session_state['username_attempts']
                            st.error(f'Incorrect password. {attempts_left} attempt(s) left.')

    if st.button("Forgot Password?"):
        st.session_state['from_login'] = True
        st.switch_page("pages/ForgotPassword.py")

with tab_register:
    #if the user wants to edit their registration details during agreeing terms and conditions, prefill the fields with the pending user data
    editing = st.session_state.get("editing_registration", False)
    pending = st.session_state.get("pending_user")
    prefill_username = pending["username"] if editing and pending else ""
    prefill_email = pending["email"] if editing and pending else ""

    if editing:
        st.info("✏️ Editing your registration details. Update the fields and click Register again to review the terms.")
        st.session_state["editing_registration"] = False
#
    register_username = st.text_input("New Username", value=prefill_username, key="register_username")
    if register_username and get_user(conn, register_username):
        if not (pending and register_username == pending.get("username")):
            st.error('Username already taken.')
    if register_username and len(register_username) < 8:
        st.warning("Username should be at least 8 characters.")
#if email already in use then it will ask the user to enter a different email address
    register_email = st.text_input("New Email", value=prefill_email, key="register_email")
    email_taken = False
    if register_email:
        with open('DATA/users.txt', 'r', encoding="utf-8") as f:
            users = f.readlines()
        email_taken = any(user.strip().split(',')[1] == register_email for user in users)
        if email_taken and pending and register_email == pending.get("email"):
            email_taken = False
        if email_taken:
            st.error('Email already registered.')
#collects the birthdate of the user and checks if they are at least 13 years old to register
    st.write("**Birthdate**")
    prefill_day, prefill_month_name, prefill_year = None, None, None
    if editing and pending and pending.get("birthdate"):
        try:
            saved_date = date.fromisoformat(pending["birthdate"])
            prefill_day, prefill_year = saved_date.day, saved_date.year
            month_names = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
            prefill_month_name = month_names[saved_date.month - 1]
        except: pass
#different months and days are displayed in the dropdown for the user to select their birthdate
    col_day, col_month, col_year = st.columns(3)
    months = {"January": 1, "February": 2, "March": 3, "April": 4, "May": 5, "June": 6, "July": 7, "August": 8, "September": 9, "October": 10, "November": 11, "December": 12}

    with col_day:
        day_options = [None] + list(range(1, 32))
        day_index = day_options.index(prefill_day) if prefill_day in day_options else 0
        day = st.selectbox("Day", options=day_options, index=day_index, format_func=lambda x: "Select" if x is None else str(x), key="birth_day")

    with col_month:
        month_options = [None] + list(months.keys())
        month_index = month_options.index(prefill_month_name) if prefill_month_name in month_options else 0
        month_name = st.selectbox("Month", options=month_options, index=month_index, format_func=lambda x: "Select" if x is None else x, key="birth_month")

    with col_year:
        current_year = date.today().year
        year_options = [None] + list(range(current_year, 1899, -1))
        year_index = year_options.index(prefill_year) if prefill_year in year_options else 0
        year = st.selectbox("Year", options=year_options, index=year_index, format_func=lambda x: "Select" if x is None else str(x), key="birth_year")

    birthdate, age = None, None
    if day and month_name and year:
        #if they are under 13 years old, they will not be able to register and an error message will be displayed
        try:
            birthdate = date(year, months[month_name], day)
            today = date.today()
            age = today.year - birthdate.year - ((today.month, today.day) < (birthdate.month, birthdate.day))
            if age < 13: st.error("You must be at least 13 years old to register.")
        except: st.error("Invalid date selected.")
#ask the user to enter their strong password and confirm it or they can also generate a strong password for them.
    col1, col2 = st.columns(2)
    with col1:
        register_password = st.text_input("New Password", type="password", key="register_password_input", value=st.session_state['register_password'])
        if register_password and len(register_password) < 8: st.warning("Password should be at least 8 characters.")
    with col2:
        st.write(""); st.write("")
        if st.button("Generate Strong Password"):
            chars = string.ascii_letters + string.digits + '!@#$%^&*'
            generated = ''.join(random.choices(chars, k=12))
            st.session_state['register_password'] = generated
            st.rerun()

    if st.session_state['register_password']:
        st.info(f"Generated password: `{st.session_state['register_password']}`")

    confirm_password = st.text_input("Confirm Password", type="password", key="confirm_password")
    if confirm_password and register_password:
        if register_password.strip() == confirm_password.strip(): st.success("Passwords match!")
        else: st.error("Passwords do not match.")

    if register_password:
        strength = check_password_strength(register_password)
        if strength == 'Weak': st.error(f'Strength: {strength}')
        elif strength == 'Medium': st.warning(f'Strength: {strength}')
        else: st.success(f'Strength: {strength}')

    if st.button("Register"):
        password_to_use = register_password.strip() if register_password else ""
        confirm_to_use = confirm_password.strip() if confirm_password else ""
        username_taken = get_user(conn, register_username) and not (pending and register_username == pending.get("username"))

        if not register_username or not register_email or not password_to_use: st.error('Fill in all fields.')
        elif len(register_username) < 8: st.error('Username must be 8+ chars.')
        elif password_to_use != confirm_to_use: st.error("Passwords match error.")
        elif check_password_strength(password_to_use) != 'Strong': st.error('Need Strong password.')
        elif username_taken: st.error('Taken.')
        elif not birthdate or age < 13: st.error('Age error.')
        else:
            #hashing the strong password the users entered
            hashed_password = generate_hash(password_to_use)
            st.session_state['pending_user'] = {'username': register_username, 'email': register_email, 'password': hashed_password, 'birthdate': birthdate.isoformat()}
            st.session_state['register_password'] = ''
            st.switch_page("pages/terms.py")

with tab_admin:
    #lock the admin after 3 wrong attempts
    if not st.session_state['admin_logged_in']:
        st.subheader("🔐 Admin Login")
        admin_is_locked = False
        if st.session_state['admin_locked_until']:
            remaining = st.session_state['admin_locked_until'] - time.time()
            if remaining > 0:
                mins, secs = int(remaining // 60), int(remaining % 60)
                st.error(f'Admin panel locked. Try again in {mins} min {secs} sec.')
                admin_is_locked = True
            else:
                st.session_state['admin_locked_until'] = None
                st.session_state['admin_attempts'] = 0

        if not admin_is_locked:
            admin_username = st.text_input("Admin Username", key="admin_username")
            admin_password = st.text_input("Admin Password", type="password", key="admin_password")
            if st.button("Admin Login"):
                if not admin_username or not admin_password:
                    st.error('Please enter both username and password.')
                elif admin_username != ADMIN_USERNAME or admin_password != ADMIN_PASSWORD:
                    st.session_state['admin_attempts'] += 1
                    if st.session_state['admin_attempts'] >= 3:
                        st.session_state['admin_locked_until'] = time.time() + 600
                        st.error('Admin panel locked for 10 minutes.')
                    else:
                        st.error(f'Invalid credentials. {3 - st.session_state["admin_attempts"]} attempt(s) left.')
                else:
                    st.session_state['admin_logged_in'] = True
                    st.switch_page("pages/Admin.py")
    else:
        st.switch_page("pages/Admin.py")