from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_mail import Mail
from flask import Flask


app = Flask(__name__)
app.config.from_pyfile("config.py")
login_manager = LoginManager(app)
db = SQLAlchemy(app)
mail = Mail(app)


from app import routes, models


with app.app_context():
    db.create_all()