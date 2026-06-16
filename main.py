import random
import bcrypt
from otp import send_otp, verify_otp

def generate_hash(psw):
    byte_psw = psw.encode('utf-8')
    salt = bcrypt.gensalt()
    hash = bcrypt.hashpw(byte_psw, salt)
    return hash.decode('utf-8')

def is_valid_hash(psw, hash):
    hash_ = hash.encode('utf-8')
    byte_psw = psw.encode('utf-8')
    return bcrypt.checkpw(byte_psw, hash_)

def check_password_strength(password):
    length = len(password) >= 8
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(c in '!@#$%^&*()_+-=[]{}|;:,.<>?' for c in password)

    score = sum([length, has_upper, has_lower, has_digit, has_special])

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

def register_user():
    while True:
        name = input('Enter your name: > ')
        with open('users.txt', 'r') as f:
            users = f.readlines()
        taken = any(user.strip().split(',')[0] == name for user in users)
        if taken:
            print('Username already taken, please choose another one.')
        else:
            break

    email = input('Enter your email: > ')

    while True:
        print('1. Enter my own password\n2. Generate a strong password')
        choice = input(': > ')
        if choice == '1':
            password = input('Enter your password: > ')
            strength = check_password_strength(password)
            print(f'Password strength: {strength}')
            if strength == 'Weak':
                print('Password too weak, please choose a stronger one.')
                continue
            break
        elif choice == '2':
            password = generate_password()
            print(f'Generated password: {password}')
            print('Make sure to save it somewhere safe!')
            break

    hash_password = generate_hash(password)
    with open('users.txt', 'a') as f:
        f.write(f'{name},{email},{hash_password}\n')
    print('User successfully registered!')

def forgot_password():
    name = input('Enter your name: > ')
    send_otp(name)
    user_otp = input('Enter the OTP: > ')
    if verify_otp(name, user_otp):
        new_password = input('Enter your new password: > ')
        new_hash = generate_hash(new_password)
        with open('users.txt', 'r') as f:
            users = f.readlines()
        updated = []
        for user in users:
            user_name, user_email, user_hash = user.strip().split(',')
            if user_name == name:
                updated.append(f'{user_name},{user_email},{new_hash}\n')
            else:
                updated.append(user)
        with open('users.txt', 'w') as f:
            f.writelines(updated)
        print('Password reset successful!')
    else:
        print('Incorrect or expired OTP.')

def login_user():
    name = input('Enter your name: > ')
    password = input('Enter your password: > ')
    with open('users.txt', 'r') as f:
        users = f.readlines()
    for user in users:
        user_name, user_email, user_hash = user.strip().split(',')
        if name == user_name and is_valid_hash(password, user_hash):
            return True

    print('Incorrect login.')
    choice = input('Forgot your password? (y/n): > ')
    if choice == 'y':
        forgot_password()
    return False

def main():
    while True:
        print('1. To Register\n2. To Log in\n3. To Exit')
        choice = input(': > ')
        if choice == '1':
            register_user()
        elif choice == '2':
            if login_user():
                print('Login successful!')
        elif choice == '3':
            print('Goodbye!')
            break

if __name__ == '__main__':
    main()