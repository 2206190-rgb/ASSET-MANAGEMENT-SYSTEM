from flask import Flask, render_template, request, redirect, url_for, flash
from flask_bcrypt import Bcrypt
import mysql.connector
from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required

app = Flask(__name__)
app.secret_key = 'your_secret_key'
bcrypt = Bcrypt(app)

# Flask-Login setup
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

class User(UserMixin):
    def __init__(self, id, username, role):
        self.id = id
        self.username = username
        self.role = role

    def is_authenticated(self):
        return True

    def is_active(self):
        return True

    def is_anonymous(self):
        return False

    def get_id(self):
        return str(self.id)

@login_manager.user_loader
def load_user(user_id):
    connection = create_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT id, username, role FROM users WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    cursor.close()
    connection.close()
    if user:
        return User(id=user[0], username=user[1], role=user[2])
    return None

# Database connection function
def create_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root1234",
        database="assetmanagement"
    )

# The home page route
@app.route('/')
def index():
    return render_template('index.html')

# Route for viewing data from a specific table
@app.route('/view/<table_name>')
@login_required
def view_data(table_name):
    try:
        connection = create_connection()
        cursor = connection.cursor()
        cursor.execute(f"SELECT * FROM {table_name}")
        data = cursor.fetchall()
        cursor.close()
        connection.close()
        return render_template('view.html', table_name=table_name, data=data)
    except mysql.connector.Error as err:
        flash(f"Error: {err}", "danger")
        return redirect(url_for('index'))

# Route for adding data to a specific table
@app.route('/add/<table_name>', methods=['GET', 'POST'])
@login_required
def add_data(table_name):
    if request.method == 'POST':
        emp_id = request.form['emp_id']
        name_and_designation = request.form['name_and_designation']
        date_of_issue = request.form['date_of_issue']
        asset_id = request.form['asset_id']
        serial_number = request.form['serial_number']
        rate = request.form['rate']
        gst = request.form['gst']
        department = request.form['department']

        try:
            connection = create_connection()
            cursor = connection.cursor()
            cursor.execute(
                f"INSERT INTO {table_name} (emp_id, name_and_designation, date_of_issue, asset_id, serial_number, rate, gst, department) "
                f"VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                (emp_id, name_and_designation, date_of_issue, asset_id, serial_number, rate, gst, department)
            )
            connection.commit()
            cursor.close()
            connection.close()
            flash(f"{table_name} data added successfully!", "success")
        except mysql.connector.Error as err:
            flash(f"Error: {err}", "danger")
        return redirect(url_for('index'))

    return render_template('form.html', table_name=table_name)

# Route for removing data
@app.route('/remove/<table_name>')
@login_required
def remove_data(table_name):
    # Enforce admin-only access
    if current_user.role != 'admin':
        flash('Permission denied. You must be an admin to remove data.', 'danger')
        return redirect(url_for('index'))
    try:
        connection = create_connection()
        cursor = connection.cursor()
        cursor.execute(f"SELECT * FROM {table_name}")
        data = cursor.fetchall()
        cursor.close()
        connection.close()
        return render_template('remove.html', table_name=table_name, data=data)
    except mysql.connector.Error as err:
        flash(f"Error: {err}", "danger")
        return redirect(url_for('index'))

# Route for handling the removal of a specific entry
@app.route('/remove/<table_name>/<asset_id>', methods=['POST'])
@login_required
def remove_entry(table_name, asset_id):
    # Enforce admin-only access
    if current_user.role != 'admin':
        flash('Permission denied. You must be an admin to remove data.', 'danger')
        return redirect(url_for('index'))
    try:
        connection = create_connection()
        cursor = connection.cursor()
        cursor.execute(f"DELETE FROM {table_name} WHERE asset_id = %s", (asset_id,))
        connection.commit()
        cursor.close()
        connection.close()
        flash(f"Entry with asset ID {asset_id} removed from {table_name}.", "success")
    except mysql.connector.Error as err:
        flash(f"Error: {err}", "danger")
    return redirect(url_for('remove_data', table_name=table_name))

# The login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        connection = create_connection()
        cursor = connection.cursor()
        # The column is password_hash in the database, so select that
        cursor.execute("SELECT id, username, password_hash, role FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()
        cursor.close()
        connection.close()

        if user and bcrypt.check_password_hash(user[2], password):
            user_obj = User(id=user[0], username=user[1], role=user[3])
            login_user(user_obj)
            flash('Logged in successfully.', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        else:
            flash('Invalid username or password.', 'danger')

    return render_template('login.html')

# The logout route
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)