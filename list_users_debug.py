from backend.app import create_app
from hrm_system import db
from hrm_system.models import User

app = create_app()
with app.app_context():
    users = User.query.all()
    print("--- USERS IN DB ---")
    for u in users:
        print(f"ID: {u.id} | Username: '{u.username}' | Email: '{u.email}' | Role: '{u.role}'")
    print("-------------------")
