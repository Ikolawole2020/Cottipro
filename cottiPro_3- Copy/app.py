from flask import Flask, redirect, request
from extensions import db, login_manager
from models import User
import click
from flask_migrate import Migrate
from sqlalchemy import event
import os

# Configure login manager
login_manager.login_view = 'auth.login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def create_app():
    app = Flask(__name__)
    migrate = Migrate(app, db)
    app.config['SECRET_KEY'] = 'your-secret-key-here'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        'connect_args': {'check_same_thread': False}
    }
    
    # Force HTTPS in production
    @app.before_request
    def force_https():
        if not request.is_secure and os.environ.get('FLASK_ENV') == 'production':
            return redirect(request.url.replace('http://', 'https://'), code=301)
    
    # Email configuration
    app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', 587))
    app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', 'True').lower() == 'true'
    app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME', 'bosstaj630@gmail.com')
    app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD', 'xvuvvlfcchllvfrm')
    app.config['MAIL_FROM_EMAIL'] = os.environ.get('MAIL_FROM_EMAIL', 'bosstaj630@gmail.com')
    app.config['MAIL_FROM_NAME'] = os.environ.get('MAIL_FROM_NAME', 'BitVista')
    
    db.init_app(app)
    login_manager.init_app(app)
    
    # Enable foreign key constraints for SQLite (must be after db.init_app)
    with app.app_context():
        @event.listens_for(db.engine, "connect")
        def set_sqlite_pragma(dbapi_conn, connection_record):
            cursor = dbapi_conn.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()
    
    # Register blueprints
    from routes import main, auth, admin
    app.register_blueprint(main)
    app.register_blueprint(auth)
    app.register_blueprint(admin)
    
    # CLI command to create admin user
    @app.cli.command("create-admin")
    @click.argument("email")
    @click.argument("password")
    def create_admin(email, password):
        """Create an admin user from the command line"""
        with app.app_context():
            # Check if user already exists
            if User.query.filter_by(email=email).first():
                print(f"Error: User with email {email} already exists")
                return
            
            # Create admin user
            admin_user = User(
                email=email,
                password=password,
                is_admin=True
            )

            
            db.session.add(admin_user)
            db.session.commit()
            
            print(f"Successfully created admin user: {email}")

    return app

if __name__ == "__main__":
    # Check for SSL certificate paths
    cert_path = os.environ.get('SSL_CERT_PATH', 'cert.pem')
    key_path = os.environ.get('SSL_KEY_PATH', 'key.pem')
    
    app = create_app()
    with app.app_context():
        db.create_all()
    
    # Run with SSL if certificates exist
    if os.path.exists(cert_path) and os.path.exists(key_path):
        print(f"Starting with HTTPS on port 5000...")
        app.run(debug=True, host='0.0.0.0', port=5000,
                ssl_context=(cert_path, key_path))
    else:
        # For production, use a reverse proxy (nginx) with SSL
        print("SSL certificates not found. For production, use a reverse proxy with SSL.")
        print("To enable HTTPS:")
        print("1. Get SSL certificates (e.g., from Let's Encrypt)")
        print("2. Set environment variables SSL_CERT_PATH and SSL_KEY_PATH")
        print("3. Or use nginx/Apache as reverse proxy with SSL")
        app.run(debug=True, host='0.0.0.0', port=5000)
