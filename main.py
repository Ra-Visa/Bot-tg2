# run_all.py
import subprocess
import sys
import time
import signal
import os

def signal_handler(sig, frame):
    print('\n🛑 បិទ Bots...')
    sys.exit(0)

def run_bot(bot_name, script_name):
    """Run a bot in a subprocess"""
    print(f"🚀 ចាប់ផ្តើម {bot_name}...")
    return subprocess.Popen([sys.executable, script_name])

if __name__ == '__main__':
    # Register signal handler for Ctrl+C
    signal.signal(signal.SIGINT, signal_handler)
    
    print("🤖 កំពុងចាប់ផ្តើម Telegram Bots...")
    
    # Start both bots
    user_bot_process = run_bot("User Bot", "user_bot.py")
    time.sleep(2)  # Wait a bit before starting admin bot
    admin_bot_process = run_bot("Admin Bot", "admin_bot.py")
    
    print("✅ Bots ដំណើរការជាស្រេច!")
    print("📱 User Bot: ត្រៀមជួបអ្នកប្រើ")
    print("👑 Admin Bot: ត្រៀមជួប Admin")
    print("\nចុច Ctrl+C ដើម្បីបិទទាំងពីរ\n")
    
    try:
        # Keep main process running
        user_bot_process.wait()
        admin_bot_process.wait()
    except KeyboardInterrupt:
        print("\n🛑 បិទ Bots...")
        user_bot_process.terminate()
        admin_bot_process.terminate()
        sys.exit(0)