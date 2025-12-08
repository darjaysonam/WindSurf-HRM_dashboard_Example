# backend/routes/employee.py
"""Employee management routes.
Provides CRUD operations, pagination, and role‑based access control.
All responses are JSON.
"""
from flask import Blueprint, request, jsonify, session, current_app as app
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..extensions import init_extensions
from hrm_system import db
from hrm_system.models import Employee, User, LeaveRequest

bp = Blueprint('employee', __name__, url_prefix='/employees')

# ... existing code ...

@bp.route('', methods=['GET'])
@jwt_required()
def list_employees():
    current_user_id = int(get_jwt_identity())
    user = User.query.get(current_user_id)
    
    print(f"DEBUG: Checking access for User={user.username}, Role={user.role}, Email={user.email}")
    allowed_emails = ['hr@cfrbhutan.com', 'admin@cfrbhutan.com', 'hr@cfrbhutan', 'admin@cfrbhutan']
    if user.role not in ['admin', 'manager'] and (user.email or '').strip().lower() not in allowed_emails:
        print("DEBUG: Access Denied")
        return jsonify({'msg': 'Unauthorized'}), 403

    # Pagination parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 100, type=int) # Increased to show all
    
    # Query Users to list ALL registered users
    query = User.query
    
    # Optional filters
    name = request.args.get('name')
    if name:
        query = query.outerjoin(Employee).filter(
            (User.username.ilike(f"%{name}%")) | 
            (Employee.name.ilike(f"%{name}%"))
        )
        
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    employees = []
    for u in pagination.items:
        # Calculate Leave Balance
        leaves = LeaveRequest.query.filter_by(user_id=u.id, status='approved').all()
        used_annual = sum(l.days for l in leaves if l.leave_type == 'Annual')
        used_casual = sum(l.days for l in leaves if l.leave_type in ['Sick', 'Personal'])
        bal_annual = max(0, 30 - used_annual)
        bal_casual = max(0, 10 - used_casual)
        
        emp = u.employee
        employees.append({
            'id': u.id,
            'name': (emp.name if emp and emp.name else u.username),
            'email': u.email,
            'phone_number': emp.phone_number if emp else '-',
            'join_date': emp.hire_date.isoformat() if (emp and emp.hire_date) else None,
            'cid_no': emp.cid_no if emp else '-',
            'position': emp.position if emp else 'User',
            'nationality': emp.nationality if emp else None,
            'performance_score': emp.performance_score if emp else None,
            'leave_balance': f"Ann: {bal_annual}, Cas: {bal_casual}"
        })

    return jsonify({
        'employees': employees,
        'total': pagination.total,
        'page': page,
        'pages': pagination.pages,
    })
