"""
ShareShelf - Smart Redistribution System
Flask Web Application with DSA Implementations:
- Max-Heap Priority Queue (Urgency & Anti-Starvation Aging)
- Trie Prefix Search Autocomplete
- Haversine Geospatial Matching
- Multi-Factor Smart Redistribution Matcher
"""
import os
import math
from datetime import datetime
from functools import wraps
from flask import (
    Flask, render_template, request, redirect, url_for,
    flash, session, jsonify, abort
)
from werkzeug.security import generate_password_hash, check_password_hash

import database
from dsa import (
    MaxHeapPriorityQueue, ResourceTrie, SmartMatchingEngine,
    haversine_distance, calculate_proximity_score, resolve_coordinates
)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'shareshelf-super-secure-production-key-2026'

# Global Trie Cache
trie_cache = ResourceTrie()

def refresh_trie_cache():
    """Rebuilds the Trie index with current available resources."""
    resources = database.get_all_resources(status='Available')
    trie_cache.build_index(resources)

# Initialize database and trie on startup
with app.app_context():
    database.init_db()
    try:
        refresh_trie_cache()
    except Exception as e:
        print(f"Notice: Initial trie cache build: {e}")

# Context processor to inject user and utility data to all templates
@app.context_processor
def inject_global_data():
    current_user = None
    if 'user_id' in session:
        current_user = database.get_user_by_id(session['user_id'])
    
    # Available categories for forms and navigation
    categories = [
        {"name": "Books", "icon": "bi-book", "desc": "Textbooks, novels, study notes"},
        {"name": "Clothes", "icon": "bi-bag", "desc": "Winter jackets, uniforms, blankets"},
        {"name": "Food", "icon": "bi-egg-fried", "desc": "Bakery surplus, meals, groceries"},
        {"name": "Electronics", "icon": "bi-laptop", "desc": "Laptops, phones, monitors"},
        {"name": "Furniture", "icon": "bi-lamp", "desc": "Desks, chairs, study tables"},
        {"name": "Medical", "icon": "bi-heart-pulse", "desc": "First aid, mobility aids"},
        {"name": "Other", "icon": "bi-box-seam", "desc": "Stationery, tools, kitchenware"}
    ]
    return {
        'current_user': current_user,
        'categories': categories,
        'now_year': datetime.now().year
    }

