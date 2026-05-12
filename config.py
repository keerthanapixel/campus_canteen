import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'super-secret-canteen-key'
    
    # Oracle DB Configuration
    # Replace these with your actual Oracle Database credentials
    DB_USER = os.environ.get('DB_USER') or 'system'
    DB_PASSWORD = os.environ.get('DB_PASSWORD') or 'system'
    
    # Format: host:port/service_name
    # Common for XE: 'localhost:1521/XE' or 'localhost:1521/XEPDB1'
    DB_DSN = os.environ.get('DB_DSN') or 'localhost:1521/XE'
    
    # Flask-Session Config
    SESSION_TYPE = 'filesystem'
    SESSION_PERMANENT = False
    SESSION_USE_SIGNER = True
