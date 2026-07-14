import random
import smtplib
import time
import streamlit as st
from email.message import EmailMessage


store_otp = {}

def get_email_fromname(name):
    """Fetches user email from the text database"""
    try:
        with open('DATA/users.txt', 'r', encoding="utf-8") as f:
            users = f.readlines()
        for user in users:
            
            parts = user.strip().split(',')
            if len(parts) >= 2:
                user_name, user_email = parts[0], parts[1]
                if user_name == name:
                    return user_email
    except FileNotFoundError:
        return None
    return None

def send_otp(name):
    """Generates and sends a 6-digit OTP for password reset"""
    email = get_email_fromname(name)
    if not email:
        return None
    
   
    otp = "".join([str(random.randint(0, 9)) for _ in range(6)])

    store_otp[email] = {
        "otp": otp,
        "expiry": time.time() + 300
    }

    # 3. Create and Send Email
    message = EmailMessage()
    message['From'] = st.secrets["EMAIL_USER"]
    message['To'] = email
    message['Subject'] = 'Your One-Time Password (OTP)'
    message.set_content(f'Hello {name},\n\nYour OTP is: {otp}\n\nThis code expires in 5 minutes. Do not share it with anyone.')

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(st.secrets["EMAIL_USER"], st.secrets["EMAIL_PASS"])
            server.sendmail(st.secrets["EMAIL_USER"], email, message.as_string())
        return otp
    except Exception as e:
        st.error(f"Failed to send email: {e}")
        return None

def verify_otp(name, usergiven_otp):
    """Checks if the provided OTP is valid and not expired"""
    email = get_email_fromname(name)
    record = store_otp.get(email)

    if not record:
        return False
    if time.time() > record['expiry']:
        del store_otp[email]
        return False
    if usergiven_otp != record['otp']:
        return False

    del store_otp[email] 
    return True

def send_system_email(email, subject, body):
    """General function to send system notifications (Welcome, Lockout, etc.)"""
    message = EmailMessage()
    message['From'] = f"System Admin <{st.secrets['EMAIL_USER']}>"
    message['To'] = email
    message['Subject'] = subject
    message.set_content(body)

    try:
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(st.secrets["EMAIL_USER"], st.secrets["EMAIL_PASS"])
            server.sendmail(st.secrets["EMAIL_USER"], email, message.as_string())
        return True
    except Exception:
        return False