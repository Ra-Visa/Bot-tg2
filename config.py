# config.py
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get values from environment variables
USER_BOT_TOKEN = os.getenv("USER_BOT_TOKEN")
ADMIN_BOT_TOKEN = os.getenv("ADMIN_BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", 0))
QR_IMAGE = os.getenv("QR_IMAGE", "qr_code.jpg")
DATABASE = os.getenv("DATABASE", "bot_database.db")

# Debug information
print("=" * 50)
print("🔧 CONFIG DEBUG INFORMATION")
print("=" * 50)
print(f"USER_BOT_TOKEN exists: {'✅' if USER_BOT_TOKEN and USER_BOT_TOKEN != 'YOUR_USER_BOT_TOKEN_HERE' else '❌'}")
print(f"ADMIN_BOT_TOKEN exists: {'✅' if ADMIN_BOT_TOKEN and ADMIN_BOT_TOKEN != 'YOUR_ADMIN_BOT_TOKEN_HERE' else '❌'}")
print(f"ADMIN_ID: {ADMIN_ID} ({'✅ Valid' if ADMIN_ID > 0 else '❌ Invalid'})")
print(f"QR_IMAGE: {QR_IMAGE}")
print(f"DATABASE: {DATABASE}")
print("=" * 50)

# Validate required variables
if not USER_BOT_TOKEN or USER_BOT_TOKEN == "YOUR_USER_BOT_TOKEN_HERE":
    print("❌ USER_BOT_TOKEN is not set in .env file")
    raise ValueError("USER_BOT_TOKEN is not set in .env file")
    
if not ADMIN_BOT_TOKEN or ADMIN_BOT_TOKEN == "YOUR_ADMIN_BOT_TOKEN_HERE":
    print("❌ ADMIN_BOT_TOKEN is not set in .env file")
    raise ValueError("ADMIN_BOT_TOKEN is not set in .env file")
    
if not ADMIN_ID or ADMIN_ID == 0:
    print("❌ ADMIN_ID is not set in .env file")
    raise ValueError("ADMIN_ID is not set in .env file")

# Create QR code if not exists
def create_qr_code():
    if not os.path.exists(QR_IMAGE):
        import qrcode
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data("Scan to pay")
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        img.save(QR_IMAGE)
        print(f"✅ Created QR code: {QR_IMAGE}")

# Initialize QR code
create_qr_code()