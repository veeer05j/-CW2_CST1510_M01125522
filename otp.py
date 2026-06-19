import random
import smtplib
import time
store_otp = {}
from email.message import EmailMessage
def get_email_from_name(name):
    with open('DATA/users.txt', 'r') as f:
        users = f.readlines()
    for user in users:
        user_name, user_email, user_hash = user.strip().split(',')
        if user_name == name:
            return user_email
    return None
def send_otp(name):
    email = get_email_from_name(name)  # fetches email automatically
    if not email:
        print('User not found.')
        return
    otp = ''
    for i in range (6):
       otp += str(random.randint(0, 9))
    store_otp[email] = {
        "otp" : otp,
        "expiry" : time.time() + 300


    }

    message = EmailMessage()
    message['From'] = 'aigtp@gmail.com'
    message['To'] = email
    message['Subject'] = 'Your OTP'
    message.set_content(f'Hello {name},\n\nYour OTP is: {otp}\nExpires in 5 minutes. Do not share it.')

    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
        server.login('aigpt066@gmail.com', 'pxfx jqwj gygq igby')
        server.sendmail('aigpt066@gmail.com', email, message.as_string())
    print('OTP sent to your email. Please do check in spams if not found in inbox.\nThank you!')
    return otp
def verify_otp(name, usergiven_otp):
    email = get_email_from_name(name)
    record = store_otp.get(email)

    if not record:
        print('No OTP was sent.')
        return False
    if time.time() > record['expiry']:
        del store_otp[email]
        print('OTP has expired.')
        return False
    if usergiven_otp != record['otp']:
        print('Incorrect OTP.')
        return False

    del store_otp[email]  # OTP used, delete it
    return True