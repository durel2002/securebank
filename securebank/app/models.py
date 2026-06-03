from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
import hashlib

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False) # VULN: Weak hashing, no salt
    full_name = db.Column(db.String(120))
    email = db.Column(db.String(120))
    phone = db.Column(db.String(20))
    address = db.Column(db.String(200))
    member_since = db.Column(db.String(50))

    def set_password(self, password):
        # VULN: MD5 hashing is weak and insecure
        self.password = hashlib.md5(password.encode()).hexdigest()

    def check_password(self, password):
        # VULN: Comparing weak MD5 hashes
        return self.password == hashlib.md5(password.encode()).hexdigest()

class Account(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    account_type = db.Column(db.String(50), nullable=False) # Checking / Savings / Credit
    account_number = db.Column(db.String(20), nullable=False)
    balance = db.Column(db.Float, default=0.0)

    user = db.relationship('User', backref=db.backref('accounts', lazy=True))

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(db.Integer, db.ForeignKey('account.id'), nullable=False)
    merchant = db.Column(db.String(100), nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='Completed') # Pending / Completed
    note = db.Column(db.String(255))

    account = db.relationship('Account', backref=db.backref('transactions', lazy=True))

class Statement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(db.Integer, db.ForeignKey('account.id'), nullable=False)
    month = db.Column(db.String(50), nullable=False) # e.g. "January 2024"
    file_path = db.Column(db.String(255), nullable=False)

    account = db.relationship('Account', backref=db.backref('statements', lazy=True))
