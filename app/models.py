from flask_login import UserMixin
from datetime import datetime
from app import db, login_manager


class User(db.Model, UserMixin):
    id       = db.Column(db.Integer(), primary_key=True)
    email    = db.Column(db.String(), nullable=False, unique=True)
    password = db.Column(db.String(16), nullable=False)
    name     = db.Column(db.String(16), default="")
    surname  = db.Column(db.String(25), default="")
    phone    = db.Column(db.String(10), default="")
    role     = db.Column(db.String(), default="user")
    pets     = db.relationship("Pet", backref="owner", lazy="dynamic")


class Pet(db.Model):
    id          = db.Column(db.Integer(), primary_key=True)
    name        = db.Column(db.String(32), default="Безымянный")
    birth       = db.Column(db.String(), default=str(datetime.now().date()))
    owner_id    = db.Column(db.Integer, db.ForeignKey("user.id"))
    opinions    = db.relationship("Opinion", backref="pet", lazy="dynamic")


class Opinion(db.Model):
    id      = db.Column(db.Integer(), primary_key=True)
    name    = db.Column(db.String(), default="Общий осмотр")
    date    = db.Column(db.String(), default=str(datetime.now().date()))
    content = db.Column(db.String(), default="")
    healing = db.Column(db.String(), default="")
    comment = db.Column(db.String(), default="")
    pet_id  = db.Column(db.Integer, db.ForeignKey("pet.id"))


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(user_id)
