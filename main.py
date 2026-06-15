from tkinter import *
root = Tk()
import bcrypt
def generate_hash(psw):
    byte_psw = psw.encode('utf-8')
    salt = bcrypt.gensalt()
    hash = bcrypt.hashpw(byte_psw, salt)
    return hash.decode('utf-8')

#checking if the hash is valid for the password
def is_valid_hash(psw, hash):
    hash_ = hash.encode('utf-8')
    byte_psw = psw.encode('utf-8')
    is_valid = bcrypt.checkpw(byte_psw, hash_)
    return is_valid
def register_user():
  name = input('Enter your name: > ')
  email = input('Enter your email: > ')
  password = input('Enter your password: > ')
  hash_password = generate_hash(password)
  with open('users.txt', 'a') as f:
    f.write(f'{name},{email},{hash_password}\n')
  print('User successfully registered!')

def login_user():
  name = input('Enter your name: > ')
  password = input('Enter your password: > ')
  with open('users.txt', 'r') as f:
   users = f.readlines()
  for user in users:
    user_name, user_email, user_hash = user.strip().split(',')
    if name == user_name and is_valid_hash(password, user_hash):
      return True
  return False

def main():
    while True:
      print('1. To Register\n2. To Log in\n3. To Exit')
      choice = input(': > ')
      if choice == '1':
        register_user()
      elif choice == '2':
         print('Login successful!' if login_user() else 'Incorrect login.')
      elif choice == '3':
         print('Goodbye!');
         break   
if __name__ == '__main__':
    main()
def forgot_password():
    print("Forgot Password clicked")

Button(root, text="Forgot Password?", command=forgot_password).pack()
