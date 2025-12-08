# backend/app.py
"""Flask application factory for the HRM Dashboard.
It loads configuration, initializes extensions, and registers blueprints.
"""
import os
from flask import Flask

# Import config classes
from .config import DevelopmentConfig, ProductionConfig

# Import extensions initializer
from .extensions import init_extensions

def create_app(config_name: str = None) -> Flask:
    """Create and configure the Flask app.
    Args:
        config_name: Optional name of the config to load ('development' or 'production').
    Returns:
        Configured Flask app instance.
    """
    # Set static folder to the frontend source (HTML, CSS, JS)
    static_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'frontend', 'src'))
    app = Flask(__name__, instance_relative_config=True, static_folder=static_path, static_url_path='')
    # Determine which config class to use
    if config_name == 'production':
        app.config.from_object(ProductionConfig)
    else:
        # Default to development
        app.config.from_object(DevelopmentConfig)

    # Load any instance config (e.g., secret keys) if present
    instance_cfg = os.path.join(app.instance_path, 'config.py')
    if os.path.isfile(instance_cfg):
        app.config.from_pyfile(instance_cfg, silent=True)

    # Initialise extensions (DB, Bcrypt, CORS, Mail, Migrate, etc.)
    init_extensions(app)

    # Initialise Swagger UI and register its blueprint
    from .routes.swagger import init_swagger, bp as swagger_bp
    init_swagger(app)
    app.register_blueprint(swagger_bp)

    # Register our new route blueprints
    from .routes import auth, employee, analytics
    app.register_blueprint(auth.bp)
    app.register_blueprint(employee.bp)
    app.register_blueprint(analytics.bp)
    
    from .routes import leave, attendance
    app.register_blueprint(leave.bp)
    app.register_blueprint(attendance.bp)

    # Serve login page at root
    @app.route('/')
    def login_page():
        return app.send_static_file('login.html')

    # Also serve login page at /login (for frontend redirects)
    @app.route('/login')
    def login_page_alias():
        return app.send_static_file('login.html')

    # Serve the dashboard UI at /dashboard
    @app.route('/dashboard')
    def index():
        return app.send_static_file('index.html')

    return app
