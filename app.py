import oracledb
from flask import Flask, g, session
from flask_session import Session
from config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize server-side sessions
    Session(app)

    # Initialize Oracle Client (Thin mode by default)
    # oracledb.init_oracle_client() # Uncomment if you need thick mode

    # Manage database connection per request
    @app.before_request
    def get_db():
        if 'db' not in g:
            try:
                # Use Thin mode connection
                g.db = oracledb.connect(
                    user=app.config['DB_USER'],
                    password=app.config['DB_PASSWORD'],
                    dsn=app.config['DB_DSN']
                )
                g.db.autocommit = False # We'll manage transactions manually
            except oracledb.Error as e:
                print(f"Database connection error: {e}")
                g.db = None

    @app.teardown_appcontext
    def close_db(error):
        db = g.pop('db', None)
        if db is not None:
            db.close()

    # Register Blueprints
    from routes.auth import auth_bp
    from routes.menu import menu_bp
    from routes.orders import orders_bp
    from routes.inventory import inventory_bp
    from routes.reports import reports_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(menu_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(reports_bp)

    @app.route('/')
    def index():
        from flask import redirect, url_for
        return redirect(url_for('menu.view_menu'))

    return app

# Export top-level app instance for Vercel serverless deployment
app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
