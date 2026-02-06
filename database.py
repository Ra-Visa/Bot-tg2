# database.py
import sqlite3
import logging
from config import DATABASE

logging.basicConfig(level=logging.INFO)

class Database:
    def __init__(self):
        self.conn = None
        self.cursor = None
        self.connect()
        self.create_tables()
    
    def connect(self):
        """Connect to database"""
        try:
            self.conn = sqlite3.connect(DATABASE, check_same_thread=False)
            self.cursor = self.conn.cursor()
            print(f"✅ Connected to database: {DATABASE}")
        except Exception as e:
            logging.error(f"❌ Failed to connect to database: {e}")
            raise
    
    def create_tables(self):
        """Create database tables if they don't exist"""
        try:
            # Users table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    telegram_id INTEGER UNIQUE,
                    name TEXT,
                    username TEXT,
                    total_purchases INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Products table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    price REAL NOT NULL,
                    drive_link TEXT NOT NULL,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Orders table
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    order_id TEXT UNIQUE NOT NULL,
                    user_id INTEGER NOT NULL,
                    product_id INTEGER NOT NULL,
                    amount REAL NOT NULL,
                    proof TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (telegram_id),
                    FOREIGN KEY (product_id) REFERENCES products (id)
                )
            ''')
            
            self.conn.commit()
            print("✅ Database tables created/verified")
            
            # Show table info
            self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = self.cursor.fetchall()
            print(f"📊 Tables in database: {[table[0] for table in tables]}")
            
        except Exception as e:
            logging.error(f"❌ Error creating tables: {e}")
            raise
    
    # User operations
    def add_user(self, telegram_id, name, username):
        try:
            self.cursor.execute(
                "INSERT OR IGNORE INTO users (telegram_id, name, username) VALUES (?, ?, ?)",
                (telegram_id, name, username)
            )
            self.conn.commit()
            print(f"✅ Added/updated user: {name} (ID: {telegram_id})")
            return True
        except Exception as e:
            logging.error(f"Error adding user: {e}")
            return False
    
    def get_user(self, telegram_id):
        try:
            self.cursor.execute("SELECT * FROM users WHERE telegram_id = ?", (telegram_id,))
            user = self.cursor.fetchone()
            print(f"🔍 Get user {telegram_id}: {'Found' if user else 'Not found'}")
            return user
        except Exception as e:
            logging.error(f"Error getting user: {e}")
            return None
    
    def update_user_purchases(self, telegram_id):
        try:
            self.cursor.execute(
                "UPDATE users SET total_purchases = total_purchases + 1 WHERE telegram_id = ?",
                (telegram_id,)
            )
            self.conn.commit()
            print(f"✅ Updated purchases for user {telegram_id}")
            return True
        except Exception as e:
            logging.error(f"Error updating user purchases: {e}")
            return False
    
    # Product operations
    def add_product(self, name, price, drive_link, description):
        try:
            self.cursor.execute(
                "INSERT INTO products (name, price, drive_link, description) VALUES (?, ?, ?, ?)",
                (name, price, drive_link, description)
            )
            self.conn.commit()
            print(f"✅ Added product: {name} (${price})")
            return True
        except Exception as e:
            logging.error(f"Error adding product: {e}")
            return False
    
    def get_products(self):
        try:
            self.cursor.execute("SELECT * FROM products ORDER BY id")
            products = self.cursor.fetchall()
            print(f"📦 Get products: {len(products)} found")
            return products
        except Exception as e:
            logging.error(f"Error getting products: {e}")
            return []
    
    def get_product(self, product_id):
        try:
            self.cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
            product = self.cursor.fetchone()
            return product
        except Exception as e:
            logging.error(f"Error getting product: {e}")
            return None
    
    # Order operations
    def create_order(self, order_id, user_id, product_id, amount):
        try:
            self.cursor.execute(
                "INSERT INTO orders (order_id, user_id, product_id, amount) VALUES (?, ?, ?, ?)",
                (order_id, user_id, product_id, amount)
            )
            self.conn.commit()
            print(f"✅ Created order: {order_id} for user {user_id}, amount ${amount}")
            return True
        except Exception as e:
            logging.error(f"Error creating order: {e}")
            return False
    
    def update_order(self, order_id, proof=None, status=None):
        try:
            if proof:
                self.cursor.execute(
                    "UPDATE orders SET proof = ? WHERE order_id = ?",
                    (proof, order_id)
                )
                print(f"✅ Updated proof for order {order_id}")
            
            if status:
                self.cursor.execute(
                    "UPDATE orders SET status = ? WHERE order_id = ?",
                    (status, order_id)
                )
                print(f"✅ Updated status for order {order_id} to {status}")
                
                if status == 'verified':
                    # Update user's purchase count
                    order = self.get_order(order_id)
                    if order:
                        self.update_user_purchases(order[2])  # user_id is at index 2
            
            self.conn.commit()
            return True
        except Exception as e:
            logging.error(f"Error updating order: {e}")
            return False
    
    def get_order(self, order_id):
        try:
            self.cursor.execute("SELECT * FROM orders WHERE order_id = ?", (order_id,))
            order = self.cursor.fetchone()
            return order
        except Exception as e:
            logging.error(f"Error getting order: {e}")
            return None
    
    def get_pending_orders(self):
        try:
            self.cursor.execute("SELECT * FROM orders WHERE status = 'pending' ORDER BY created_at DESC")
            orders = self.cursor.fetchall()
            print(f"⏳ Get pending orders: {len(orders)} found")
            return orders
        except Exception as e:
            logging.error(f"Error getting pending orders: {e}")
            return []
    
    def get_all_orders(self):
        try:
            self.cursor.execute("SELECT * FROM orders ORDER BY created_at DESC")
            orders = self.cursor.fetchall()
            print(f"📊 Get all orders: {len(orders)} found")
            return orders
        except Exception as e:
            logging.error(f"Error getting all orders: {e}")
            return []
    
    def get_verified_orders(self):
        try:
            self.cursor.execute("SELECT * FROM orders WHERE status = 'verified' ORDER BY created_at DESC")
            orders = self.cursor.fetchall()
            print(f"✅ Get verified orders: {len(orders)} found")
            return orders
        except Exception as e:
            logging.error(f"Error getting verified orders: {e}")
            return []
    
    def get_user_orders(self, user_id):
        try:
            self.cursor.execute("SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
            orders = self.cursor.fetchall()
            print(f"👤 Get orders for user {user_id}: {len(orders)} found")
            return orders
        except Exception as e:
            logging.error(f"Error getting user orders: {e}")
            return []
    
    def get_orders_by_status(self, status):
        """Get orders by status"""
        try:
            self.cursor.execute("SELECT * FROM orders WHERE status = ? ORDER BY created_at DESC", (status,))
            orders = self.cursor.fetchall()
            return orders
        except Exception as e:
            logging.error(f"Error getting orders by status: {e}")
            return []
    
    def test_database(self):
        """Test database connection and queries"""
        try:
            print("\n" + "="*50)
            print("🧪 DATABASE TEST")
            print("="*50)
            
            # Test users table
            self.cursor.execute("SELECT COUNT(*) FROM users")
            user_count = self.cursor.fetchone()[0]
            print(f"👥 Users: {user_count}")
            
            # Test products table
            self.cursor.execute("SELECT COUNT(*) FROM products")
            product_count = self.cursor.fetchone()[0]
            print(f"📦 Products: {product_count}")
            
            # Test orders table
            self.cursor.execute("SELECT COUNT(*) FROM orders")
            order_count = self.cursor.fetchone()[0]
            print(f"📋 Orders: {order_count}")
            
            # Test pending orders
            pending_orders = self.get_pending_orders()
            print(f"⏳ Pending orders: {len(pending_orders)}")
            
            if pending_orders:
                print("📝 Pending order details:")
                for order in pending_orders[:3]:  # Show first 3
                    print(f"   - {order[1]} (User: {order[2]}, Amount: ${order[4]})")
            
            print("="*50 + "\n")
            return True
        except Exception as e:
            print(f"❌ Database test failed: {e}")
            return False
    
    def close(self):
        if self.conn:
            self.conn.close()
            print("✅ Database connection closed")

# Create global database instance
try:
    db = Database()
    # Test database on startup
    db.test_database()
except Exception as e:
    print(f"❌ Failed to initialize database: {e}")
    db = None