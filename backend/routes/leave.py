from flask import Blueprint, request, jsonify
from hrm_system import db
from hrm_system.models import LeaveRequest, User
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from ..extensions import csrf

bp = Blueprint('leave', __name__, url_prefix='/leave')
csrf.exempt(bp)

@bp.route('', methods=['GET'])
@jwt_required()
def get_leaves():
    current_user_id = int(get_jwt_identity())
    user = User.query.get(current_user_id)
    
    allowed_emails = ['hr@cfrbhutan.com', 'admin@cfrbhutan.com', 'hr@cfrbhutan', 'admin@cfrbhutan']
    if user.role in ['admin', 'manager'] or user.email in allowed_emails:
        leaves = LeaveRequest.query.order_by(LeaveRequest.start_date.desc()).all()
    else:
        leaves = LeaveRequest.query.filter_by(user_id=current_user_id).order_by(LeaveRequest.start_date.desc()).all()
        
    return jsonify([{
        'id': l.id,
        'user': l.user.username,
        'start_date': l.start_date.isoformat(),
        'end_date': l.end_date.isoformat(),
        'type': l.leave_type,
        'days': l.days,
        'status': l.status,
        'reason': l.reason
    } for l in leaves])

@bp.route('', methods=['POST'])
@jwt_required()
def request_leave():
    current_user_id = int(get_jwt_identity())
    data = request.get_json()
    
    print(f"Leave request data: {data}")
    try:
        start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
        end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'msg': 'Invalid date format'}), 400

    # Prevent past dates (allow today)
    if start_date < datetime.now().date():
        return jsonify({'msg': 'Start date cannot be in the past'}), 400

    days = (end_date - start_date).days + 1
    if days < 1:
        return jsonify({'msg': 'End date must be after start date'}), 400
    
    leave = LeaveRequest(
        user_id=current_user_id,
        subject=data.get('subject'),
        start_date=start_date,
        end_date=end_date,
        leave_type=data['leave_type'],
        days=days,
        reason=data.get('reason')
    )
    db.session.add(leave)
    db.session.commit()
    return jsonify({'msg': 'Leave requested'}), 201

@bp.route('/<int:id>/status', methods=['PUT'])
@jwt_required()
def update_status(id):
    current_user_id = int(get_jwt_identity())
    user = User.query.get(current_user_id)
    
    allowed_emails = ['hr@cfrbhutan.com', 'admin@cfrbhutan.com', 'hr@cfrbhutan', 'admin@cfrbhutan']
    if user.role not in ['admin', 'manager'] and user.email not in allowed_emails:
        return jsonify({'msg': 'Unauthorized'}), 403
        
    leave = LeaveRequest.query.get_or_404(id)
    data = request.get_json()
    leave.status = data['status']
    db.session.commit()
    return jsonify({'msg': 'Status updated'})
@bp.route('/balance', methods=['GET'])
@jwt_required()
def get_balance():
    current_user_id = int(get_jwt_identity())
    leaves = LeaveRequest.query.filter_by(user_id=current_user_id, status='approved').all()
    
    used_annual = sum(l.days for l in leaves if l.leave_type == 'Annual')
    used_personal = sum(l.days for l in leaves if l.leave_type == 'Personal')
    used_sick = sum(l.days for l in leaves if l.leave_type == 'Sick')
    
    return jsonify({
        'annual': max(0, 30 - used_annual),
        'personal': max(0, 10 - used_personal),
        'sick': max(0, 10 - used_sick)
    })
