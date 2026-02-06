# user_bot.py
import logging
import random
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from config import USER_BOT_TOKEN, QR_IMAGE, ADMIN_ID
from database import db

logging.basicConfig(level=logging.INFO)

class UserBot:
    def __init__(self):
        self.app = None
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        db.add_user(user.id, user.first_name, user.username)
        
        keyboard = [
            [InlineKeyboardButton("🛒 ទិញ Video", callback_data='buy')],
            [InlineKeyboardButton("🏬 ហាង", callback_data='products')],
            [InlineKeyboardButton("💳 ពិនិត្យការទិញ", callback_data='orders')],
            [InlineKeyboardButton("📞 ជំនួយ", callback_data='help')]
        ]
        
        await update.message.reply_text(
            f"👋 សួស្តី {user.first_name}!\nជ្រើសរើស៖",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    async def button_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        await query.answer()
        
        if query.data == 'buy':
            await self.show_products(query, context)
        elif query.data == 'products':
            await self.show_products_list(query, context)
        elif query.data == 'orders':
            await self.show_orders(query, context)
        elif query.data == 'help':
            await self.show_help(query, context)
        elif query.data == 'menu':
            await self.show_menu(query, context)
        elif query.data.startswith('product_'):
            product_id = int(query.data.split('_')[1])
            await self.show_product(query, context, product_id)
        elif query.data.startswith('pay_'):
            product_id = int(query.data.split('_')[1])
            await self.start_payment(query, context, product_id)
        elif query.data.startswith('proof_'):
            order_id = query.data.split('_')[1]
            context.user_data['waiting_proof'] = order_id
            
            # Use send_message instead of edit_message_text
            await context.bot.send_message(
                chat_id=query.message.chat_id,
                text="📸 សូមផ្ញើរូបភាពបង្កាន់ដៃ...",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🏠 មេនុយ", callback_data='menu')]
                ])
            )
    
    async def show_menu(self, query, context):
        keyboard = [
            [InlineKeyboardButton("🛒 ទិញ Video", callback_data='buy')],
            [InlineKeyboardButton("🏬 ហាង", callback_data='products')],
            [InlineKeyboardButton("💳 ពិនិត្យការទិញ", callback_data='orders')],
            [InlineKeyboardButton("📞 ជំនួយ", callback_data='help')]
        ]
        
        try:
            await query.edit_message_text(
                "🏠 មេនុយចម្បង\nជ្រើសរើស៖",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
        except:
            # If cannot edit, send new message
            await context.bot.send_message(
                chat_id=query.message.chat_id,
                text="🏠 មេនុយចម្បង\nជ្រើសរើស៖",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
    
    async def show_products(self, query, context):
        products = db.get_products()
        
        if not products:
            await query.edit_message_text("📭 គ្មាន")
            return
        
        keyboard = []
        for p in products:
            keyboard.append([InlineKeyboardButton(
                f"{p[1]} - ${p[2]}",
                callback_data=f"product_{p[0]}"
            )])
        
        keyboard.append([InlineKeyboardButton("🏠 មេនុយ", callback_data='menu')])
        
        await query.edit_message_text(
            "🎬 ជ្រើសរើស video៖",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    async def show_products_list(self, query, context):
        products = db.get_products()
        
        if not products:
            await query.edit_message_text("📭 គ្មានផលិតផល")
            return
        
        text = "🏬 ហាងទាំងអស់៖\n\n"
        for p in products:
            text += f"• {p[1]} - ${p[2]}\n"
        
        keyboard = [[InlineKeyboardButton("🛒 ទិញ", callback_data='buy')],
                   [InlineKeyboardButton("🏠 មេនុយ", callback_data='menu')]]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    async def show_product(self, query, context, product_id):
        product = db.get_product(product_id)
        
        if not product:
            await query.edit_message_text("❌ ផលិតផលមិនមាន")
            return
        
        text = f"🏬 {product[1]}\n💰 ${product[2]}\n📝 {product[4]}\n\nចុចទិញឥឡូវ៖"
        
        keyboard = [
            [InlineKeyboardButton("🛒 ទិញឥឡូវ", callback_data=f'pay_{product_id}')],
            [InlineKeyboardButton("↩️ ត្រឡប់", callback_data='buy')],
            [InlineKeyboardButton("🏠 មេនុយ", callback_data='menu')]
        ]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    async def start_payment(self, query, context, product_id):
        product = db.get_product(product_id)
        
        if not product:
            await query.edit_message_text("❌ ផលិតផលមិនមាន")
            return
        
        # Create order
        order_id = f"ORD{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(1000,9999)}"
        db.create_order(order_id, query.from_user.id, product_id, product[2])
        
        # Show QR Code
        try:
            with open(QR_IMAGE, 'rb') as qr:
                await context.bot.send_photo(
                    chat_id=query.message.chat_id,
                    photo=qr,
                    caption=f"💰 ទូទាត់ ${product[2]}\n🔢 លេខសម្គាល់: {order_id}\n\nស្កេន QR Code ហើយផ្ញើរូបវិក័យប័ត្រ!",
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton("📸 ផ្ញើភស្តុតាង", callback_data=f'proof_{order_id}')],
                        [InlineKeyboardButton("🏠 មេនុយ", callback_data='menu')]
                    ])
                )
        except Exception as e:
            logging.error(f"Error sending QR code: {e}")
            await query.edit_message_text(
                f"💰 ទូទាត់ ${product[2]}\n🔢 លេខសម្គាល់: {order_id}\n\nសូមទូទាត់ រួចផ្ញើរូបបង្កាន់ដៃ!",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("📸 ផ្ញើភស្តុតាង", callback_data=f'proof_{order_id}')],
                    [InlineKeyboardButton("🏠 មេនុយ", callback_data='menu')]
                ])
            )
    
    async def handle_photo(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        if 'waiting_proof' not in context.user_data:
            # Check if this is a photo sent without context
            await update.message.reply_text(
                "ℹ️ សូមចុចប៊ូតុង '📸 ផ្ញើភស្តុតាង' មុននឹងផ្ញើរូបភាព។",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🏠 មេនុយ", callback_data='menu')]
                ])
            )
            return
        
        order_id = context.user_data['waiting_proof']
        
        try:
            # Get the photo file
            photo_file = await update.message.photo[-1].get_file()
            
            # Save proof URL (Telegram file path)
            proof_url = photo_file.file_path
            
            # Update order with proof URL
            db.update_order(order_id, proof=proof_url)
            
            # Get order details for confirmation
            order = db.get_order(order_id)
            product = db.get_product(order[2]) if order else None
            
            # Reply with confirmation
            await update.message.reply_text(
                f"✅ ទទួលបានភស្តុតាង!\n\n"
                f"លេខសម្គាល់: {order_id}\n"
                f"ចំនួន: ${order[3] if order else 0}\n"
                f"ផលិតផល: {product[1] if product else 'N/A'}\n\n"
                f"សូមរង់ចាំការផ្ទៀងផ្ទាត់...",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🏠 មេនុយ", callback_data='menu')]
                ])
            )
            
            # Notify admin about new proof
            try:
                # Forward the photo to admin
                await context.bot.forward_message(
                    chat_id=ADMIN_ID,
                    from_chat_id=update.message.chat_id,
                    message_id=update.message.message_id
                )
                
                # Send order info to admin
                user = update.effective_user
                await context.bot.send_message(
                    chat_id=ADMIN_ID,
                    text=f"📸 ទទួលបានភស្តុតាងថ្មី!\n"
                         f"លេខសម្គាល់: {order_id}\n"
                         f"អ្នកប្រើ: {user.first_name}\n"
                         f"Username: @{user.username if user.username else 'N/A'}\n"
                         f"ចំនួន: ${order[3] if order else 0}\n\n"
                         f"សូមពិនិត្យក្នុង Admin Panel។"
                )
            except Exception as e:
                logging.error(f"Failed to notify admin: {e}")
            
            # Clear waiting_proof
            if 'waiting_proof' in context.user_data:
                del context.user_data['waiting_proof']
            
        except Exception as e:
            logging.error(f"Error handling photo: {e}")
            await update.message.reply_text(
                "❌ មានបញ្ហាក្នុងការរក្សាទុកភស្តុតាង។ សូមព្យាយាមម្តងទៀត។"
            )
    
    async def show_orders(self, query, context):
        user = db.get_user(query.from_user.id)
        if not user:
            await query.edit_message_text("❌ មិនមានការទិញ")
            return
        
        # Get user orders
        orders = db.get_user_orders(query.from_user.id)
        
        text = f"👤 {user[1]}\n🛒 ការទិញសរុប: {user[3]}\n\n"
        
        if orders:
            text += "📋 ប្រវត្តិការទិញ៖\n"
            for order in orders[:5]:  # Show last 5 orders
                if order[6] == 'verified':
                    status_icon = "✅"
                elif order[6] == 'rejected':
                    status_icon = "❌"
                else:
                    status_icon = "⏳"
                
                product = db.get_product(order[2])
                product_name = product[1] if product else "N/A"
                
                text += f"{status_icon} {order[1]} - ${order[3]} - {product_name} - {order[6]}\n"
        else:
            text += "📭 មិនទាន់មានការទិញ"
        
        keyboard = [
            [InlineKeyboardButton("🛒 ទិញថ្មី", callback_data='buy')],
            [InlineKeyboardButton("🏠 មេនុយ", callback_data='menu')]
        ]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    async def show_help(self, query, context):
        text = "📞 ជំនួយ\n\nបញ្ហាទូទៅ៖\n• ទូទាត់មិនបាន\n• មិនទទួល video\n• បញ្ហាផ្សេងៗ\n\nទាក់ទង:@ISMENAK1 "
        
        keyboard = [[InlineKeyboardButton("🏠 មេនុយ", callback_data='menu')]]
        
        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    def run(self):
        self.app = Application.builder().token(USER_BOT_TOKEN).build()
        
        # Handlers
        self.app.add_handler(CommandHandler("start", self.start))
        self.app.add_handler(CallbackQueryHandler(self.button_handler))
        self.app.add_handler(MessageHandler(filters.PHOTO, self.handle_photo))
        
        print("🤖 User Bot ដំណើរការ...")
        self.app.run_polling()

if __name__ == '__main__':
    bot = UserBot()
    bot.run()