# Import neccessary Flask tools and security helper
from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
import json
import os

# Innitialise Flask app
app = Flask(__name__)

# Secret key is used to safely store session data (like login info)
app.secret_key = 'your_secret_key'

# Path to the file where we'll store user data (username, email, password)
USERS_FILE = 'users.json'


# ----------------------------
# HELPER FUNCTIONS
# ----------------------------

# Function to load users from the json file
def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    with open(USERS_FILE, 'r') as f:
        return json.load(f)

# Function to ave users to json file
def save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f)


# ----------------------------
# ROUTES
# ----------------------------

# Home page: this is what users see when they go to "/"
@app.route('/')
def home():
    # Render the home page on visit
    return render_template('index.html')

# Registration Page: both shows the form (GET) and processes it (POST)
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm = request.form['confirm_password']

        # If password don't match show error
        if confirm != password:
            return render_template("register.html", error="Passwords do not match!")
        
        # Load existing users
        users = load_users()

        # If username already exists show error
        if username in users:
            return render_template("register.html", error="Username already exists!")
        
        # Hash password for security
        hashed_password = generate_password_hash(password)

        # Save the new user into the user dictionary
        users[username] = {
            'email': email,
            'password': hashed_password
        }

        # Save all users back to users.json
        save_users(users)

        # After registering, redirect user to the login page
        return redirect('/login')
    
    # If it's a GET request (just visiting the page),
    return render_template('register.html')

# Login Page handles login form display and login logic
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Get login info from the form
        username = request.form['username']
        password = request.form['password']

        # Load existing users
        users = load_users()

        # Check if the username exist and password is correct
        if username not in users or not check_password_hash(users[username]['password'], password):
            return render_template('login.html', error="Invalid username or password!")
        
        # Login Successful -> save user in session
        session['username'] = username

        # Redirect to PORTAL
        return redirect('/portal')
    return render_template('login.html')

# Portal page, shows the user email and username
@app.route('/portal')
def portal():
    # Protect this route: only to logged-in users
    if 'username' not in session:
        return redirect('/login')
    
    # Load users and get current user's info
    users = load_users()
    username = session['username']
    email = users[username]['email']

    # Render profile page with user info
    return render_template('portal.html', username=username, email=email)

# Logout: Logs the user out 
@app.route('/logout')
def logout():
    # Remove the user from the session
    session.pop('username', None)

    # Redirect to login page
    return redirect('/login')


#-------------------------------------
# Route to other pages on the nav bar
#-------------------------------------

# Route to About Us page
@app.route('/about')
def about():
    return render_template('about-us.html')

# Route to Products page
@app.route('/products')
def products():
    return render_template('products.html')


# Route to Blogs page
@app.route('/blogs')
def blogs():
    return render_template('blogs.html')

# Route to Contact page
@app.route('/contact')
def contact():
    return render_template('contact.html')
#----------------------------------------------------

# Run the app
if __name__ == '__main__':
    app.run(debug=True)