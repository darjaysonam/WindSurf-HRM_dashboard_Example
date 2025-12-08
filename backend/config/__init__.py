# config/__init__.py
"""Configuration package for HRM Dashboard.
Provides a base Config class and environment‑specific subclasses.
"""

class Config:
    """Base configuration shared by all environments."""
    SECRET_KEY = "a-very-secret-key"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Email defaults (can be overridden)
    MAIL_SERVER = "smtp.googlemail.com"
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = None
    MAIL_PASSWORD = None

class DevelopmentConfig(Config):
    DEBUG = True
    import os
    BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'hrm_dev.db')}"

class ProductionConfig(Config):
    DEBUG = False
    # Expect DATABASE_URL env var for production DB
    import os
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///instance/hrm.db')
