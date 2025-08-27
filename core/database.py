"""
Database connection and migration management for Shop POS system.
"""
import sqlite3
import logging
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Optional, Any, Dict, List
from contextlib import contextmanager

from .config import DATABASE_PATH, SQLITE_TIMEOUT, DEFAULT_SHOP_NAME, DEFAULT_SHOP_PHONE, DEFAULT_SHOP_ADDRESS, DEFAULT_INVOICE_PREFIX, DEFAULT_PAPER_WIDTH

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Handles database connections and migrations."""
    
    def __init__(self, db_path: Path = DATABASE_PATH):
        self.db_path = db_path
        self._connection: Optional[sqlite3.Connection] = None
        
    def get_connection(self) -> sqlite3.Connection:
        """Get database connection with proper configuration."""
        if self._connection is None or self._connection.row_factory is None:
            self._connection = sqlite3.connect(
                str(self.db_path),
                timeout=SQLITE_TIMEOUT,
                check_same_thread=False
            )
            self._connection.row_factory = sqlite3.Row  # Enable dict-like access
            # Enable foreign keys
            self._connection.execute("PRAGMA foreign_keys = ON")
            self._connection.execute("PRAGMA journal_mode = WAL")
        return self._connection
    
    @contextmanager
    def get_cursor(self, commit: bool = True):
        """Context manager for database cursor with automatic commit/rollback."""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            yield cursor
            if commit:
                conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            cursor.close()
    
    def close(self):
        """Close database connection."""
        if self._connection:
            self._connection.close()
            self._connection = None
    
    def backup_database(self) -> bool:
        """Create a backup of the current database."""
        try:
            backup_path = self.db_path.parent / f"db_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.sqlite3"
            if self.db_path.exists():
                import shutil
                shutil.copy2(self.db_path, backup_path)
                logger.info(f"Database backed up to {backup_path}")
                return True
        except Exception as e:
            logger.error(f"Failed to backup database: {e}")
        return False
    
    def initialize_database(self) -> bool:
        """Initialize database with all required tables and default data."""
        try:
            self._create_tables()
            self._create_indices()
            self._insert_default_settings()
            self._insert_default_user()
            logger.info("Database initialized successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            return False
    
    def _create_tables(self):
        """Create all required database tables."""
        with self.get_cursor() as cursor:
            # Users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    pin TEXT NOT NULL,
                    role TEXT CHECK(role IN ('owner','cashier')) NOT NULL DEFAULT 'owner',
                    is_active INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Products table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    barcode TEXT UNIQUE NOT NULL,
                    category TEXT DEFAULT 'General',
                    cost_price REAL NOT NULL CHECK(cost_price >= 0),
                    sale_price REAL NOT NULL CHECK(sale_price >= 0),
                    stock_qty INTEGER NOT NULL DEFAULT 0 CHECK(stock_qty >= 0),
                    reorder_level INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Sales table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sales (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    invoice_no TEXT UNIQUE NOT NULL,
                    user_id INTEGER REFERENCES users(id),
                    subtotal REAL NOT NULL,
                    discount_amount REAL NOT NULL DEFAULT 0,
                    grand_total REAL NOT NULL,
                    paid_amount REAL NOT NULL,
                    change_amount REAL NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Sale items table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sale_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sale_id INTEGER NOT NULL REFERENCES sales(id) ON DELETE CASCADE,
                    product_id INTEGER NOT NULL REFERENCES products(id),
                    barcode TEXT NOT NULL,
                    name TEXT NOT NULL,
                    qty INTEGER NOT NULL CHECK(qty > 0),
                    unit_price REAL NOT NULL,
                    line_total REAL NOT NULL
                )
            """)
            
            # Stock movements table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS stock_movements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER NOT NULL REFERENCES products(id),
                    change_qty INTEGER NOT NULL,
                    reason TEXT CHECK(reason IN ('purchase','sale','adjustment','return')) NOT NULL,
                    ref_id INTEGER NULL,
                    notes TEXT DEFAULT '',
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Settings table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)
    
    def _create_indices(self):
        """Create database indices for better performance."""
        with self.get_cursor() as cursor:
            # Products indices
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_barcode ON products(barcode)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_name ON products(name)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_category ON products(category)")
            
            # Sales indices
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_sales_created_at ON sales(created_at)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_sales_invoice_no ON sales(invoice_no)")
            
            # Sale items indices
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_sale_items_sale_id ON sale_items(sale_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_sale_items_product_id ON sale_items(product_id)")
            
            # Stock movements indices
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_stock_movements_product_id ON stock_movements(product_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_stock_movements_created_at ON stock_movements(created_at)")
    
    def _insert_default_settings(self):
        """Insert default application settings."""
        default_settings = {
            'shop_name': DEFAULT_SHOP_NAME,
            'shop_phone': DEFAULT_SHOP_PHONE,
            'shop_address': DEFAULT_SHOP_ADDRESS,
            'invoice_prefix': DEFAULT_INVOICE_PREFIX,
            'invoice_counter': '1',
            'paper_width': DEFAULT_PAPER_WIDTH,
            'printer_type': 'usb',
            'usb_vendor_id': '0x04b8',
            'usb_product_id': '0x0202',
            'network_host': '192.168.1.100',
            'network_port': '9100',
            'currency_symbol': 'Rs',
            'decimal_places': '2',
            'allow_negative_stock': 'false',
            'receipt_footer': 'Thank you for your business!'
        }
        
        with self.get_cursor() as cursor:
            for key, value in default_settings.items():
                cursor.execute("""
                    INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)
                """, (key, value))
    
    def _insert_default_user(self):
        """Insert default owner user."""
        # Hash the default PIN
        default_pin = "1234"
        pin_hash = hashlib.sha256(default_pin.encode()).hexdigest()
        
        with self.get_cursor() as cursor:
            cursor.execute("""
                INSERT OR IGNORE INTO users (username, pin, role) 
                VALUES (?, ?, ?)
            """, ("owner", pin_hash, "owner"))


# Global database manager instance
db_manager = DatabaseManager()


def init_database() -> bool:
    """Initialize the database if it doesn't exist."""
    if not DATABASE_PATH.exists():
        logger.info("Database doesn't exist. Creating new database...")
        db_manager.backup_database()  # Backup any existing file
        return db_manager.initialize_database()
    else:
        logger.info("Database exists. Checking for updates...")
        # You could add migration logic here if needed
        return True


def get_db_connection() -> sqlite3.Connection:
    """Get database connection (convenience function)."""
    return db_manager.get_connection()


@contextmanager
def get_db_cursor(commit: bool = True):
    """Get database cursor with transaction management (convenience function)."""
    with db_manager.get_cursor(commit=commit) as cursor:
        yield cursor
