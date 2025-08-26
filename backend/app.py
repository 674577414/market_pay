import os
import pymysql
from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from dotenv import load_dotenv
import mysql.connector

from models import db, User, Vendor, VendorWallet, QRCode, Transaction
from forms import RegisterForm, LoginForm, WalletForm
from utils import generate_vendor_qr, UPLOAD_DIR
from momo import initiate_mtn_payment, verify_provider_webhook

load_dotenv()

# Ensure PyMySQL is used for MySQL
pymysql.install_as_MySQLdb()

# -----------------------------
# MySQL: Create Database if Not Exists
# -----------------------------
def create_database_if_not_exists():
    db_config = {
        'host': '127.0.0.1',
        'user': 'root',        # Replace if you have a password
        'password': '',        # Replace with your MySQL password
    }
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    cursor.execute(
        "CREATE DATABASE IF NOT EXISTS marketpay_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
    )
    conn.commit()
    cursor.close()
    conn.close()

create_database_if_not_exists()


# -----------------------------
# Flask App Factory
# -----------------------------
def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret')

    # MySQL Database URI
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
        'DATABASE_URL',
        'mysql://root:@127.0.0.1:3306/marketpay_db'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = str(UPLOAD_DIR)

    # Initialize database
    db.init_app(app)

    # Flask-Login
    login_manager = LoginManager()
    login_manager.login_view = 'login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # ---------------------------
    # ROUTES
    # ---------------------------

    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        form = RegisterForm()
        if form.validate_on_submit():
            if User.query.filter_by(email=form.email.data).first():
                flash('Email already registered', 'danger')
                return redirect(url_for('register'))

            user = User(email=form.email.data, role='vendor')
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()

            vendor = Vendor(
                user_id=user.id,
                business_name=form.business_name.data,
                display_name=form.business_name.data,
                primary_phone=form.phone.data
            )
            db.session.add(vendor)
            db.session.commit()

            flash('Registered successfully. Wait for admin approval.', 'success')
            return redirect(url_for('login'))

        return render_template('register.html', form=form)

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(email=form.email.data).first()
            if user and user.check_password(form.password.data):
                login_user(user)
                flash('Logged in successfully', 'success')
                if user.role == 'admin':
                    return redirect(url_for('admin_dashboard'))
                elif user.role == 'vendor':
                    return redirect(url_for('vendor_dashboard'))
            flash('Invalid credentials', 'danger')
        return render_template('login.html', form=form)

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash('Logged out', 'info')
        return redirect(url_for('index'))

    # ---------------------------
    # Vendor Dashboard & Wallets
    # ---------------------------
    @app.route('/vendor/dashboard')
    @login_required
    def vendor_dashboard():
        if current_user.role != 'vendor':
            flash('Access denied', 'danger')
            return redirect(url_for('index'))
        vendor = current_user.vendor
        wallets = vendor.wallets
        qrcodes = vendor.qrcodes
        transactions = vendor.transactions
        return render_template('vendor_dashboard.html', vendor=vendor, wallets=wallets, qrcodes=qrcodes, transactions=transactions)

    @app.route('/vendor/wallets', methods=['POST'])
    @login_required
    def add_wallet():
        if current_user.role != 'vendor':
            flash('Access denied', 'danger')
            return redirect(url_for('index'))
        form = WalletForm()
        if form.validate_on_submit():
            vendor = current_user.vendor
            w = VendorWallet(
                vendor_id=vendor.id,
                provider=form.provider.data,
                wallet_number=form.wallet_number.data,
                label=form.label.data or form.provider.data
            )
            db.session.add(w)
            db.session.commit()
            flash('Wallet added', 'success')
        return redirect(url_for('vendor_dashboard'))

    # ---------------------------
    # QR Code Generation
    # ---------------------------
    @app.route('/vendor/qrcode/generate', methods=['POST'])
    @login_required
    def generate_qr():
        if current_user.role != 'vendor':
            flash('Access denied', 'danger')
            return redirect(url_for('index'))
        vendor = current_user.vendor
        label = request.form.get('label') or f"vendor-{vendor.id}"
        qr_path = generate_vendor_qr(vendor.id, label)
        qr = QRCode(vendor_id=vendor.id, label=label, file_path=qr_path, active=True)
        db.session.add(qr)
        db.session.commit()
        flash('QR code generated', 'success')
        return redirect(url_for('vendor_dashboard'))

    @app.route('/uploads/<filename>')
    def uploaded_file(filename):
        path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        if os.path.exists(path):
            return send_file(path)
        return "Not found", 404

    # ---------------------------
    # Admin Dashboard
    # ---------------------------
    @app.route('/admin')
    @login_required
    def admin_dashboard():
        if current_user.role != 'admin':
            flash('Access denied', 'danger')
            return redirect(url_for('index'))
        vendors = Vendor.query.order_by(Vendor.created_at.desc()).all()
        transactions = Transaction.query.order_by(Transaction.created_at.desc()).limit(50).all()
        return render_template('admin_dashboard.html', vendors=vendors, transactions=transactions)

    @app.route('/admin/vendor/<int:vendor_id>/approve', methods=['POST'])
    @login_required
    def admin_approve_vendor(vendor_id):
        if current_user.role != 'admin':
            return "forbidden", 403
        vendor = Vendor.query.get_or_404(vendor_id)
        vendor.status = 'active'
        db.session.commit()
        flash('Vendor approved', 'success')
        return redirect(url_for('admin_dashboard'))

    return app


# -----------------------------
# Run App & Create Tables
# -----------------------------
if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()  # Creates all tables in MySQL automatically
    app.run(debug=True, host='0.0.0.0', port=5000)
