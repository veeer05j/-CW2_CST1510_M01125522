import random
import smtplib
from email.message import EmailMessage 

otp = ''
for i in range (6):
    otp += str(random.randint(0, 9))
print(otp)
email = input('Enter your email: > ')