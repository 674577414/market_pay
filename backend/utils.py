import qrcode
import os
from datetime import datetime

# Folder to save QR codes
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), 'uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)


def generate_vendor_qr(vendor_id, label):
    """
    Generate a QR code for a vendor.
    The QR encodes a URL pointing to the vendor QR payment page.
    Returns the file path of the saved QR code image.
    """
    from flask import url_for

    # Create QR code data (could be absolute URL)
    qr_data = f"{vendor_id}/{label}"  # Simple data. In production, use full URL.

    # Generate QR code image
    qr_img = qrcode.QRCode(version=1, box_size=10, border=4)
    qr_img.add_data(qr_data)
    qr_img.make(fit=True)
    img = qr_img.make_image(fill_color="black", back_color="white")

    # Save image with timestamp
    filename = f"vendor_{vendor_id}_{label}_{int(datetime.now().timestamp())}.png"
    file_path = os.path.join(UPLOAD_DIR, filename)
    img.save(file_path)

    return file_path
