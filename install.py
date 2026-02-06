# main.py
import subprocess
import sys
import time
import signal
import os

def signal_handler(sig, frame):
    print('\n🛑 បិទ Bots...')
    sys.exit(0)

def install_requirements():
    """Install requirements from requirements.txt"""
    requirements_file = "requirements.txt"
    
    if os.path.exists(requirements_file):
        print("📦 កំពុងដំឡើង packages ពី requirements.txt...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", requirements_file])
            print("✅ ដំឡើង packages បានជោគជ័យ!")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ មិនអាចដំឡើង packages: {e}")
            return False
    else:
        print("❌ requirements.txt មិនមាន!")
        print("📝 កំពុងបង្កើត requirements.txt...")
        
        # Create requirements.txt
        requirements_content = """python-telegram-bot==20.7
pillow
qrcode
python-dotenv
requests"""
        
        with open(requirements_file, "w", encoding="utf-8") as f:
            f.write(requirements_content)
        print(f"✅ បានបង្កើត {requirements_file}")
        
        # Try to install again
        print("📦 កំពុងដំឡើង packages...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", requirements_file])
            print("✅ ដំឡើង packages បានជោគជ័យ!")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ មិនអាចដំឡើង packages: {e}")
            return False

def check_env_file():
    """Check if .env file exists"""
    env_file = ".env"
    
    if not os.path.exists(env_file):
        print("❌ .env file មិនមាន!")
        print("📝 កំពុងបង្កើត .env file...")
        
        # Create .env file with template
        env_content = """# Telegram Bot Tokens - សូមបំពេញព័ត៌មានខាងក្រោម
USER_BOT_TOKEN=YOUR_USER_BOT_TOKEN_HERE
ADMIN_BOT_TOKEN=YOUR_ADMIN_BOT_TOKEN_HERE
ADMIN_ID=YOUR_TELEGRAM_ID_HERE

# File paths
QR_IMAGE=qr.jpg
DATABASE=bot_database.db"""
        
        with open(env_file, "w", encoding="utf-8") as f:
            f.write(env_content)
        print(f"✅ បានបង្កើត {env_file}")
        print("⚠️  សូមកែសម្រួល .env file ដោយបញ្ចូល tokens របស់អ្នក!")
        print("   បន្ទាប់មក run ម្តងទៀត។")
        return False
    
    # Check if .env has actual tokens or still using placeholder
    with open(env_file, "r", encoding="utf-8") as f:
        content = f.read()
        
    if "YOUR_USER_BOT_TOKEN_HERE" in content or "YOUR_TELEGRAM_ID_HERE" in content:
        print("⚠️  .env file នៅតែមាន placeholder!")
        print("   សូមកែសម្រួល .env file ដោយបញ្ចូល tokens របស់អ្នក។")
        return False
    
    return True

def run_bot(bot_name, script_name):
    """Run a bot in a subprocess"""
    print(f"🚀 ចាប់ផ្តើម {bot_name}...")
    return subprocess.Popen([sys.executable, script_name])

if __name__ == '__main__':
    # Register signal handler for Ctrl+C
    signal.signal(signal.SIGINT, signal_handler)
    
    print("=" * 50)
    print("🤖 Telegram Video Selling Bot")
    print("=" * 50)
    
    # Step 1: Install requirements
    if not install_requirements():
        print("⚠️  មិនអាចបន្តទេ!")
        sys.exit(1)
    
    # Step 2: Check .env file
    if not check_env_file():
        print("\n📌 សំខាន់: អ្នកត្រូវការ:")
        print("   1. Telegram Bot tokens ពី @BotFather")
        print("   2. Telegram ID របស់អ្នកពី @userinfobot")
        print("\n   សូមកែសម្រួល .env file រួច run ម្តងទៀត។")
        sys.exit(1)
    
    # Step 3: Check other required files
    required_files = ['config.py', 'database.py', 'user_bot.py', 'admin_bot.py']
    missing_files = []
    
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("❌ ឯកសារដែលបាត់:")
        for file in missing_files:
            print(f"   - {file}")
        print("\n   សូមបង្កើតឯកសារទាំងនេះមុនពេល run។")
        sys.exit(1)
    
    # Step 4: Start bots
    print("\n" + "=" * 50)
    print("🚀 ចាប់ផ្តើម Telegram Bots...")
    print("=" * 50)
    
    user_bot_process = run_bot("User Bot", "user_bot.py")
    time.sleep(2)  # Wait a bit before starting admin bot
    admin_bot_process = run_bot("Admin Bot", "admin_bot.py")
    
    print("\n✅ Bots ដំណើរការជាស្រេច!")
    print("📱 User Bot: ត្រៀមជួបអ្នកប្រើ")
    print("👑 Admin Bot: ត្រៀមជួប Admin")
    print("\n" + "=" * 50)
    print("ចុច Ctrl+C ដើម្បីបិទទាំងពីរ")
    print("=" * 50 + "\n")
    
    try:
        # Keep main process running
        user_bot_process.wait()
        admin_bot_process.wait()
    except KeyboardInterrupt:
        print("\n🛑 បិទ Bots...")
        user_bot_process.terminate()
        admin_bot_process.terminate()
        sys.exit(0)