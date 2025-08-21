from flask_bcrypt import Bcrypt

bcrypt = Bcrypt()

# Example passwords to hash
admin_password = 'password01'
regular_user_password = '123456789'

# Hash passwords
hashed_admin_password = bcrypt.generate_password_hash(admin_password).decode('utf-8')
hashed_regular_user_password = bcrypt.generate_password_hash(regular_user_password).decode('utf-8')

print(f"Hashed admin password: {hashed_admin_password}")
print(f"Hashed regular user password: {hashed_regular_user_password}")