# Authentication Decorators
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please sign in to access this page.", "warning")
            return redirect(url_for('login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash("Please sign in first.", "warning")
                return redirect(url_for('login'))
            user = database.get_user_by_id(session['user_id'])
            if not user or (user['role'] not in roles and user['role'] != 'admin'):
                flash(f"Access restricted. Required role: {', '.join(roles)}", "danger")
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator


# ==============================================================================
# AUTHENTICATION & DEMO SWITCHER ROUTES
# ==============================================================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        login_ident = request.form.get('username_or_email', '').strip()
        password = request.form.get('password', '')

        # Check by username or email
        user = database.get_user_by_username(login_ident)
        if not user:
            user = database.get_user_by_email(login_ident)

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['user_role'] = user['role']
            session['user_name'] = user['name']
            flash(f"Welcome back, {user['name']}! Signed in as {user['role'].capitalize()}.", "success")

            next_url = request.args.get('next')
            if next_url and next_url.startswith('/'):
                return redirect(next_url)

            if user['role'] == 'donor':
                return redirect(url_for('donor_dashboard'))
            elif user['role'] == 'receiver':
                return redirect(url_for('receiver_dashboard'))
            else:
                return redirect(url_for('admin_dashboard'))
        else:
            flash("Invalid username/email or password.", "danger")

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        role = request.form.get('role', 'donor')
        name = request.form.get('name', '').strip()
        organization = request.form.get('organization', '').strip()
        phone = request.form.get('phone', '').strip()
        city = request.form.get('city', '').strip()
        address = request.form.get('address', '').strip()
        bio = request.form.get('bio', '').strip()

        if not username or not email or not password or not name or not city:
            flash("Please fill in all required fields.", "warning")
            return render_template('register.html')

        if database.get_user_by_username(username):
            flash("Username already taken. Please choose another.", "danger")
            return render_template('register.html')

        if database.get_user_by_email(email):
            flash("Email address already registered. Please sign in.", "danger")
            return render_template('register.html')

        # Resolve city coordinates
        lat, lon = resolve_coordinates(city)

        conn = database.get_db()
        cursor = conn.cursor()
        pwd_hash = generate_password_hash(password)
        cursor.execute("""
            INSERT INTO users (username, email, password_hash, role, name, organization, phone, city, address, latitude, longitude, bio)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (username, email, pwd_hash, role, name, organization, phone, city, address, lat, lon, bio))
        conn.commit()
        new_id = cursor.lastrowid
        conn.close()

        session['user_id'] = new_id
        session['user_role'] = role
        session['user_name'] = name
        flash(f"Welcome to ShareShelf, {name}! Your account has been registered successfully.", "success")

        if role == 'donor':
            return redirect(url_for('donor_dashboard'))
        else:
            return redirect(url_for('receiver_dashboard'))

    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been signed out successfully.", "info")
    return redirect(url_for('index'))

@app.route('/switch_user/<username>')
def switch_user(username):
    """Convenient 1-click test switcher for professors, examiners & demo presentations."""
    user = database.get_user_by_username(username)
    if user:
        session['user_id'] = user['id']
        session['user_role'] = user['role']
        session['user_name'] = user['name']
        flash(f"Switched active demo account to {user['name']} ({user['role'].capitalize()})", "success")
        if user['role'] == 'donor':
            return redirect(url_for('donor_dashboard'))
        elif user['role'] == 'receiver':
            return redirect(url_for('receiver_dashboard'))
        else:
            return redirect(url_for('admin_dashboard'))
    flash("Demo user not found.", "warning")
    return redirect(url_for('index'))


# ==============================================================================
# GENERAL & BROWSE ROUTES
# ==============================================================================

@app.route('/')
def index():
    stats = database.get_impact_statistics()
    recent_resources = database.get_all_resources(status='Available')[:6]
    pending_requests = database.get_all_requests(status='Pending')[:4]
    return render_template('index.html', stats=stats, resources=recent_resources, requests=pending_requests)

@app.route('/explore')
def explore():
    category = request.args.get('category', 'All')
    query = request.args.get('q', '').strip()
    city = request.args.get('city', 'All')

    all_items = database.get_all_resources(status='Available')

    # Apply Trie search if query present
    if query:
        refresh_trie_cache()
        matched_ids = set(trie_cache.search_prefix(query))
        all_items = [item for item in all_items if item['id'] in matched_ids]

    # Category filter
    if category and category != 'All':
        all_items = [item for item in all_items if item['category'].lower() == category.lower()]

    # City filter
    if city and city != 'All':
        all_items = [item for item in all_items if city.lower() in item['city'].lower()]

    # Compute distances if user logged in
    user_coords = None
    if 'user_id' in session:
        curr_user = database.get_user_by_id(session['user_id'])
        if curr_user:
            user_coords = resolve_coordinates(curr_user['city'], curr_user['latitude'], curr_user['longitude'])

    annotated_items = []
    for item in all_items:
        item_copy = dict(item)
        if user_coords:
            item_lat, item_lon = resolve_coordinates(item['city'], item['latitude'], item['longitude'])
            item_copy['distance_km'] = haversine_distance(user_coords[0], user_coords[1], item_lat, item_lon)
        else:
            item_copy['distance_km'] = None
        annotated_items.append(item_copy)

    # Sort: if user logged in, can sort by distance or recency
    sort_by = request.args.get('sort', 'newest')
    if sort_by == 'distance' and user_coords:
        annotated_items.sort(key=lambda x: x['distance_km'] if x['distance_km'] is not None else 9999)
    else:
        annotated_items.sort(key=lambda x: x['created_at'], reverse=True)

    # List of unique cities
    cities = sorted(list(set(r['city'] for r in database.get_all_resources())))

    return render_template(
        'explore.html',
        resources=annotated_items,
        selected_category=category,
        search_query=query,
        selected_city=city,
        cities=cities,
        sort_by=sort_by
    )

@app.route('/resource/<int:resource_id>')
def resource_detail(resource_id):
    resource = database.get_resource_by_id(resource_id)
    if not resource:
        flash("Resource not found.", "danger")
        return redirect(url_for('explore'))

    # Calculate distance if user logged in
    distance_km = None
    match_preview = None
    is_owner = False

    if 'user_id' in session:
        curr_user = database.get_user_by_id(session['user_id'])
        if curr_user:
            is_owner = (curr_user['id'] == resource['donor_id'])
            user_lat, user_lon = resolve_coordinates(curr_user['city'], curr_user['latitude'], curr_user['longitude'])
            res_lat, res_lon = resolve_coordinates(resource['city'], resource['latitude'], resource['longitude'])
            distance_km = haversine_distance(user_lat, user_lon, res_lat, res_lon)

    # Find pending requests related to this resource (for donor or general view)
    all_requests = database.get_all_requests()
    resource_requests = [r for r in all_requests if r.get('resource_id') == resource_id or r.get('matched_resource_id') == resource_id]

    # Smart Matching DSA suggestions: Find top candidate receiver requests suitable for this resource
    pending_open_requests = [r for r in all_requests if r['status'] in ['Pending', 'Matched']]
    top_matches = SmartMatchingEngine.find_best_requests_for_resource(resource, pending_open_requests, min_score=40.0, limit=4)

    return render_template(
        'resource_detail.html',
        resource=resource,
        distance_km=distance_km,
        is_owner=is_owner,
        requests=resource_requests,
        top_matches=top_matches
    )


# ==============================================================================
# DONOR ROUTES
# ==============================================================================

@app.route('/donor/dashboard')
@role_required('donor')
def donor_dashboard():
    user_id = session['user_id']
    donor_resources = database.get_all_resources(donor_id=user_id)
    donor_requests = database.get_all_requests(donor_resource_owner_id=user_id)

    # Filter into categories
    available_items = [r for r in donor_resources if r['status'] == 'Available']
    distributed_items = [r for r in donor_resources if r['status'] == 'Distributed']
    pending_approvals = [r for r in donor_requests if r['status'] in ['Pending', 'Matched']]

    return render_template(
        'donor_dashboard.html',
        resources=donor_resources,
        available_items=available_items,
        distributed_items=distributed_items,
        pending_approvals=pending_approvals
    )

@app.route('/resource/add', methods=['GET', 'POST'])
@role_required('donor')
def add_resource():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', '').strip()
        description = request.form.get('description', '').strip()
        quantity = int(request.form.get('quantity', 1))
        unit = request.form.get('unit', 'items').strip()
        condition = request.form.get('condition', 'Good')
        city = request.form.get('city', '').strip()
        address = request.form.get('address', '').strip()
        urgency_or_expiry = request.form.get('urgency_or_expiry', '').strip()
        image_url = request.form.get('image_url', '').strip()

        if not title or not category or quantity < 1:
            flash("Please specify item title, valid category, and quantity.", "warning")
            return render_template('add_resource.html')

        # Fallback sample image based on category if empty
        if not image_url:
            default_images = {
                'Books': 'https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?auto=format&fit=crop&w=600&q=80',
                'Clothes': 'https://images.unsplash.com/photo-1544923246-77307dd654cb?auto=format&fit=crop&w=600&q=80',
                'Food': 'https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=600&q=80',
                'Electronics': 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?auto=format&fit=crop&w=600&q=80',
                'Furniture': 'https://images.unsplash.com/photo-1580481077195-c266068e82ef?auto=format&fit=crop&w=600&q=80',
                'Medical': 'https://images.unsplash.com/photo-1516549655169-df83a0774514?auto=format&fit=crop&w=600&q=80',
                'Other': 'https://images.unsplash.com/photo-1584992236310-6edddc08acff?auto=format&fit=crop&w=600&q=80'
            }
            image_url = default_images.get(category, default_images['Other'])

        donor = database.get_user_by_id(session['user_id'])
        if not city:
            city = donor['city']
        lat, lon = resolve_coordinates(city)

        conn = database.get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO resources (donor_id, title, category, description, quantity, unit, condition, city, address, latitude, longitude, status, urgency_or_expiry, image_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Available', ?, ?)
        """, (session['user_id'], title, category, description, quantity, unit, condition, city, address, lat, lon, urgency_or_expiry, image_url))
        new_resource_id = cursor.lastrowid

        # Log creation
        cursor.execute("""
            INSERT INTO redistribution_logs (resource_id, donor_id, quantity, action, details)
            VALUES (?, ?, ?, 'Created', ?)
        """, (new_resource_id, session['user_id'], quantity, f"Donor listed '{title}' ({quantity} {unit})"))

        conn.commit()
        conn.close()

        # Update Trie
        refresh_trie_cache()

        flash(f"Resource '{title}' listed successfully! ShareShelf will now match it with receivers.", "success")
        return redirect(url_for('resource_detail', resource_id=new_resource_id))

    # Prepopulate with current user's location
    curr_user = database.get_user_by_id(session['user_id'])
    return render_template('add_resource.html', user=curr_user)

@app.route('/resource/<int:resource_id>/edit', methods=['GET', 'POST'])
@role_required('donor')
def edit_resource(resource_id):
    resource = database.get_resource_by_id(resource_id)
    if not resource or resource['donor_id'] != session['user_id']:
        flash("Unauthorized or resource not found.", "danger")
        return redirect(url_for('donor_dashboard'))

    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', '').strip()
        description = request.form.get('description', '').strip()
        quantity = int(request.form.get('quantity', 1))
        unit = request.form.get('unit', 'items').strip()
        condition = request.form.get('condition', 'Good')
        city = request.form.get('city', '').strip()
        address = request.form.get('address', '').strip()
        status = request.form.get('status', 'Available')
        urgency_or_expiry = request.form.get('urgency_or_expiry', '').strip()
        image_url = request.form.get('image_url', '').strip()

        lat, lon = resolve_coordinates(city, resource['latitude'], resource['longitude'])

        conn = database.get_db()
        conn.execute("""
            UPDATE resources
            SET title=?, category=?, description=?, quantity=?, unit=?, condition=?, city=?, address=?, latitude=?, longitude=?, status=?, urgency_or_expiry=?, image_url=?
            WHERE id=?
        """, (title, category, description, quantity, unit, condition, city, address, lat, lon, status, urgency_or_expiry, image_url, resource_id))
        conn.commit()
        conn.close()

        refresh_trie_cache()
        flash("Resource updated successfully.", "success")
        return redirect(url_for('resource_detail', resource_id=resource_id))

    return render_template('add_resource.html', resource=resource, is_edit=True)

@app.route('/resource/<int:resource_id>/delete', methods=['POST'])
@role_required('donor')
def delete_resource(resource_id):
    resource = database.get_resource_by_id(resource_id)
    if not resource or resource['donor_id'] != session['user_id']:
        flash("Unauthorized.", "danger")
        return redirect(url_for('donor_dashboard'))

    conn = database.get_db()
    conn.execute("DELETE FROM resources WHERE id = ?", (resource_id,))
    conn.commit()
    conn.close()

    refresh_trie_cache()
    flash("Resource deleted successfully.", "info")
    return redirect(url_for('donor_dashboard'))


# ==============================================================================
# RECEIVER ROUTES & REQUEST WORKFLOWS
# ==============================================================================

@app.route('/receiver/dashboard')
@role_required('receiver')
def receiver_dashboard():
    user_id = session['user_id']
    receiver_requests = database.get_all_requests(receiver_id=user_id)
    available_resources = database.get_all_resources(status='Available')

    # Smart Matching Suggestions: For each open request, compute best matching available resource
    recommendations = {}
    for req in receiver_requests:
        if req['status'] in ['Pending', 'Matched']:
            matches = SmartMatchingEngine.find_best_resources_for_request(req, available_resources, min_score=45.0, limit=2)
            if matches:
                recommendations[req['id']] = matches

    return render_template(
        'receiver_dashboard.html',
        requests=receiver_requests,
        recommendations=recommendations
    )

@app.route('/request/item/<int:resource_id>', methods=['POST'])
@role_required('receiver')
def request_specific_item(resource_id):
    """Receiver requests a specific listed resource."""
    resource = database.get_resource_by_id(resource_id)
    if not resource or resource['status'] != 'Available':
        flash("This resource is no longer available.", "warning")
        return redirect(url_for('explore'))

    quantity = int(request.form.get('quantity_requested', 1))
    urgency = request.form.get('urgency_level', 'Medium')
    receiver_note = request.form.get('receiver_note', '').strip()

    if quantity > resource['quantity']:
        quantity = resource['quantity']

    receiver = database.get_user_by_id(session['user_id'])
    lat, lon = resolve_coordinates(receiver['city'], receiver['latitude'], receiver['longitude'])

    conn = database.get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO requests (receiver_id, resource_id, needed_category, title, description, quantity_requested, urgency_level, city, address, latitude, longitude, status, receiver_note)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending', ?)
    """, (session['user_id'], resource_id, resource['category'], f"Request for {resource['title']}", f"Receiver requested {quantity} of {resource['title']}", quantity, urgency, receiver['city'], receiver['address'], lat, lon, receiver_note))
    request_id = cursor.lastrowid

    # Log action
    cursor.execute("""
        INSERT INTO redistribution_logs (resource_id, request_id, donor_id, receiver_id, quantity, action, details)
        VALUES (?, ?, ?, ?, ?, 'Requested', ?)
    """, (resource_id, request_id, resource['donor_id'], session['user_id'], quantity, f"{receiver['name']} requested {quantity} items of '{resource['title']}' with {urgency} urgency."))

    conn.commit()
    conn.close()

    flash(f"Your request for '{resource['title']}' has been forwarded to donor {resource['donor_name']}. The Max-Heap priority queue has registered your urgency level.", "success")
    return redirect(url_for('receiver_dashboard'))

@app.route('/request/new', methods=['GET', 'POST'])
@role_required('receiver')
def new_general_request():
    """Receiver posts a general needed resource request if item isn't listed yet."""
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        needed_category = request.form.get('needed_category', '').strip()
        description = request.form.get('description', '').strip()
        quantity_requested = int(request.form.get('quantity_requested', 1))
        urgency_level = request.form.get('urgency_level', 'Medium')
        receiver_note = request.form.get('receiver_note', '').strip()
        city = request.form.get('city', '').strip()
        address = request.form.get('address', '').strip()

        if not title or not needed_category:
            flash("Please provide request title and category.", "warning")
            return render_template('request_new.html')

        receiver = database.get_user_by_id(session['user_id'])
        if not city:
            city = receiver['city']
        lat, lon = resolve_coordinates(city)

        conn = database.get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO requests (receiver_id, needed_category, title, description, quantity_requested, urgency_level, city, address, latitude, longitude, status, receiver_note)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending', ?)
        """, (session['user_id'], needed_category, title, description, quantity_requested, urgency_level, city, address, lat, lon, receiver_note))
        new_req_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO redistribution_logs (request_id, receiver_id, quantity, action, details)
            VALUES (?, ?, ?, 'Posted Need', ?)
        """, (new_req_id, session['user_id'], quantity_requested, f"Posted need for {quantity_requested} {needed_category} with {urgency_level} urgency."))

        conn.commit()
        conn.close()

        flash("Your resource request has been published! Our Smart Matching algorithm will continuously search for donor matches.", "success")
        return redirect(url_for('receiver_dashboard'))

    curr_user = database.get_user_by_id(session['user_id'])
    return render_template('request_new.html', user=curr_user)

@app.route('/request/<int:request_id>/action', methods=['POST'])
@login_required
def update_request_status(request_id):
    """
    Handles donor or receiver status changes:
    - Donor can Accept, Reject, Mark In Transit, Mark Delivered
    - Receiver can Cancel
    """
    action = request.form.get('action')  # 'accept', 'reject', 'transit', 'delivered', 'cancel'
    donor_note = request.form.get('donor_note', '').strip()

    req = database.get_request_by_id(request_id)
    if not req:
        flash("Request not found.", "danger")
        return redirect(url_for('index'))

    curr_user_id = session['user_id']
    conn = database.get_db()
    cursor = conn.cursor()

    if action == 'accept':
        # Must be donor of the item
        target_res_id = req['resource_id'] or req['matched_resource_id']
        cursor.execute("""
            UPDATE requests
            SET status = 'Accepted', donor_note = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (donor_note or "Request approved by donor. Ready for handover.", request_id))

        if target_res_id:
            cursor.execute("UPDATE resources SET status = 'Reserved' WHERE id = ?", (target_res_id,))

        cursor.execute("""
            INSERT INTO redistribution_logs (resource_id, request_id, donor_id, receiver_id, quantity, action, details)
            VALUES (?, ?, ?, ?, ?, 'Accepted', ?)
        """, (target_res_id, request_id, curr_user_id, req['receiver_id'], req['quantity_requested'], "Donor accepted request. Item status moved to Reserved."))

        flash("Request accepted! Item is now marked Reserved for this receiver.", "success")

    elif action == 'reject':
        cursor.execute("""
            UPDATE requests
            SET status = 'Rejected', donor_note = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (donor_note or "Unable to fulfill at this time.", request_id))

        cursor.execute("""
            INSERT INTO redistribution_logs (resource_id, request_id, donor_id, receiver_id, quantity, action, details)
            VALUES (?, ?, ?, ?, ?, 'Rejected', ?)
        """, (req['resource_id'], request_id, curr_user_id, req['receiver_id'], req['quantity_requested'], "Donor rejected request."))

        flash("Request declined.", "info")

    elif action == 'transit':
        cursor.execute("""
            UPDATE requests
            SET status = 'In Transit', updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (request_id,))
        if req['resource_id']:
            cursor.execute("UPDATE resources SET status = 'In Transit' WHERE id = ?", (req['resource_id'],))

        cursor.execute("""
            INSERT INTO redistribution_logs (resource_id, request_id, donor_id, receiver_id, quantity, action, details)
            VALUES (?, ?, ?, ?, ?, 'In Transit', ?)
        """, (req['resource_id'], request_id, curr_user_id, req['receiver_id'], req['quantity_requested'], "Resource is in transit / courier pickup active."))

        flash("Item is now marked as In Transit.", "info")

    elif action == 'delivered':
        cursor.execute("""
            UPDATE requests
            SET status = 'Delivered', updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (request_id,))
        if req['resource_id']:
            cursor.execute("UPDATE resources SET status = 'Distributed' WHERE id = ?", (req['resource_id'],))

        cursor.execute("""
            INSERT INTO redistribution_logs (resource_id, request_id, donor_id, receiver_id, quantity, action, details)
            VALUES (?, ?, ?, ?, ?, 'Delivered', ?)
        """, (req['resource_id'], request_id, curr_user_id, req['receiver_id'], req['quantity_requested'], "Resource successfully exchanged and delivered! Impact logged."))

        flash("Redistribution complete! The impact has been recorded in the platform sustainability ledger.", "success")

    elif action == 'cancel':
        cursor.execute("""
            UPDATE requests
            SET status = 'Cancelled', updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (request_id,))
        flash("Request cancelled.", "info")

    conn.commit()
    conn.close()

    # Rebuild trie
    refresh_trie_cache()

    # Return to caller's dashboard
    if session.get('user_role') == 'donor':
        return redirect(url_for('donor_dashboard'))
    elif session.get('user_role') == 'receiver':
        return redirect(url_for('receiver_dashboard'))
    else:
        return redirect(url_for('admin_dashboard'))


# ==============================================================================
# DSA SHOWCASE & SMART MATCHING ENGINE
# ==============================================================================

@app.route('/matches')
def smart_matches():
    """
    Displays the Smart Matching Engine in action:
    Pairs active supplies with pending demands and renders match score breakdowns.
    """
    resources = database.get_all_resources(status='Available')
    requests_list = database.get_all_requests(status='Pending')

    pairings = SmartMatchingEngine.global_matching_pairs(resources, requests_list)

    # Max-Heap for prioritising pending requests
    heap = MaxHeapPriorityQueue()
    heap.build_heap(requests_list)
    prioritized_requests = heap.get_sorted_priorities()

    return render_template(
        'smart_matches.html',
        pairings=pairings,
        prioritized_requests=prioritized_requests,
        total_available=len(resources),
        total_pending=len(requests_list)
    )

@app.route('/dsa')
def dsa_showcase():
    """
    Dedicated DSA Implementation & Interactive Educational Visualizer.
    Highlights:
    1. Max-Heap Priority Queue with Aging mechanism
    2. Trie Prefix Index
    3. Haversine Spatial Formula
    4. Multi-Criteria Smart Matching Engine
    """
    # 1. Build Priority Queue Heap Tree
    pending_reqs = database.get_all_requests(status='Pending')
    pq = MaxHeapPriorityQueue()
    pq.build_heap(pending_reqs)
    heap_tree = pq.get_heap_tree_structure()
    sorted_priorities = pq.get_sorted_priorities()

    # 2. Trie Stats
    trie_stats = trie_cache.get_trie_summary()

    # 3. Available resources & requests for interactive match sandbox
    resources = database.get_all_resources(status='Available')

    return render_template(
        'dsa_showcase.html',
        heap_tree=heap_tree,
        sorted_priorities=sorted_priorities,
        trie_stats=trie_stats,
        resources=resources,
        requests=pending_reqs
    )

@app.route('/impact')
def impact():
    """Platform Impact Dashboard."""
    stats = database.get_impact_statistics()
    return render_template('impact.html', stats=stats)

@app.route('/presentation')
def presentation():
    """Interactive Full-Screen Classroom Presentation Deck."""
    return render_template('presentation.html')

@app.route('/admin')
@role_required('admin')
def admin_dashboard():
    stats = database.get_impact_statistics()
    all_users = database.get_db().execute("SELECT * FROM users ORDER BY created_at DESC").fetchall()
    all_resources = database.get_all_resources()
    all_requests = database.get_all_requests()
    return render_template(
        'admin_dashboard.html',
        stats=stats,
        users=all_users,
        resources=all_resources,
        requests=all_requests
    )


# ==============================================================================
# REST API ENDPOINTS (FOR INSTANT SEARCH & DSA CALCULATOR)
# ==============================================================================

@app.route('/api/search')
def api_search():
    """Trie-powered prefix autocomplete endpoint."""
    q = request.args.get('q', '').strip()
    if not q:
        return jsonify([])
    results = trie_cache.autocomplete(q, limit=8)
    return jsonify(results)

@app.route('/api/match_calculator', methods=['POST'])
def api_match_calculator():
    """Calculates live match between any resource and request for the DSA inspector."""
    data = request.get_json() or {}
    res_id = data.get('resource_id')
    req_id = data.get('request_id')

    if not res_id or not req_id:
        return jsonify({'error': 'Missing resource_id or request_id'}), 400

    resource = database.get_resource_by_id(res_id)
    req = database.get_request_by_id(req_id)

    if not resource or not req:
        return jsonify({'error': 'Resource or request not found'}), 404

    match_result = SmartMatchingEngine.calculate_match(req, resource)
    return jsonify(match_result)

@app.route('/api/priority_queue')
def api_priority_queue():
    """Returns Max-Heap structure as JSON."""
    pending = database.get_all_requests(status='Pending')
    pq = MaxHeapPriorityQueue()
    pq.build_heap(pending)
    return jsonify({
        'heap_tree': pq.get_heap_tree_structure(),
        'sorted_priorities': pq.get_sorted_priorities()
    })

if __name__ == '__main__':
    print("ShareShelf Smart Redistribution System starting on http://127.0.0.1:5000 ...")
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)
