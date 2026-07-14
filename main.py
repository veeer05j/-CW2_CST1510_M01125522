import random
from hashing import is_valid_hash, generate_hash,check_password_strength
import time
from datetime import datetime, timedelta
from otp import send_otp, verify_otp
import sqlite3
import pandas as pd
from app_model.db import get_connection
from app_model.users import add_user, get_user, get_all_users, delete_user, update_user
login_attempts = {}
last_login = {}



#if the user doesnt want to enter their own password, this function will generate a strong password for them
def generate_password():
    import string
    chars = string.ascii_letters + string.digits + '!@#$%^&*'
    return ''.join(random.choices(chars, k=12))
#registering a new user and if they successfully register, their information will be stored in the database 
#and they will be sent an email confirming that
def register_user(conn):
    while True:
        name = input('Enter your name: > ')
        if get_user(conn, name):             
            print('Username already taken, please choose another one.')
        else:
            break

    while True:
        email = input('Enter your email: > ')
        with open('DATA/users.txt', 'r') as f:
            users = f.readlines()
        taken = any(user.strip().split(',')[1] == email for user in users)
        #if the email is already registered, the user will be asked to use another email
        if taken:
            print('Email already registered, please use another one.')
        else:
            break
    while True:
        print('1. Enter my own password\n2. Generate a strong password')
        choice = input(': > ')
        if choice == '1':
            password = input('Enter your password: > ')
            if len(password) > 256:
                print('Password too long. Please use a password with 256 characters or less.')
                continue
            #it will check the strength of the password and if it is not strong,
            #  the user will be asked to enter a new password until the password is not strong.
            strength = check_password_strength(password)
            print(f'Password strength: {strength}')
            if strength != 'Strong':
                print(f'Password is {strength}. It must be strong to proceed.')
                print('Tip: Use 8+ characters with uppercase, lowercase, numbers and symbols.')
                continue
            break
        elif choice == '2':
            password = generate_password()
            print(f'Generated password: {password}')
            print('Make sure to save it somewhere safe!')
            break
        else:
            print('Invalid choice, please enter 1 or 2.')
# the password will be hashed so noone can access it apart from the user
    hash_password = generate_hash(password)
    add_user(conn, name, email, hash_password)
    print('User successfully registered!')
#if the user when logging in does not remember their password, they can reset it by entering their name and then they will be sent an OTP to verify their identity
def forgot_password(name=None):
    if name is None:
        name = input('Enter your name: > ')

    with open('DATA/users.txt', 'r') as f:
        users = f.readlines()
    user_exists = any(user.strip().split(',')[0] == name for user in users)
    if not user_exists:
        print('User not found.')
        return

    send_otp(name)
    user_otp = input('Enter the OTP: > ')
    if verify_otp(name, user_otp):
        while True:
            print('1. Enter my own password\n2. Generate a strong password')
            choice = input(': > ')
            if choice == '1':
                new_password = input('Enter your new password: > ')
                strength = check_password_strength(new_password)
                print(f'Password strength: {strength}')
                if strength != 'Strong':
                    print(f'Password is {strength}. It must be strong to proceed.')
                    print('Tip: Use 8+ characters with uppercase, lowercase, numbers and symbols.')
                    continue
                break
            elif choice == '2':
                new_password = generate_password()
                print(f'Generated password: {new_password}')
                print('Make sure to save it somewhere safe!')
                break
            else:
                print('Invalid choice, please enter 1 or 2.')

        new_hash = generate_hash(new_password)
        with open('DATA/users.txt', 'r') as f:
            users = f.readlines()
        updated = []
        for user in users:
            user_name, user_email, user_hash = user.strip().split(',')
            if user_name == name:
                updated.append(f'{user_name},{user_email},{new_hash}\n')
            else:
                updated.append(user)
        with open('DATA/users.txt', 'w') as f:
            f.writelines(updated)
        print('Password reset successful!')
    else:
        print('Incorrect or expired OTP.')
