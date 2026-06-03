from flask import Flask
from flask_login import LoginManager
from .models import db, User

login_manager = LoginManager()

class Config:
    SECRET_KEY = 'securebank-super-secret-key-1234' # VULN: Hardcoded weak secret key
    SQLALCHEMY_DATABASE_URI = 'sqlite:///db.sqlite3'
    DEBUG = True # VULN: Debug mode exposes stack traces and Werkzeug debugger
    SESSION_COOKIE_HTTPONLY = False # VULN: Session cookie accessible via JavaScript
    SESSION_COOKIE_SECURE = False
    WTF_CSRF_ENABLED = False # VULN: CSRF protection disabled globally

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'bank.login'

    from .views import bank
    app.register_blueprint(bank)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    return app
