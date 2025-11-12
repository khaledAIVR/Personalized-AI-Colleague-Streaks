from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from .extensions import socketio
import json
import os

db = SQLAlchemy()
DB_NAME = "database.db"


def create_app():
    app = Flask(__name__)
    with open('config.json', 'r') as config_file:
            config = json.load(config_file)
    app.config['SECRET_KEY'] = config['SECRET_KEY']
    app.config['UPLOAD_FOLDER'] = config['UPLOAD_FOLDER']
    # Convert relative database path to absolute path
    db_uri = config['SQLALCHEMY_DATABASE_URI']
    if db_uri.startswith('sqlite:///'):
        db_path = db_uri.replace('sqlite:///', '')
        if not os.path.isabs(db_path):
            db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), db_path)
        app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    else:
        app.config['SQLALCHEMY_DATABASE_URI'] = db_uri
    db.init_app(app)
    
    with app.app_context():
        from .models import User, Message, Room
        from .views import views
        from .auth import auth
        from .functions import get_admins

        app.register_blueprint(views, url_prefix='/')
        app.register_blueprint(auth, url_prefix='/')

        socketio.init_app(app)

        login_manager = LoginManager()
        login_manager.login_view = 'auth.login'
        login_manager.init_app(app)

        @login_manager.user_loader
        def load_user(id):
            return User.query.get(str(id))

        db.create_all()
        
    return app