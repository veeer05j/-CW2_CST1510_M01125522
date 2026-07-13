import streamlit as st
import time
import random
import string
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

# ==========================================
# Session state initialization
# ==========================================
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

# ==========================================
# LOGIN TAB
# ==========================================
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
                id, user_name, user_hash, user_email, *_ = user

                failed_attempts, locked_until = getfailed_attempts(conn, user_name)

                if locked_until and locked_until > time.time():
                    remaining = locked_until - time.time()
                    mins = int(remaining // 60)
                    secs = int(remaining % 60)
                    st.error(f'Account locked. Try again in {mins} min {secs} sec.')
                    st.stop()

                if is_valid_hash(login_password, user_hash):
                    setfailed_attempts(conn, user_name, 0, 0)
                    setlast_login(conn, user_name)
                    st.session_state['logged_in'] = True
                    st.session_state['username'] = user_name
                    st.success(f'Welcome back, {user_name}!')
                    st.switch_page("pages/Dashboard.py")
                else:
                    new_attempts = failed_attempts + 1
                    if new_attempts >= 3:
                        setfailed_attempts(conn, user_name, new_attempts, time.time() + 600)
                        st.error('Too many failed attempts. Account locked for 10 minutes.')
                    else:
                        setfailed_attempts(conn, user_name, new_attempts)
                        attempts_left = 3 - new_attempts
                        st.error(f'Incorrect password. {attempts_left} attempt(s) left.')

    if st.button("Forgot Password?"):
        st.session_state['from_login'] = True
        st.switch_page("pages/ForgotPassword.py")

# ==========================================
# REGISTER TAB
# ==========================================
with tab_register:
    # ✅ Check if user is coming back to edit their details
    editing = st.session_state.get("editing_registration", False)
    pending = st.session_state.get("pending_user")

    # Pre-fill values if editing
    prefill_username = pending["username"] if editing and pending else ""
    prefill_email = pending["email"] if editing and pending else ""

    if editing:
        st.info("✏️ Editing your registration details. Update the fields and click Register again to review the terms.")
        # Clear the flag so it doesn't stay in edit mode forever
        st.session_state["editing_registration"] = False

    # ---------- Username ----------
    register_username = st.text_input(
        "New Username",
        value=prefill_username,
        key="register_username"
    )
    if register_username and get_user(conn, register_username):
        # Skip "taken" error if it's the same username the user is editing
        if not (pending and register_username == pending.get("username")):
            st.error('Username already taken.')
    if register_username and len(register_username) < 8:
        st.warning("Username should be at least 8 characters.")

    # ---------- Email ----------
    register_email = st.text_input(
        "New Email",
        value=prefill_email,
        key="register_email"
    )
    email_taken = False
    if register_email:
        with open('DATA/users.txt', 'r') as f:
            users = f.readlines()
        email_taken = any(user.strip().split(',')[1] == register_email for user in users)
        # Skip "taken" error if it's the same email the user is editing
        if email_taken and pending and register_email == pending.get("email"):
            email_taken = False
        if email_taken:
            st.error('Email already registered.')

    # ---------- Birthdate (Day / Month / Year dropdowns) ----------
    st.write("**Birthdate**")

    # ✅ Pre-fill birthdate from pending_user if editing
    prefill_day = None
    prefill_month_name = None
    prefill_year = None

    if editing and pending and pending.get("birthdate"):
        try:
            saved_date = date.fromisoformat(pending["birthdate"])
            prefill_day = saved_date.day
            prefill_year = saved_date.year
            month_names = ["January", "February", "March", "April", "May", "June",
                           "July", "August", "September", "October", "November", "December"]
            prefill_month_name = month_names[saved_date.month - 1]
        except (ValueError, TypeError):
            pass

    col_day, col_month, col_year = st.columns(3)

    months = {
        "January": 1, "February": 2, "March": 3, "April": 4,
        "May": 5, "June": 6, "July": 7, "August": 8,
        "September": 9, "October": 10, "November": 11, "December": 12
    }

    with col_day:
        day_options = [None] + list(range(1, 32))
        day_index = day_options.index(prefill_day) if prefill_day in day_options else 0
        day = st.selectbox(
            "Day",
            options=day_options,
            index=day_index,
            format_func=lambda x: "Select" if x is None else str(x),
            key="birth_day"
        )

    with col_month:
        month_options = [None] + list(months.keys())
        month_index = month_options.index(prefill_month_name) if prefill_month_name in month_options else 0
        month_name = st.selectbox(
            "Month",
            options=month_options,
            index=month_index,
            format_func=lambda x: "Select" if x is None else x,
            key="birth_month"
        )

    with col_year:
        current_year = date.today().year
        year_options = [None] + list(range(current_year, 1899, -1))
        year_index = year_options.index(prefill_year) if prefill_year in year_options else 0
        year = st.selectbox(
            "Year",
            options=year_options,
            index=year_index,
            format_func=lambda x: "Select" if x is None else str(x),
            key="birth_year"
        )

    # Validate and calculate age only if all 3 dropdowns are filled
    birthdate = None
    age = None

    if day and month_name and year:
        month = months[month_name]
        try:
            birthdate = date(year, month, day)
            today = date.today()
            age = today.year - birthdate.year - ((today.month, today.day) < (birthdate.month, birthdate.day))
            if age < 13:
                st.error("You must be at least 13 years old to register.")
        except ValueError:
            st.error("Invalid date selected (e.g., Feb 30). Please choose a valid date.")
            birthdate = None

    # ---------- Password ----------
    col1, col2 = st.columns(2)
    with col1:
        register_password = st.text_input(
            "New Password",
            type="password",
            key="register_password_input",
            value=st.session_state['register_password']
        )
        if register_password and len(register_password) < 8:
            st.warning("Password should be at least 8 characters.")
        if register_password and len(register_password) > 256:
            st.error("Password too long. Must be 256 characters or less.")

    with col2:
        st.write("")
        st.write("")
        if st.button("Generate Strong Password"):
            chars = string.ascii_letters + string.digits + '!@#$%^&*'
            while True:
                generated = ''.join(random.choices(chars, k=12))
                if (any(c.isupper() for c in generated) and
                    any(c.islower() for c in generated) and
                    any(c.isdigit() for c in generated) and
                    any(c in '!@#$%^&*' for c in generated)):
                    break
            st.session_state['register_password'] = generated
            st.rerun()

    if st.session_state['register_password']:
        st.info(f"Generated password: `{st.session_state['register_password']}` — copy and paste it into the field above!")

    # ---------- Confirm Password ----------
    confirm_password = st.text_input("Confirm Password", type="password", key="confirm_password")

    # Live password match check
    if confirm_password and register_password:
        if register_password.strip() == confirm_password.strip():
            st.success("Passwords match!")
        else:
            st.error("Passwords do not match.")

    # Password strength check
    if register_password:
        strength = check_password_strength(register_password)
        if strength == 'Weak':
            st.error(f'Password strength: {strength} — must be Strong to register.')
        elif strength == 'Medium':
            st.warning(f'Password strength: {strength} — must be Strong to register.')
        else:
            st.success(f'Password strength: {strength}')

    if editing:
        st.caption("🔒 Please re-enter your password for security.")


    # ---------- Register Button ----------
    if st.button("Register"):
        password_to_use = register_password.strip() if register_password else ""
        confirm_to_use = confirm_password.strip() if confirm_password else ""

        # Re-check username availability (ignore if editing same username)
        username_taken = False
        if get_user(conn, register_username):
            if not (pending and register_username == pending.get("username")):
                username_taken = True

        # Re-check email availability (ignore if editing same email)
        email_conflict = False
        try:
            with open('DATA/users.txt', 'r') as f:
                users = f.readlines()
            email_conflict = any(user.strip().split(',')[1] == register_email for user in users)
            if email_conflict and pending and register_email == pending.get("email"):
                email_conflict = False
        except FileNotFoundError:
            email_conflict = False

        if not register_username or not register_email or not password_to_use:
            st.error('Please fill in all fields.')
        elif len(register_username) < 8:
            st.error('Username must be at least 8 characters.')
        elif len(password_to_use) < 8:
            st.error('Password must be at least 8 characters.')
        elif len(password_to_use) > 256:
            st.error('Password too long. Please use a password with 256 characters or less.')
        elif password_to_use != confirm_to_use:
            st.error("Passwords do not match.")
        elif check_password_strength(password_to_use) != 'Strong':
            st.error('Password must be Strong to register.')
        elif username_taken:
            st.error('Username already taken.')
        elif email_conflict:
            st.error('Email already registered.')
        elif not birthdate:
            st.error('Please select your birthdate.')
        elif age < 13:
            st.error('You must be at least 13 years old to register.')
        else:
            # ✅ Hash the password ONCE here
            hashed_password = generate_hash(password_to_use)

            # ✅ Store in pending_user (DO NOT save to DB yet)
            st.session_state['pending_user'] = {
                'username': register_username,
                'email': register_email,
                'password': hashed_password,
                'birthdate': birthdate.isoformat()  # ✅ Save as ISO string for pre-fill
            }
            st.session_state['register_password'] = ''
            # ✅ Redirect to terms — registration completes only after acceptance
            st.switch_page("pages/terms.py")

# ==========================================
# ADMIN TAB
# ==========================================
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