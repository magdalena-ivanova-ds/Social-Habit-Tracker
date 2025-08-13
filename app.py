from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import os
from apscheduler.schedulers.background import BackgroundScheduler
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

db = SQLAlchemy()
login_manager = LoginManager()

def create_app(test_config=None):
    """
    Factory function to create and configure the Flask application.
    """
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.urandom(24)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///habits.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SENDGRID_API_KEY'] = os.getenv('SENDGRID_API_KEY')

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'main.login'

    from models import User

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    with app.app_context():
        db.create_all()

    from routes import bp as main_bp
    app.register_blueprint(main_bp)

    scheduler = BackgroundScheduler()

    def send_weekly_reminders():
        """
        Function to send weekly reminder emails to all users.
        """
        from models import User
        from utils import send_reminder_email
        with app.app_context():
            users = User.query.all()
            for user in users:
                send_reminder_email(user.email, user.name)

    scheduler.add_job(send_weekly_reminders, trigger='cron', day_of_week='mon', hour=12, minute=0)
    scheduler.start()

    return app
