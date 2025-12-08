import sys
import os

# Add current directory to path
sys.path.append(os.getcwd())

from backend.app import create_app
from hrm_system import db
from hrm_system.models import User

app = create_app('development')

with app.app_context():
    print("App created successfully")
    try:
        # Create tables if they don't exist (just to be sure)
        db.create_all()
        print("Tables created/verified")
        
        # Test client
        client = app.test_client()
        
        print("Sending register request...")
        response = client.post('/auth/register', json={
            'username': 'debug_user',
            'email': 'debug@example.com',
            'password': 'password123'
        })
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Data: {response.get_json()}")
        
    except Exception as e:
        print(f"Caught exception: {e}")
        import traceback
        traceback.print_exc()
