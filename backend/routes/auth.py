# backend/routes/auth.py
"""Authentication routes for the HRM Dashboard.
Provides register, login, logout, and token refresh endpoints.
Uses Flask-Login for session auth and Flask-JWT-Extended for token auth.
"""
from flask import Blueprint, request, jsonify, session, current_app as app
from werkzeug.security import generate_password_hash, check_password_hash
from ..extensions import init_extensions, csrf

from hrm_system.models import User
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity

bp = Blueprint('auth', __name__, url_prefix='/auth')
csrf.exempt(bp)

@bp.route('/register', methods=['POST'])
def register():
    print("Register endpoint hit")
    data = request.get_json()
    print(f"Register data: {data}")
    if not data:
        return jsonify({'msg': 'Missing JSON'}), 400
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    if User.query.filter((User.username == username) | (User.email == email)).first():
        return jsonify({'msg': 'User already exists'}), 409
    # First user becomes admin
    role = 'admin' if User.query.count() == 0 else 'viewer'
    hashed = generate_password_hash(password)
    user = User(username=username, email=email, password=hashed, role=role)
    from hrm_system import db
    db.session.add(user)
    db.session.commit()
    return jsonify({'msg': 'User created', 'role': role}), 201

@bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data:
        return jsonify({'msg': 'Missing JSON'}), 400
    identifier = data.get('username')  # can be username or email
    password = data.get('password')
    user = User.query.filter((User.username == identifier) | (User.email == identifier)).first()
    if user and check_password_hash(user.password, password):
        session['user_id'] = user.id
        session['role'] = user.role
        access_token = create_access_token(identity=str(user.id))
        return jsonify({'msg': 'Login successful', 'access_token': access_token, 'role': user.role}), 200
    return jsonify({'msg': 'Invalid credentials'}), 401

@bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'msg': 'Logged out'}), 200

@bp.route('/me', methods=['GET', 'PUT'])
@jwt_required()
def me():
    try:
        user_id = int(get_jwt_identity())
    except ValueError:
        return jsonify({'msg': 'Invalid token identity'}), 401
    user = User.query.get(user_id)
    if not user:
        return jsonify({'msg': 'User not found'}), 404
        
    if request.method == 'PUT':
        data = request.get_json()
        if 'username' in data:
            user.username = data['username']
        if 'email' in data:
            user.email = data['email']
        
        if 'password' in data and data['password']:
            user.password = generate_password_hash(data['password'])

        # Handle Employee Details
        from hrm_system.models import Employee
        from datetime import datetime
        
        emp = user.employee
        # If no linked employee, try to find by email or create new
        if not emp:
            emp = Employee.query.filter_by(email=user.email).first()
            if emp:
                emp.user_id = user.id
            else:
                # Create rudimentary employee record
                emp = Employee(
                    name=data.get('name') or user.username,
                    email=user.email,
                    user_id=user.id,
                    position='Staff' # Default
                )
                db.session.add(emp)
        
        # Update fields
        if 'name' in data: emp.name = data['name']
        if 'phone_number' in data: emp.phone_number = data['phone_number']
        if 'cid_no' in data: emp.cid_no = data['cid_no']
        if 'join_date' in data and data['join_date']:
            try:
                emp.hire_date = datetime.strptime(data['join_date'], '%Y-%m-%d').date()
            except ValueError:
                pass
            
        from hrm_system import db
        try:
            db.session.commit()
            return jsonify({'msg': 'Profile updated successfully'}), 200
        except Exception as e:
            db.session.rollback()
            return jsonify({'msg': 'Update failed', 'error': str(e)}), 400

    # GET Response
    resp = {
        'username': user.username, 
        'email': user.email, 
        'role': user.role
    }
    if user.employee:
        resp.update({
            'name': user.employee.name,
            'phone_number': user.employee.phone_number,
            'cid_no': user.employee.cid_no,
            'join_date': user.employee.hire_date.isoformat() if user.employee.hire_date else None
        })
    return jsonify(resp), 200

@bp.route('/users', methods=['GET'])
@jwt_required()
def list_users():
    users = User.query.with_entities(User.username, User.email).all()
    result = [{'username': u.username, 'email': u.email} for u in users]
    return jsonify(result), 200
