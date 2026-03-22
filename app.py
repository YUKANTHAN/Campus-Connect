import os
from dotenv import load_dotenv
load_dotenv()
from flask import Flask, render_template, request, redirect, url_for, flash, session
from pymongo import MongoClient
from werkzeug.security import generate_password_hash, check_password_hash
from bson.objectid import ObjectId
from functools import wraps

app = Flask(__name__)
app.secret_key = 'super_secret_dynamic_key_for_campus_app'

from pymongo.errors import ServerSelectionTimeoutError

# MongoDB Configuration
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)  # 3-second timeout
db = client.campus_navigator
users_collection = db.users
bus_locations_collection = db.bus_locations
pois_collection = db.pois
reports_collection = db.reports
cafeteria_collection = db.cafeteria
staff_presence_collection = db.staff_presence
orders_collection = db.orders

import threading
import time
import random

# --- SEED DATA HELPER (Full Wipe & Fresh Load) ---
def seed_db():
    try:
        # 1. Clear Data for Fresh Start
        pois_collection.delete_many({})
        cafeteria_collection.delete_many({})
        reports_collection.delete_many({})
        orders_collection.delete_many({})
        bus_locations_collection.delete_many({})

        # 2. POIs (Buildings/Labs)
        pois_collection.insert_many([
            {"name": "Admin Block", "location": [9.2920, 77.7012], "type": "building", "details": "Principal Office"},
            {"name": "Main Library", "location": [9.2930, 77.7020], "type": "building", "details": "Study Hall & Reference"},
            {"name": "CS Department", "location": [9.2935, 77.7005], "type": "department", "details": "Computer Labs"},
            {"name": "Cafeteria", "location": [9.2940, 77.7010], "type": "service", "details": "Food Court"},
            {"name": "Auditorium", "location": [9.2950, 77.7030], "type": "building", "details": "Events"},
            {"name": "Sports Hub", "location": [9.2910, 77.6990], "type": "service", "details": "Gym & Sports"},
            {"name": "Science Block", "location": [9.2915, 77.7015], "type": "building", "details": "Chemistry & Physics"}
        ])

        # 3. Gourmet Cafeteria Menu
        cafeteria_collection.insert_many([
            {"item": "South Indian Thali", "price": "₹60", "cat": "MEAL", "badge": "success", "desc": "Rice, Sambar, Medu Vada, 3 Curries"},
            {"item": "Paneer Butter Masala", "price": "₹70", "cat": "MEAL", "badge": "success", "desc": "Creamy paneer butter gravy + 2 Roti"},
            {"item": "Hot Filter Coffee", "price": "₹15", "cat": "DRINK", "badge": "primary", "desc": "South Indian Special brew"},
            {"item": "Veg Grilled Sandwich", "price": "₹40", "cat": "SNACK", "badge": "info", "desc": "Cheese, Cucumber, Onions & Chutney"},
            {"item": "Masala Dosa", "price": "₹35", "cat": "SNACK", "badge": "info", "desc": "Golden crispy dosa with Potato masala"},
            {"item": "Mango Thick Shake", "price": "₹25", "cat": "DRINK", "badge": "primary", "desc": "Rich Alphonso mango with cream"}
        ])

        # 4. Accounts (Password: campus123)
        pwhash = generate_password_hash("campus123")
        users_collection.update_one({'email': 'admin@college.edu'}, {'$set': {'name': 'Super Admin', 'role': 'admin', 'password': pwhash}}, upsert=True)
        users_collection.update_one({'email': 'security@college.edu'}, {'$set': {'name': 'Security Main', 'role': 'security', 'password': pwhash}}, upsert=True)
        users_collection.update_one({'email': 'canteen@college.edu'}, {'$set': {'name': 'Kitchen Head', 'role': 'canteen', 'password': pwhash}}, upsert=True)
        users_collection.update_one({'email': 'student@college.edu'}, {'$set': {'name': 'John Doe', 'role': 'student', 'password': pwhash}}, upsert=True)
        
        # Multiple Faculty
        faculties = [
            {'name': 'Dr. Sarah', 'email': 'faculty@college.edu', 'role': 'staff'},
            {'name': 'Prof. Anand', 'email': 'anand@college.edu', 'role': 'staff'},
            {'name': 'Dr. Priya', 'email': 'priya@college.edu', 'role': 'staff'},
            {'name': 'Dean Gupta', 'email': 'dean@college.edu', 'role': 'staff'}
        ]
        for f in faculties:
            users_collection.update_one({'email': f['email']}, {'$set': {'name': f['name'], 'role': f['role'], 'password': pwhash}}, upsert=True)

        # 5. Simulation Data (Reports/SOS/Orders)
        reports_collection.insert_many([
            {"user_name": "Dr. Sarah", "type": "SOS", "message": "EMERGENCY!", "status": "Active", "location": {"lat": 9.293, "lng": 77.7}},
            {"user_name": "System", "type": "Issue", "message": "Power Cut in CS Block", "status": "Open", "lat": 9.293, "lng": 77.7},
            {"user_name": "John Doe", "type": "Issue", "message": "Pipe burst near Cafe", "status": "Solved", "lat": 9.294, "lng": 77.7}
        ])
        orders_collection.insert_many([
            {"user_name": "John Doe", "item": "Hot Filter Coffee", "dept": "Library R-3", "status": "Pending"},
            {"user_name": "Dr. Sarah", "item": "Grilled Sandwich", "dept": "HOD Cabin", "status": "Preparing"}
        ])

        print("--- Simulation Database Loaded Successfully ---")

    except Exception as e:
        print(f"Seed Error: {e}")