# if the user enters the wrong password or wrong username too many times, their account will be locked for 10 minutes
def login_user(conn):
    total_wrong_name_attempts = 0
    while True:
        name = input('Enter your name: > ')
        user = get_user(conn, name)

        if not user:
            total_wrong_name_attempts += 1
            attempts_left = 3 - total_wrong_name_attempts
            if total_wrong_name_attempts >= 3:
                print('Too many failed attempts. Account locked for 10 minutes.')
                time.sleep(600)
                return False
            else:
                print(f'User not found. {attempts_left} attempt(s) left.')
        else:
            break

    if name in login_attempts:
        attempts, lockout_time = login_attempts[name]
        if attempts >= 3:
            remaining = lockout_time - time.time()
            if remaining > 0:
                mins = int(remaining // 60)
                secs = int(remaining % 60)
                print(f'Account locked. Try again in {mins} min {secs} sec.')
                return False
            else:
                del login_attempts[name]

    while True:
        password = input('Enter your password: > ')
        id, user_name, user_hash, user_email = get_user(conn, name)
        print(f'Welcome back, {user_name}!')
        if name == user_name and is_valid_hash(password, user_hash):
                login_attempts.pop(name, None)
                last_login[name] = datetime.now()
                return True

        if name in login_attempts:
            attempts, _ = login_attempts[name]
            new_attempts = attempts + 1
        else:
            new_attempts = 1

        if new_attempts >= 3:
            login_attempts[name] = (new_attempts, time.time() + 600)
            print('Too many failed attempts. Account locked for 10 minutes.')
            return False
        else:
            login_attempts[name] = (new_attempts, time.time() + 600)
            attempts_left = 3 - new_attempts
            print(f'Incorrect login. {attempts_left} attempt(s) left.')

            while True:
                print('1. Try again\n2. Forgot password')
                choice = input(': > ')
                if choice == '1':
                    break
                elif choice == '2':
                    forgot_password(name)
                    return False
                else:
                    print('Invalid choice, please enter 1 or 2.')
#credentials for admin who can control and view everything
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'Admin@1234'

def admin_login():
    attempts = 0
    while True:
        print('\n--- Admin Login ---')
        username = input('Admin username: > ')
        if username != ADMIN_USERNAME:
            attempts += 1
            print(f'Invalid username. {3 - attempts} attempt(s) left.')
            if attempts >= 3:
                print('Too many failed attempts. Admin panel locked for 10 minutes.')
                time.sleep(600)
                return False
            continue
        password = input('Admin password: > ')
        if password != ADMIN_PASSWORD:
            attempts += 1
            print(f'Invalid password. {3 - attempts} attempt(s) left.')
            if attempts >= 3:
                print('Too many failed attempts. Admin panel locked for 10 minutes.')
                time.sleep(600)
                return False
            continue
        print('Admin login successful!')
        return True
#it gets the status of a user where he is online or offline based on the last time they logged in
def admin_get_user_status(user_name):
    if user_name in last_login:
        days_inactive = (datetime.now() - last_login[user_name]).days
        if days_inactive >= 3:
            return 'Offline'
        return 'Online'
    return 'Offline'
#he can see all the users, their email, status and how many times they have tried to log in
def admin_view_all_users(conn):
    users = get_all_users(conn)
    if not users:
        print('No users found.')
        return
    print(f'\n{"ID":<5} {"Username":<20} {"Email":<30} {"Status":<10} {"Login Attempts":<15}')
    print('-' * 80)
    for user in users:
        id, user_name, user_hash, user_email = user
        attempts = login_attempts.get(user_name, (0,))[0]
        status = admin_get_user_status(user_name)
        print(f'{id:<5} {user_name:<20} {user_email:<30} {status:<10} {attempts:<15}')
# he can delete a user.
def admin_delete_user(conn):
    admin_view_all_users(conn)
    name = input('\nEnter username to delete: > ')
    user = get_user(conn, name)
    if not user:
        print('User not found.')
        return
    confirm = input(f'Are you sure you want to delete "{name}"? (yes/no): > ')
    if confirm.lower() == 'yes':
        delete_user(conn, name)
        login_attempts.pop(name, None)
        last_login.pop(name, None)
        print(f'User "{name}" deleted successfully.')
    else:
        print('Deletion cancelled.')
#he can view the login attempts of all users and if they are locked or not
def admin_view_login_attempts(conn):
    users = get_all_users(conn)
    if not users:
        print('No users found.')
        return
    print(f'\n{"Username":<20} {"Failed Attempts":<20} {"Locked":<10}')
    print('-' * 50)
    for user in users:
        id, user_name, user_hash, user_email = user
        if user_name in login_attempts:
            attempts, lockout_time = login_attempts[user_name]
            locked = 'Yes' if attempts >= 3 and lockout_time > time.time() else 'No'
        else:
            attempts = 0
            locked = 'No'
        print(f'{user_name:<20} {attempts:<20} {locked:<10}')
#if a user has not logged in for 3 days, they will be considered offline and the admin can view them in this function
def admin_view_inactive_users(conn):
    users = get_all_users(conn)
    print(f'\n{"Username":<20} {"Last Login":<25} {"Status":<10}')
    print('-' * 55)
    for user in users:
        id, user_name, user_hash, user_email = user
        if user_name in last_login:
            last = last_login[user_name]
            days_inactive = (datetime.now() - last).days
            last_str = last.strftime('%Y-%m-%d %H:%M:%S')
            status = 'Offline' if days_inactive >= 3 else 'Online'
        else:
            last_str = 'Never'
            status = 'Offline'
        print(f'{user_name:<20} {last_str:<25} {status:<10}')
#the admin panel where the admin can choose what they want to do
def admin_panel(conn):
    if not admin_login():
        return
    while True:
        print('\n--- Admin Panel ---')
        print('1. View all users')
        print('2. Delete a user')
        print('3. View login attempts')
        print('4. View inactive users (offline status)')
        print('5. Exit admin panel')
        choice = input(': > ')
        if choice == '1':
            admin_view_all_users(conn)
        elif choice == '2':
            admin_delete_user(conn)
        elif choice == '3':
            admin_view_login_attempts(conn)
        elif choice == '4':
            admin_view_inactive_users(conn)
        elif choice == '5':
            print('Exiting admin panel.')
            break
        else:
            print('Invalid choice, please enter 1-5.')


#for the user to choose whether they want to register, log in, access the admin panel or exit the program
def main():
    conn = get_connection() 
    try:
        while True:
            print('1. To Register\n2. To Log in\n3. Admin Panel\n4. To Exit')
            choice = input(': > ')
            if choice == '1':
                register_user(conn)
            elif choice == '2':
                if login_user(conn):
                    print('Login successful!')
            elif choice == '3':
                admin_panel(conn)
            elif choice == '4':
                print('Goodbye!')
                break
            else:
                print('Invalid choice, please enter 1, 2, 3 or 4.')
    finally:
        conn.close()  

if __name__ == '__main__':
    main()