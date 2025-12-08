from flask import Blueprint, request, jsonify
from hrm_system import db
from hrm_system.models import Attendance, User
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from ..extensions import csrf

bp = Blueprint('attendance', __name__, url_prefix='/attendance')
csrf.exempt(bp)

@bp.route('/checkin', methods=['POST'])
@jwt_required()
def checkin():
    user_id = int(get_jwt_identity())
    now = datetime.now()
    today = now.date()
    
    # Check if already checked in
    existing = Attendance.query.filter_by(user_id=user_id, date=today).first()
    if existing:
        return jsonify({'msg': 'Already checked in today'}), 400
        
    att = Attendance(
        user_id=user_id,
        date=today,
        check_in=now,
        status='present'
    )
    db.session.add(att)
    db.session.commit()
    return jsonify({'msg': 'Checked in'}), 200

@bp.route('/checkout', methods=['POST'])
@jwt_required()
def checkout():
    user_id = int(get_jwt_identity())
    today = datetime.now().date()
    
    att = Attendance.query.filter_by(user_id=user_id, date=today).first()
    if not att:
        return jsonify({'msg': 'No check-in found for today'}), 400
        
    att.check_out = datetime.now()
    db.session.commit()
    return jsonify({'msg': 'Checked out'}), 200

@bp.route('', methods=['GET'])
@jwt_required()
def get_attendance():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    if user.role in ['admin', 'manager']:
        recs = Attendance.query.order_by(Attendance.date.desc()).all()
    else:
        recs = Attendance.query.filter_by(user_id=user_id).order_by(Attendance.date.desc()).all()
        
    return jsonify([{
        'user': r.user.username,
        'date': r.date.isoformat(),
        'check_in': r.check_in.isoformat() if r.check_in else None,
        'check_out': r.check_out.isoformat() if r.check_out else None,
        'status': r.status
    } for r in recs])
