import random
import bcrypt
import time
from otp import send_otp, verify_otp
import sqlite3
import pandas as pd
from app_model.db import conn
from app_model.users import add_user, get_user
login_attempts = {}

def generate_hash(psw):
    byte_psw = psw.encode('utf-8')
    salt = bcrypt.gensalt()
    hash = bcrypt.hashpw(byte_psw, salt)
    return hash.decode('utf-8')

def is_valid_hash(psw, hash):
    hash_ = hash.encode('utf-8')
    byte_psw = psw.encode('utf-8')
    is_valid = bcrypt.checkpw(byte_psw, hash_)
    return is_valid

def check_password_strength(password):
    length = len(password) >= 8
    upper = any(c.isupper() for c in password)
    lower = any(c.islower() for c in password)
    digit = any(c.isdigit() for c in password)
    special = any(c in '!@#$%^&*()_+-=[]{}|;:,.<>?' for c in password)
    score = sum([length, upper, lower, digit, special])
    if score <= 2:
        return 'Weak'
    elif score <= 4:
        return 'Medium'
    else:
        return 'Strong'

def generate_password():
    import string
    chars = string.ascii_letters + string.digits + '!@#$%^&*'
    return ''.join(random.choices(chars, k=12))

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

    hash_password = generate_hash(password)
    add_user(conn, name, email, hash_password)
    print('User successfully registered!')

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

def main():
    while True:
        print('1. To Register\n2. To Log in\n3. To Exit')
        choice = input(': > ')
        if choice == '1':
            register_user(conn)
        elif choice == '2':
            if login_user(conn):
                print('Login successful!')
        elif choice == '3':
            print('Goodbye!')
            break
        else:
            print('Invalid choice, please enter 1, 2 or 3.')

if __name__ == '__main__':
    main()















