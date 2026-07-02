import streamlit as st
import random
import string
from hashing import generate_hash, check_password_strength
from otp import send_otp, verify_otp
from app_model.users import get_user
from app_model.db import get_connection

st.set_page_config(
    page_title="Forgot Password",
    page_icon="🔑",
    layout="wide")

st.title("🔑 Forgot Password")

if 'from_login' not in st.session_state:
    st.session_state['from_login'] = False

if not st.session_state['from_login']:
    st.error('Access denied. Please go to the login page first.')
    if st.button("Go to Login Page"):
        st.switch_page("home.py")
    st.stop()

conn = get_connection()

if 'otp_sent' not in st.session_state:
    st.session_state['otp_sent'] = False

if 'otp_verified' not in st.session_state:
    st.session_state['otp_verified'] = False

if 'reset_username' not in st.session_state:
    st.session_state['reset_username'] = ''

if 'reset_password_value' not in st.session_state:
    st.session_state['reset_password_value'] = ''

def generate_password():
    chars = string.ascii_letters + string.digits + '!@#$%^&*'
    while True:
        password = ''.join(random.choices(chars, k=12))
        if (any(c.isupper() for c in password) and
            any(c.islower() for c in password) and
            any(c.isdigit() for c in password) and
            any(c in '!@#$%^&*' for c in password)):
            return password
    

if not st.session_state['otp_sent']:
    st.subheader("Step 1: Enter your username")
    username = st.text_input("Username", key="reset_username_input")

    if st.button("Send OTP"):
        if not username:
            st.error('Please enter your username.')
        else:
            user = get_user(conn, username)
            if not user:
                st.error('User not found.')
            else:
                send_otp(username)
                st.session_state['otp_sent'] = True
                st.session_state['reset_username'] = username
                st.success('OTP sent! Please check your email.')
                st.rerun()

    if st.button("Go to Login Page"):
        st.session_state['from_login'] = False
        st.switch_page("home.py")

elif st.session_state['otp_sent'] and not st.session_state['otp_verified']:
    st.subheader("Step 2: Enter the OTP sent to your email")
    otp_input = st.text_input("OTP", key="otp_input")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Verify OTP"):
            if not otp_input:
                st.error('Please enter the OTP.')
            elif verify_otp(st.session_state['reset_username'], otp_input):
                st.session_state['otp_verified'] = True
                st.success('OTP verified!')
                st.rerun()
            else:
                st.error('Incorrect or expired OTP.')
    with col2:
        if st.button("Resend OTP"):
            send_otp(st.session_state['reset_username'])
            st.success('OTP resent!')

    if st.button("Go to Login Page"):
        st.session_state['from_login'] = False
        st.session_state['otp_sent'] = False
        st.session_state['otp_verified'] = False
        st.session_state['reset_username'] = ''
        st.switch_page("home.py")

elif st.session_state['otp_verified']:
    st.subheader("Step 3: Set your new password")

    col1, col2 = st.columns(2)
    with col1:
        new_password = st.text_input("New Password", type="password",
                                     key="new_reset_password")
    with col2:
        st.write("")
        st.write("")
        if st.button("Generate Strong Password"):
            generated = generate_password()
            st.session_state['reset_password_value'] = generated
            st.rerun()

    if st.session_state['reset_password_value']:
        st.info(f'Generated password: `{st.session_state["reset_password_value"]}` — copy and paste it into the field above!')

    password_to_check = new_password or st.session_state['reset_password_value']
    if password_to_check:
        strength = check_password_strength(password_to_check)
        if strength == 'Weak':
            st.error(f'Password strength: {strength} — must be Strong.')
        elif strength == 'Medium':
            st.warning(f'Password strength: {strength} — must be Strong.')
        else:
            st.success(f'Password strength: {strength}')

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Reset Password"):
            password_to_use = new_password or st.session_state['reset_password_value']
            if not password_to_use:
                st.error('Please enter or generate a password.')
            elif check_password_strength(password_to_use) != 'Strong':
                st.error('Password must be Strong.')
            else:
                new_hash = generate_hash(password_to_use)
                name = st.session_state['reset_username']

                cur = conn.cursor()
                cur.execute('UPDATE users SET password_hash = ? WHERE username = ?', (new_hash, name))
                conn.commit()

                with open('DATA/users.txt', 'r') as f:
                    users = f.readlines()
                updated = []
                for user in users:
                    parts = user.strip().split(',')
                    if parts[0] == name:
                        updated.append(f'{parts[0]},{parts[1]},{new_hash}\n')
                    else:
                        updated.append(user)
                with open('DATA/users.txt', 'w') as f:
                    f.writelines(updated)

                st.session_state['otp_sent'] = False
                st.session_state['otp_verified'] = False
                st.session_state['reset_username'] = ''
                st.session_state['reset_password_value'] = ''
                st.session_state['from_login'] = False

                st.success('Password reset successful! Please log in again.')
                st.switch_page("home.py")

    with col2:
        if st.button("Go to Login Page"):
            st.session_state['from_login'] = False
            st.session_state['otp_sent'] = False
            st.session_state['otp_verified'] = False
            st.session_state['reset_username'] = ''
            st.session_state['reset_password_value'] = ''
            st.switch_page("home.py")