# admin_bot.py
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from config import ADMIN_BOT_TOKEN, ADMIN_ID, USER_BOT_TOKEN
from database import db

logging.basicConfig(level=logging.INFO)

class AdminBot:
    def __init__(self):
        self.app = None
        print("🛡️ Admin Bot Initializing...")
        print(f"🛡️ Admin ID: {ADMIN_ID}")
        
        if db:
            print("✅ Database connection OK")
        else:
            print("❌ Database connection FAILED")
    
    async def send_video_to_user(self, user_id, product_name, drive_link):
        try:
            print(f"📨 Trying to send video to user {user_id}")
            
            user_bot_app = Application.builder().token(USER_BOT_TOKEN).build()
            await user_bot_app.initialize()
            await user_bot_app.start()
            
            message_text = (
                f"✅ ត្រូវបានផ្ញើរួចរាល់!\n\n"
                f"🏬 ហាង: {product_name}\n"
                f"🔗 Link Video: {drive_link}\n\n"
                f"សូមអរគុណសម្រាប់ការបញ្ជាទិញ!"
            )
            
            await user_bot_app.bot.send_message(chat_id=user_id, text=message_text)
            
            await user_bot_app.stop()
            await user_bot_app.shutdown()
            
            print(f"✅ Successfully sent video to user {user_id}")
            return True
        except Exception as e:
            logging.error(f"❌ Failed to send video to user {user_id}: {e}")
            return False
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        print(f"👤 User {user_id} trying to access admin via /start")
        
        if user_id != ADMIN_ID:
            await update.message.reply_text("❌ អ្នកមិនមែន Admin")
            return
        
        keyboard = [
            [InlineKeyboardButton("➕ បន្ថែមផលិតផល", callback_data='add_product')],
            [InlineKeyboardButton("🏬 ហាង", callback_data='products')],
            [InlineKeyboardButton("🛒 ការបញ្ជាទិញ", callback_data='orders')],
            [InlineKeyboardButton("📊 ស្ថិតិ", callback_data='stats')]
        ]
        
        await update.message.reply_text(
            "👑 Admin Panel\nជ្រើសរើសមុខងារ:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    async def button_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        query = update.callback_query
        await query.answer()
        user_id = query.from_user.id
        
        if user_id != ADMIN_ID:
            await query.edit_message_text("❌ អ្នកមិនមែន Admin")
            return
        
        if query.data == 'add_product':
            context.user_data['adding_product'] = True
            await self.safe_edit_message(query, context,
                "📝 បញ្ចូលព័ត៌មានផលិតផល:\nឈ្មោះ\nតម្លៃ\nDrive Link\nការពិពណ៌នា")
        elif query.data == 'products':
            await self.show_products(query, context)
        elif query.data == 'orders':
            await self.show_orders(query, context)
        elif query.data == 'stats':
            await self.show_stats(query, context)
        elif query.data == 'menu':
            await self.show_menu(query, context)
        elif query.data.startswith('view_order_'):
            await self.view_order_details(query, context, query.data.split('_')[2])
        elif query.data.startswith('verify_'):
            await self.verify_order(query, context, query.data.split('_')[1])
        elif query.data.startswith('reject_'):
            order_id = query.data.split('_')[1]
            context.user_data['rejecting_order'] = order_id
            await self.safe_edit_message(query, context,
                f"❌ បដិសេធការបញ្ជាទិញ\n\nលេខសំគាល់: {order_id}\n\nសូមបញ្ចូលមូលហេតុនៃការបដិសេធ:")
        elif query.data.startswith('view_proof_'):
            await self.view_proof_only(query, context, query.data.split('_')[2])
    
    async def safe_edit_message(self, query, context, text, reply_markup=None):
        try:
            await query.edit_message_text(text, reply_markup=reply_markup)
        except Exception:
            await context.bot.send_message(query.message.chat_id, text, reply_markup=reply_markup)
    
    async def show_menu(self, query, context):
        keyboard = [
            [InlineKeyboardButton("➕ បន្ថែមផលិតផល", callback_data='add_product')],
            [InlineKeyboardButton("🏬 ហាង", callback_data='products')],
            [InlineKeyboardButton("🛒 ការបញ្ជាទិញ", callback_data='orders')],
            [InlineKeyboardButton("📊 ស្ថិតិ", callback_data='stats')]
        ]
        await self.safe_edit_message(query, context, "👑 Admin Panel", InlineKeyboardMarkup(keyboard))
    
    async def show_products(self, query, context):
        products = db.get_products() if db else []
        if not products:
            await self.safe_edit_message(query, context, "📭 គ្មានផលិតផល")
            return
        
        text = "🏬 បញ្ជីហាងទាំងអស់\n\n"
        for p in products:
            text += f"🆔 {p[0]}\n📝 {p[1]}\n💰 ${p[2]}\n🔗 {p[3][:30]}...\n\n"
        
        await self.safe_edit_message(query, context, text,
            InlineKeyboardMarkup([[InlineKeyboardButton("🔙 ត្រលប់", callback_data='menu')]]))
    
    async def show_orders(self, query, context):
        orders = db.get_pending_orders() if db else []
        if not orders:
            await self.safe_edit_message(query, context, "✅ គ្មានការបញ្ជាទិញដែលកំពុងរង់ចាំ")
            return
        
        text = f"🛒 ការបញ្ជាទិញដែលកំពុងរង់ចាំ ({len(orders)})\n\n"
        keyboard = []
        for o in orders:
            order_id = o[1]
            user_id = o[2]
            
            user = db.get_user(user_id) if user_id else None
            username = f"@{user[3]}" if user and user[3] else f"ID: {user_id}"
            
            text += f"📋 {order_id}\n👤 {username}\n\n"
            
            # Add view button for each order
            keyboard.append([
                InlineKeyboardButton(f"👁️ មើល {order_id[:8]}", callback_data=f'view_order_{order_id}')
            ])
        
        keyboard.append([InlineKeyboardButton("🔙 ត្រលប់", callback_data='menu')])
        await self.safe_edit_message(query, context, text, InlineKeyboardMarkup(keyboard))
    
    async def view_order_details(self, query, context, order_id):
        order = db.get_order(order_id) if db else None
        if not order:
            await self.safe_edit_message(query, context, "❌ រកមិនឃើញការបញ្ជាទិញ")
            return
        
        # Get user and product info
        user_id = order[2]
        product_id = order[3]
        
        user = db.get_user(user_id) if user_id else None
        product = db.get_product(product_id) if product_id else None
        
        text = f"📋 ព័ត៌មានលម្អិតការបញ្ជាទិញ\n\n"
        text += f"📌 លេខសំគាល់: {order_id}\n"
        text += f"👤 អ្នកប្រើប្រាស់: {user[1] if user else user_id}\n"
        text += f"📱 Username: @{user[3] if user and user[3] else 'N/A'}\n"
        text += f"💰 ចំនួនទឹកប្រាក់: ${order[4]}\n"
        text += f"🏬 ហាង: {product[1] if product else 'N/A'}\n"
        text += f"📅 កាលបរិច្ឆេទ: {order[6]}\n"
        text += f"📝 កំណត់ចំណាំ: {order[8] if len(order) > 8 else 'N/A'}\n\n"
        
        if order[5]:
            text += "🖼️ មានភស្តុតាងបង់ប្រាក់\n"
            proof_url = order[5]
            if len(proof_url) > 50:
                text += f"🔗 URL: {proof_url[:50]}...\n\n"
            else:
                text += f"🔗 URL: {proof_url}\n\n"
        else:
            text += "📭 គ្មានភស្តុតាងបង់ប្រាក់\n\n"
        
        keyboard = []
        
        # Add proof view button if proof exists
        if order[5]:
            keyboard.append([
                InlineKeyboardButton("🖼️ មើលភស្តុតាង", callback_data=f'view_proof_{order_id}')
            ])
        
        # Add verify and reject buttons
        keyboard.append([
            InlineKeyboardButton("✅ បញ្ជាក់", callback_data=f'verify_{order_id}'),
            InlineKeyboardButton("❌ បដិសេធ", callback_data=f'reject_{order_id}')
        ])
        
        keyboard.append([InlineKeyboardButton("🔙 ត្រលប់", callback_data='orders')])
        
        await self.safe_edit_message(query, context, text, InlineKeyboardMarkup(keyboard))
    
    async def view_proof_only(self, query, context, order_id):
        order = db.get_order(order_id) if db else None
        if not order or not order[5]:
            await query.answer("📭 គ្មានភស្តុតាងបង់ប្រាក់", show_alert=True)
            return
        
        proof_url = order[5]
        
        text = f"🖼️ ភស្តុតាងបង់ប្រាក់\n\n"
        text += f"📌 លេខសំគាល់: {order_id}\n"
        text += f"🔗 URL: {proof_url}\n\n"
        text += "⚠️ ភស្តុតាងនេះត្រូវបានបញ្ជូនដោយអ្នកប្រើប្រាស់\n"
        
        keyboard = [
            [
                InlineKeyboardButton("✅ បញ្ជាក់", callback_data=f'verify_{order_id}'),
                InlineKeyboardButton("❌ បដិសេធ", callback_data=f'reject_{order_id}')
            ],
            [InlineKeyboardButton("🔙 ត្រលប់", callback_data='orders')]
        ]
        
        await self.safe_edit_message(query, context, text, InlineKeyboardMarkup(keyboard))
    
    async def verify_order(self, query, context, order_id):
        try:
            order = db.get_order(order_id)
            if not order:
                await self.safe_edit_message(query, context, "❌ រកមិនឃើញការបញ្ជាទិញ")
                return
            
            product = db.get_product(order[3])
            if not product:
                await self.safe_edit_message(query, context, "❌ រកមិនឃើញផលិតផល")
                return
            
            # Update order status to verified
            db.update_order(order_id, status='verified')
            
            # Send video link to user
            success = await self.send_video_to_user(order[2], product[1], product[3])
            
            if success:
                text = "✅ ការបញ្ជាទិញត្រូវបានបញ្ជាក់ និង Video ត្រូវបានផ្ញើទៅអ្នកប្រើប្រាស់!"
            else:
                text = "⚠️ ការបញ្ជាទិញត្រូវបានបញ្ជាក់ ប៉ុន្តែមិនអាចផ្ញើ Video បាន។ សូមផ្ញើ link ដោយដៃ!"
            
            keyboard = [
                [InlineKeyboardButton("🛒 ការបញ្ជាទិញ", callback_data='orders')],
                [InlineKeyboardButton("🔙 ត្រលប់", callback_data='menu')]
            ]
            
            await self.safe_edit_message(query, context, text, InlineKeyboardMarkup(keyboard))
        except Exception as e:
            await self.safe_edit_message(query, context, f"❌ កំហុស: {e}")
    
    async def show_stats(self, query, context):
        try:
            products = db.get_products()
            pending = db.get_pending_orders()
            verified = db.get_verified_orders()
            all_orders = db.get_all_orders()
            
            # Calculate total revenue
            total_revenue = 0
            for order in verified:
                if len(order) > 4:
                    total_revenue += order[4]
            
            # Count total users
            total_users = 0
            if db and hasattr(db, 'cursor'):
                try:
                    result = db.cursor.execute("SELECT COUNT(*) FROM users").fetchone()
                    if result:
                        total_users = result[0]
                except:
                    pass
            
            text = (
                "📊 ស្ថិតិ\n\n"
                f"👥 អ្នកប្រើប្រាស់សរុប: {total_users}\n"
                f"🏬 ចំនួនហាង: {len(products)}\n"
                f"🛒 ការបញ្ជាទិញកំពុងរង់ចាំ: {len(pending)}\n"
                f"✅ ការបញ្ជាទិញដែលបានបញ្ជាក់: {len(verified)}\n"
                f"📈 ការបញ្ជាទិញសរុប: {len(all_orders)}\n"
                f"💰 ប្រាក់ចំណូលសរុប: ${total_revenue:.2f}"
            )
            await self.safe_edit_message(query, context, text,
                InlineKeyboardMarkup([[InlineKeyboardButton("🔙 ត្រលប់", callback_data='menu')]]))
        except Exception as e:
            text = f"❌ កំហុសក្នុងការទាញយកស្ថិតិ: {e}"
            print(f"❌ Error getting stats: {e}")
            await self.safe_edit_message(query, context, text)
    
    async def handle_text(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        text_content = update.message.text.strip()
        
        if user_id != ADMIN_ID:
            return
        
        if 'adding_product' in context.user_data:
            lines = text_content.split('\n')
            
            if len(lines) >= 4:
                name = lines[0]
                
                try:
                    price = float(lines[1])
                except ValueError:
                    await update.message.reply_text("❌ តម្លៃត្រូវតែជាលេខ!")
                    return
                    
                drive_link = lines[2]
                description = '\n'.join(lines[3:])
                
                print(f"➕ Adding product: {name}, ${price}")
                
                if not db:
                    await update.message.reply_text("❌ Database connection failed")
                    return
                
                try:
                    success = db.add_product(name, price, drive_link, description)
                    
                    if success:
                        await update.message.reply_text(
                            f"✅ ហាងត្រូវបានបន្ថែមដោយជោគជ័យ!\n\n📝 {name}\n💰 ${price}",
                            reply_markup=InlineKeyboardMarkup([
                                [InlineKeyboardButton("🔙 ត្រលប់", callback_data='menu')]
                            ])
                        )
                    else:
                        await update.message.reply_text("❌ កំហុសក្នុងការបន្ថែមផលិតផល")
                except Exception as e:
                    await update.message.reply_text(f"❌ កំហុស: {e}")
                
                del context.user_data['adding_product']
            else:
                await update.message.reply_text("❌ ទិន្នន័យមិនគ្រប់គ្រាន់! សូមបញ្ចូល:\nឈ្មោះ\nតម្លៃ\nDrive Link\nការពិពណ៌នា")
        
        elif 'rejecting_order' in context.user_data:
            order_id = context.user_data['rejecting_order']
            reason = text_content
            
            print(f"❌ Rejecting order {order_id}: {reason}")
            
            if not db:
                await update.message.reply_text("❌ Database connection failed")
                return
            
            try:
                # Update order status to rejected
                db.update_order(order_id, status='rejected')
                
                await update.message.reply_text(
                    f"❌ ការបញ្ជាទិញត្រូវបានបដិសេធ!\n\nលេខសំគាល់: {order_id}\nមូលហេតុ: {reason}",
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton("🛒 ការបញ្ជាទិញ", callback_data='orders')],
                        [InlineKeyboardButton("🔙 ត្រលប់", callback_data='menu')]
                    ])
                )
            except Exception as e:
                await update.message.reply_text(f"❌ កំហុសក្នុងការបដិសេធ: {e}")
            
            del context.user_data['rejecting_order']
    
    async def handle_photo(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle photos sent to admin (forwarded proof from users)"""
        user_id = update.effective_user.id
        
        if user_id != ADMIN_ID:
            return
        
        # This is a photo forwarded from a user (proof of payment)
        # We can check the caption or forward message to identify the order
        message = update.message
        
        if message.caption:
            # Try to find order ID in caption
            import re
            order_ids = re.findall(r'ORD\d+', message.caption)
            if order_ids:
                order_id = order_ids[0]
                
                # Get the photo file
                photo_file = await message.photo[-1].get_file()
                proof_url = photo_file.file_path
                
                # Update order with proof URL if not already set
                order = db.get_order(order_id)
                if order and not order[5]:
                    db.update_order(order_id, proof=proof_url)
                
                # Send confirmation to admin
                await message.reply_text(
                    f"📸 ទទួលបានភស្តុតាងថ្មី!\n\n"
                    f"លេខសំគាល់: {order_id}\n"
                    f"🔗 Proof URL: {proof_url[:50]}...\n\n"
                    f"សូមពិនិត្យក្នុង Admin Panel ។",
                    reply_markup=InlineKeyboardMarkup([
                        [InlineKeyboardButton(f"👁️ មើល {order_id[:8]}", callback_data=f'view_order_{order_id}')],
                        [InlineKeyboardButton("🛒 ការបញ្ជាទិញ", callback_data='orders')]
                    ])
                )

    def run(self):
        self.app = Application.builder().token(ADMIN_BOT_TOKEN).build()
        
        # Handlers
        self.app.add_handler(CommandHandler('start', self.start))
        self.app.add_handler(CallbackQueryHandler(self.button_handler))
        self.app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_text))
        self.app.add_handler(MessageHandler(filters.PHOTO, self.handle_photo))
        
        print("🛡️ Admin bot started")
        self.app.run_polling()

if __name__ == '__main__':
    bot = AdminBot()
    bot.run()