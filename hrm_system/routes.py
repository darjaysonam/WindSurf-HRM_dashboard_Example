from flask import request, jsonify, session, render_template
from . import db, bcrypt
from .models import User, Employee, Message
from flask import current_app as app

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    hashed_password = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    # First user to register is an admin, others are viewers
    if User.query.count() == 0:
        role = 'admin'
    else:
        role = 'viewer'
    new_user = User(username=data['username'], email=data['email'], password=hashed_password, role=role)
    # Link to an existing employee record if the email matches
    employee = Employee.query.filter_by(email=data['email']).first()
    if employee:
        employee.user_id = new_user.id
    db.session.add(new_user)
    db.session.commit()
    return jsonify({'message': 'User registered successfully'}), 201

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter((User.username == data['username']) | (User.email == data['username'])).first()
    if user and bcrypt.check_password_hash(user.password, data['password']):
        session['user_id'] = user.id
        session['role'] = user.role
        return jsonify({'message': 'Login successful', 'role': user.role})
    return jsonify({'message': 'Invalid credentials'}), 401

@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'message': 'Logout successful'})

@app.route('/current-user', methods=['GET'])
def current_user():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'message': 'Unauthorized'}), 401
    user = User.query.get(user_id)
    return jsonify({'username': user.username, 'email': user.email})

@app.route('/employees', methods=['POST'])
def add_employee():
    if session.get('role') not in ['admin', 'editor']:
        return jsonify({'message': 'Unauthorized'}), 403
    data = request.get_json()
    user = User.query.filter_by(email=data['email']).first()
    new_employee = Employee(name=data['name'], email=data['email'], position=data['position'], user_id=user.id if user else None)
    db.session.add(new_employee)
    db.session.commit()
    return jsonify({'message': 'Employee added successfully'}), 201

@app.route('/employees/<int:id>', methods=['PUT'])
def update_employee(id):
    if session.get('role') not in ['admin', 'editor']:
        return jsonify({'message': 'Unauthorized'}), 403
    data = request.get_json()
    employee = Employee.query.get_or_404(id)
    employee.name = data['name']
    employee.email = data['email']
    employee.position = data['position']
    db.session.commit()
    return jsonify({'message': 'Employee updated successfully'})

@app.route('/employees/<int:id>', methods=['DELETE'])
def delete_employee(id):
    if session.get('role') != 'admin':
        return jsonify({'message': 'Unauthorized'}), 403
    employee = Employee.query.get_or_404(id)
    db.session.delete(employee)
    db.session.commit()
    return jsonify({'message': 'Employee deleted successfully'})

@app.route('/employees', methods=['GET'])
def get_employees():
    employees = Employee.query.all()
    output = []
    for emp in employees:
        emp_data = {'id': emp.id, 'name': emp.name, 'email': emp.email, 'position': emp.position}
        output.append(emp_data)
    return jsonify({'employees': output})

@app.route('/send-message', methods=['POST'])
def send_message():
    sender_id = session.get('user_id')
    if not sender_id:
        return jsonify({'message': 'Unauthorized'}), 403
    data = request.get_json()
    recipient_user = User.query.filter_by(email=data['to']).first()
    if not recipient_user:
        return jsonify({'message': 'Recipient not found'}), 404
    recipient_id = recipient_user.id
    new_message = Message(sender_id=sender_id,
                          recipient_id=recipient_id,
                          subject=data['subject'],
                          body=data['body'])
    db.session.add(new_message)
    db.session.commit()
    return jsonify({'message': 'Message sent successfully'}), 201

@app.route('/messages', methods=['GET'])
def get_messages():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'message': 'Unauthorized'}), 403

    messages = Message.query.filter_by(recipient_id=user_id).order_by(Message.timestamp.desc()).all()
    output = []
    for msg in messages:
        sender = User.query.get(msg.sender_id)
        output.append({
            'id': msg.id,
            'sender': sender.username,
            'subject': msg.subject,
            'body': msg.body,
            'timestamp': msg.timestamp.strftime('%Y-%m-%d %H:%M:%S')
        })
    return jsonify({'messages': output})
