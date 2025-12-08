from backend.app import create_app
from hrm_system import db
from hrm_system.models import User, Employee
from datetime import date

app = create_app()

def fix_hr_data():
    with app.app_context():
        # 1. Fix HR User
        hr_email = 'hr@cfrbhutan.com'
        hr_user = User.query.filter_by(email=hr_email).first()
        if hr_user:
            print(f"Found HR User: {hr_user.username}")
            # Check Employee record
            emp = Employee.query.filter_by(email=hr_email).first()
            if not emp:
                print("Creating Employee record for HR...")
                emp = Employee(
                    name='Tshering Phelgyel',
                    email=hr_email,
                    position='HR Manager',
                    user_id=hr_user.id,
                    phone_number='17000000',
                    cid_no='10000000000',
                    hire_date=date(2020, 1, 1)
                )
                db.session.add(emp)
            else:
                print("Updating existing HR Employee record...")
                emp.user_id = hr_user.id # Link if not linked
                emp.name = 'Tshering Phelgyel' # Ensure name
                emp.phone_number = '17000000'
                emp.cid_no = '1111111111'
                emp.hire_date = date(2020, 1, 1)
            
            db.session.commit()
            print("HR Data Fixed.")

        # 2. Fix Admin User
        admin_email = 'admin@cfrbhutan.com'
        admin_user = User.query.filter_by(email=admin_email).first()
        if admin_user:
            print(f"Found Admin User: {admin_user.username}")
            emp = Employee.query.filter_by(email=admin_email).first()
            if not emp:
                print("Creating Employee record for Admin...")
                emp = Employee(
                    name='Rigzin Wangyel',
                    email=admin_email,
                    position='System Admin',
                    user_id=admin_user.id,
                    phone_number='17000001',
                    cid_no='10000000001',
                    hire_date=date(2020, 1, 1)
                )
                db.session.add(emp)
            else:
                 print("Updating existing Admin Employee record...")
                 emp.user_id = admin_user.id
                 emp.name = 'Rigzin Wangyel'
                 db.session.commit()
            db.session.commit()
            print("Admin Data Fixed.")

if __name__ == '__main__':
    fix_hr_data()
