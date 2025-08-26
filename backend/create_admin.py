from app import create_app
from models import db, User
import os
from dotenv import load_dotenv

load_dotenv()
app = create_app()
with app.app_context():
    db.create_all()
    admin_email = os.getenv('ADMIN_EMAIL', 'admin@example.com')
    admin_pass = os.getenv('ADMIN_PASSWORD', 'adminpass123')
    if not User.query.filter_by(email=admin_email).first():
        u = User(email=admin_email)
        u.set_password(admin_pass)
        u.role = 'admin'
        db.session.add(u)
        db.session.commit()
        print("Admin created:", admin_email)
    else:
        print("Admin already exists")