# --- ROAMING SIMULATOR ---
def live_simulation():
    while True:
        try:
            # Move Multiple Buses
            buses = [
                {'name': 'Driver Ravi', 'route': 'Campus Loop', 'base': [9.2920, 77.7010]},
                {'name': 'Bus East', 'route': 'Library Express', 'base': [9.2930, 77.7025]},
                {'name': 'Bus North', 'route': 'Academic Loop', 'base': [9.2945, 77.7000]}
            ]
            for b in buses:
                bus_locations_collection.update_one(
                    {'bus_name': b['name']},
                    {'$set': {'bus_id': b['name'].lower().replace(' ', '_') + '_sim', 'lat': b['base'][0] + random.uniform(-0.0015, 0.0015), 'lng': b['base'][1] + random.uniform(-0.0015, 0.0015), 'route': b['route']}},
                    upsert=True
                )
            
            # Move All Faculty
            staff_list = [
                {'name': 'Dr. Sarah', 'room': 'Science R-101'},
                {'name': 'Prof. Anand', 'room': 'CS Lab 2'},
                {'name': 'Dr. Priya', 'room': 'Library Office'},
                {'name': 'Dean Gupta', 'room': 'Admin HOD'}
            ]
            for s in staff_list:
                staff_presence_collection.update_one(
                    {'user_name': s['name']},
                    {'$set': {
                        'user_id': s['name'].lower().replace('.', '') + '_sim', 
                        'room_name': s['room'], 
                        'location': [9.2930 + random.uniform(-0.001, 0.001), 77.7010 + random.uniform(-0.001, 0.001)], 
                        'status': 'In Office' if random.random() > 0.3 else 'Roaming'
                    }},
                    upsert=True
                )
            time.sleep(5)
        except Exception:
            time.sleep(5)

# Decorator to require login
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to view that page.', 'warning')
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

# --- NEW MANAGEMENT API ---

@app.route('/api/order/update_status', methods=['POST'])
@login_required
def update_order_status():
    if session.get('role') not in ['admin', 'canteen']:
        return {"status": "error", "message": "Unauthorized"}, 403
    data = request.json
    orders_collection.update_one({'user_name': data['user_name'], 'item': data['item']}, {'$set': {'status': data['status']}})
    return {"status": "success"}

