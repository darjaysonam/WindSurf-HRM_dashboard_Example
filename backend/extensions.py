# extensions.py – Flask extensions and security setup

from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_wtf import CSRFProtect
from flask_login import LoginManager
from flask_jwt_extended import JWTManager

from flask_cors import CORS

# Rate limiting – 100 requests per hour per IP (adjust as needed)
limiter = Limiter(key_func=get_remote_address, default_limits=["100 per hour"])

# CSRF protection for forms / JSON (if using WTForms)
csrf = CSRFProtect()

# Login manager for session‑based auth
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.session_protection = "strong"

# JWT manager for token‑based API auth (optional but handy)
jwt = JWTManager()

from hrm_system import db, bcrypt, mail, migrate

def init_extensions(app):
    """Initialize all Flask extensions with the app instance."""
    # Core extensions from hrm_system
    db.init_app(app)
    bcrypt.init_app(app)
    mail.init_app(app)
    migrate.init_app(app, db)

    # Security & Utility extensions
    limiter.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    jwt.init_app(app)
    CORS(app)
