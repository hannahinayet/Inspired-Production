# Import neccessary Flask tools and security helper
from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
import json
import os
import sqlite3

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

# Route to Blogs page
@app.route('/blogs')
def blogs():
    return render_template('blogs.html')

# Route to Contact page
@app.route('/contact')
def contact():
    return render_template('contact.html')
#----------------------------------------------------




# Create a route for the URL "/add" "this is the route that add products to the database"
# This page will help user add new products
# The page accepts two types of request
# GET show the form
# POST process the form submission 
@app.route("/add", methods=["GET", "POST"])
def add_product():
    
    # Check if someone is logged in
    if "username" not in session:
        return render_template("/login")
    
    # List of allowed users
    allowed_users = ["admin_isp", "manager_isp"]

    # Check if current user is allowed
    if session["username"] not in allowed_users:
        return "Access denied"


    # Checks if the request coming from the browser is a post Request
    # Post happens when the form is submited
    if request.method == "POST":
        #Get the value enterd in the form field names:
        name = request.form["name"]
        price = request.form["price"]
        description = request.form["description"]
        image = request.form["image"]

        # Connect again to the database so we can insert new products
        conn = sqlite3.connect("products.db")
        # Create a cursor to send SQL command to the database
        cursor = conn.cursor()

        # Now we execute an SQL insert command
        # this will add new row into the product table and store value
        cursor.execute(
            "INSERT INTO products (name, price, description) VALUES (?, ?, ?)",
            (name, price, description, image)
        )

        # Save the new product to the database
        conn.commit()
        # Close the database connection
        conn.close()
        
        # After adding the product, redirect user to the homepage
        # Prevent the form from being submited again if the page reloads
        return redirect("/products")
    
    # If the request was GET, user just opened the page
    # show the add_product.html form
    return render_template("add_product.html")

 

# ========== Route to Products page =============]]
@app.route('/products')
def products():
    # Connect the database so we can read the product data
    conn = sqlite3.connect("products.db")

    # Create a cursor to send sql command
    cursor = conn.cursor()

    # Ask the database to return all products
    cursor.execute("SELECT * FROM products")

    # Store all product rows in a variable
    products = cursor.fetchall()


    conn.close()
    
    # Send the products data to the html template
    return render_template('products.html', products=products)



# ========== Route to Product Details page =============]]

@app.route("/product/<int:id>")
def product_detail(id):

    #connect database
    conn = sqlite3.connect("products.db")

    #create cursor
    cursor = conn.cursor()

    # Find product with the matching id
    cursor.execute("SELECT * FROM product WHERE id = ?", (id,))

    # Get result
    product = cursor.fetchone()

    # Close Database
    conn.close()

    # Send product data to HTML page
    return render_template("product.html", product=product)



# [[============== RUN THE APP ===============]]
if __name__ == '__main__':
    # app.run(debug=True)
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)