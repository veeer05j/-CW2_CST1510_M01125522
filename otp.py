import random
import smtplib
from email.message import EmailMessage
def get_email_from_name(name):
    with open('users.txt', 'r') as f:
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
print(otp)