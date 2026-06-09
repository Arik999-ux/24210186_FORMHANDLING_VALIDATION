"""
SIREGMA v2.0 — Sistem Registrasi Mahasiswa Baru
Flask Application Factory Pattern
"""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask_mail import Mail
from flask_migrate import Migrate

db       = SQLAlchemy()
login_mgr = LoginManager()
bcrypt   = Bcrypt()
mail     = Mail()
migrate  = Migrate()


def create_app(config_name="development"):
    app = Flask(__name__, template_folder="../templates", static_folder="../static")

    from app.config import config_map
    app.config.from_object(config_map[config_name])

    # Init extensions
    db.init_app(app)
    login_mgr.init_app(app)
    bcrypt.init_app(app)
    mail.init_app(app)
    migrate.init_app(app, db)

    login_mgr.login_view     = "auth.login"
    login_mgr.login_message  = "Silakan login terlebih dahulu."
    login_mgr.login_message_category = "warning"

    # Register blueprints
    from app.controllers.main_controller   import main_bp
    from app.controllers.auth_controller   import auth_bp
    from app.controllers.mhs_controller    import mhs_bp
    from app.controllers.admin_controller  import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp,  url_prefix="/auth")
    app.register_blueprint(mhs_bp,   url_prefix="/mahasiswa")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    return app
