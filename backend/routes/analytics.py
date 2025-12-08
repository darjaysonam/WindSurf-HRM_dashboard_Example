# backend/routes/analytics.py
"""Analytics endpoints for HRM KPI data.
Provides JSON summaries for headcount, turnover rate, gender diversity, and average performance.
"""
from flask import Blueprint, jsonify, request, session
from hrm_system import db
from hrm_system.models import Employee, Attendance, LeaveRequest
from datetime import datetime, timedelta
from sqlalchemy import func

bp = Blueprint('analytics', __name__, url_prefix='/analytics')

@bp.route('/present_today', methods=['GET'])
def present_today():
    today = datetime.utcnow().date()
    # Count unique users present today
    count = Attendance.query.filter_by(date=today, status='present').count()
    return jsonify({'present': count})

@bp.route('/pending_leaves', methods=['GET'])
def pending_leaves():
    count = LeaveRequest.query.filter_by(status='pending').count()
    return jsonify({'pending': count})

@bp.route('/turnover', methods=['GET'])
def turnover():
    # Simple turnover: employees hired in last 12 months vs total
    one_year_ago = datetime.utcnow() - timedelta(days=365)
    hired_last_year = Employee.query.filter(Employee.hire_date >= one_year_ago).count()
    total = Employee.query.count()
    rate = (hired_last_year / total * 100) if total else 0
    return jsonify({'turnover_rate_percent': round(rate, 2)})

@bp.route('/performance', methods=['GET'])
def performance():
    avg_score = db.session.query(func.avg(Employee.performance_score)).scalar() or 0
    return jsonify({'average_performance_score': round(float(avg_score), 2)})