@app.route('/api/report/update_status', methods=['POST'])
@login_required
def update_report_status():
    data = request.json
    # Issues can be toggled by anyone (Community resolve), 
    # but SOS should only be handled by Security/Admin
    if data['status'] == 'Handled' and session.get('role') not in ['admin', 'security']:
        return {"status": "error", "message": "Unauthorized"}, 403
    reports_collection.update_one({'message': data['message']}, {'$set': {'status': data['status']}})
    return {"status": "success"}

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role', 'student') # Default role is student

        if not name or not email or not password:
            flash('All fields are required!', 'danger')
            return redirect(url_for('register'))

        try:
            existing_user = users_collection.find_one({'email': email})
            if existing_user:
                flash('Email already registered!', 'danger')
                return redirect(url_for('register'))

            hashed_password = generate_password_hash(password)
            
            users_collection.insert_one({
                'name': name,
                'email': email,
                'password': hashed_password,
                'role': role
            })
            
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except ServerSelectionTimeoutError:
            flash('Database Connection Error. Please verify that MongoDB is running locally or a valid MONGO_URI is provided in a .env file.', 'danger')
            return redirect(url_for('register'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        try:
            user = users_collection.find_one({'email': email})

            if user and check_password_hash(user['password'], password):
                session['user_id'] = str(user['_id'])
                session['name'] = user['name']
                session['role'] = user.get('role', 'student')
                flash('Login successful!', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid email or password', 'danger')
        except ServerSelectionTimeoutError:
            flash('Database Connection Error. Please verify that MongoDB is running locally or a valid MONGO_URI is provided in a .env file.', 'danger')
            return redirect(url_for('login'))
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', name=session.get('name'), role=session.get('role'))

# --- API ENDPOINTS ---

@app.route('/api/bus/update', methods=['POST'])
@login_required
def update_bus_location():
    if session.get('role') != 'driver':
        return {"error": "Unauthorized"}, 403
    data = request.json
    bus_locations_collection.update_one(
        {'bus_id': session.get('user_id')},
        {'$set': {
            'bus_name': session.get('name'),
            'route': data.get('route', 'Unknown'),
            'lat': data.get('lat'),
            'lng': data.get('lng'),
            'timestamp': ObjectId()
        }},
        upsert=True
    )
    return {"status": "success"}

@app.route('/api/bus/locations', methods=['GET'])
def get_bus_locations():
    locations = list(bus_locations_collection.find({}, {'_id': 0}))
    return {"buses": locations}

@app.route('/api/search', methods=['GET'])
def campus_search():
    query = request.args.get('q', '').strip()
    if not query: return {"results": []}
    results = list(pois_collection.find({
        '$or': [
            {'name': {'$regex': query, '$options': 'i'}},
            {'details': {'$regex': query, '$options': 'i'}}
        ]
    }, {'_id': 0}).limit(10))
    return {"results": results}

@app.route('/api/report', methods=['POST'])
@login_required
def file_report():
    data = request.json
    reports_collection.insert_one({
        'user_id': session.get('user_id'),
        'user_name': session.get('name'),
        'type': data.get('type'),
        'lat': data.get('lat'),
        'lng': data.get('lng'),
        'message': data.get('message', ''),
        'status': 'Pending'
    })
    return {"status": "success"}

@app.route('/api/cafeteria', methods=['GET'])
def get_cafeteria():
    return {"menu": list(cafeteria_collection.find({}, {'_id': 0}))}

# --- STAFF & CAFE EXTENSIONS ---

@app.route('/api/staff/checkin', methods=['POST'])
@login_required
def staff_checkin():
    data = request.json
    staff_presence_collection.update_one(
        {'user_id': session['user_id']},
        {'$set': {
            'user_name': session['name'],
            'room_name': data['room_name'],
            'location': data['location'],
            'status': 'Available'
        }},
        upsert=True
    )
    return {"status": "success"}

@app.route('/api/staff/checkout', methods=['POST'])
@login_required
def staff_checkout():
    staff_presence_collection.delete_one({'user_id': session['user_id']})
    return {"status": "success"}

@app.route('/api/staff/presence', methods=['GET'])
def get_staff_presence():
    return {"staff": list(staff_presence_collection.find({}, {'_id': 0}))}

@app.route('/api/order', methods=['POST'])
@login_required
def place_order():
    data = request.json
    orders_collection.insert_one({
        'user_id': session['user_id'],
        'user_name': session['name'],
        'item': data['item'],
        'dept': data.get('dept', 'Cafe Pickup'),
        'status': 'Pending'
    })
    return {"status": "success"}

@app.route('/api/orders/all', methods=['GET'])
@login_required
def get_all_orders():
    # Only Admin and Canteen can see all orders
    if session.get('role') not in ['admin', 'canteen']:
        return {"error": "Unauthorized"}, 403
    return {"orders": list(orders_collection.find({}, {'_id': 0}))}

@app.route('/api/sos/all', methods=['GET'])
@login_required
def get_all_sos():
    # Only Admin and Security can see SOS alerts
    if session.get('role') not in ['admin', 'security']:
        return {"error": "Unauthorized"}, 403
    # SOS are filtered by type='SOS'
    return {"sos": list(reports_collection.find({'type': 'SOS'}, {'_id': 0}))}

@app.route('/api/issues/all', methods=['GET'])
def get_all_issues():
    # Regular issues (non-SOS) are visible to all (requested: 'issue should be visible to all')
    return {"issues": list(reports_collection.find({'type': 'Issue'}, {'_id': 0}))}

if __name__ == "__main__":
    print("--- NEXUS ENGINE STARTING ---")
    seed_db()
    # Start simulation once
    threading.Thread(target=live_simulation, daemon=True).start()
    
    # Disable reloader to prevent WinError 10038 socket crashes on Windows
    app.run(debug=True, port=5000, use_reloader=False)
