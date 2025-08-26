from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

# -----------------------------
# User Model
# -----------------------------
class User(UserMixin, db.Model):
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), default='vendor')  # admin, vendor
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    vendor = db.relationship('Vendor', backref='user', uselist=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_active(self):
        # Required by Flask-Login
        return True


# -----------------------------
# Vendor Model
# -----------------------------
class Vendor(db.Model):
    __tablename__ = 'vendor'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    business_name = db.Column(db.String(150), nullable=False)
    display_name = db.Column(db.String(150), nullable=False)
    primary_phone = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, active
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    wallets = db.relationship('VendorWallet', backref='vendor', lazy=True)
    qrcodes = db.relationship('QRCode', backref='vendor', lazy=True)
    transactions = db.relationship('Transaction', backref='vendor', lazy=True)


# -----------------------------
# Vendor Wallet
# -----------------------------
class VendorWallet(db.Model):
    __tablename__ = 'vendor_wallet'
    
    id = db.Column(db.Integer, primary_key=True)
    vendor_id = db.Column(db.Integer, db.ForeignKey('vendor.id'), nullable=False)
    provider = db.Column(db.String(50), nullable=False)  # MTN, Orange, etc.
    wallet_number = db.Column(db.String(50), nullable=False)
    label = db.Column(db.String(50), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    transactions = db.relationship('Transaction', backref='wallet', lazy=True)


# -----------------------------
# QR Code Model
# -----------------------------
class QRCode(db.Model):
    __tablename__ = 'qrcode'
    
    id = db.Column(db.Integer, primary_key=True)
    vendor_id = db.Column(db.Integer, db.ForeignKey('vendor.id'), nullable=False)
    label = db.Column(db.String(100), nullable=False)
    file_path = db.Column(db.String(200), nullable=False)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# -----------------------------
# Transaction Model
# -----------------------------
class Transaction(db.Model):
    __tablename__ = 'transaction'
    
    id = db.Column(db.Integer, primary_key=True)
    vendor_id = db.Column(db.Integer, db.ForeignKey('vendor.id'), nullable=False)
    wallet_id = db.Column(db.Integer, db.ForeignKey('vendor_wallet.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    provider = db.Column(db.String(50), nullable=False)
    provider_txn_id = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(50), default='pending')  # pending, completed, failed
    raw_response = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
