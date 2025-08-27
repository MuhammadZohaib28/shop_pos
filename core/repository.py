"""
Repository layer for CRUD operations in Shop POS system.
"""
import logging
from datetime import datetime, date
from decimal import Decimal
from typing import List, Optional, Dict, Any, Tuple
from sqlite3 import Row

from .database import get_db_cursor
from .models import (
    User, Product, Sale, SaleItem, StockMovement, Setting,
    ShopInfo, PrinterConfig, DashboardStats, ReportData, ProductSalesReport
)

logger = logging.getLogger(__name__)


class BaseRepository:
    """Base repository with common CRUD operations."""
    
    def __init__(self, table_name: str):
        self.table_name = table_name
    
    def _row_to_dict(self, row: Row) -> Dict[str, Any]:
        """Convert sqlite Row to dictionary."""
        return {key: row[key] for key in row.keys()}


class UserRepository(BaseRepository):
    """User repository for authentication and user management."""
    
    def __init__(self):
        super().__init__("users")
    
    def authenticate(self, username: str, pin_hash: str) -> Optional[User]:
        """Authenticate user with username and hashed PIN."""
        with get_db_cursor(commit=False) as cursor:
            cursor.execute("""
                SELECT * FROM users 
                WHERE username = ? AND pin = ? AND is_active = 1
            """, (username, pin_hash))
            row = cursor.fetchone()
            return self._row_to_user(row) if row else None
    
    def get_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        with get_db_cursor(commit=False) as cursor:
            cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            row = cursor.fetchone()
            return self._row_to_user(row) if row else None
    
    def get_all(self) -> List[User]:
        """Get all users."""
        with get_db_cursor(commit=False) as cursor:
            cursor.execute("SELECT * FROM users ORDER BY username")
            rows = cursor.fetchall()
            return [self._row_to_user(row) for row in rows]
    
    def create(self, user: User) -> Optional[User]:
        """Create new user."""
        with get_db_cursor() as cursor:
            cursor.execute("""
                INSERT INTO users (username, pin, role, is_active)
                VALUES (?, ?, ?, ?)
            """, (user.username, user.pin, user.role, user.is_active))
            user.id = cursor.lastrowid
            return user
    
    def update(self, user: User) -> bool:
        """Update user."""
        with get_db_cursor() as cursor:
            cursor.execute("""
                UPDATE users 
                SET username = ?, pin = ?, role = ?, is_active = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (user.username, user.pin, user.role, user.is_active, user.id))
            return cursor.rowcount > 0
    
    def _row_to_user(self, row: Row) -> User:
        """Convert database row to User model."""
        return User(
            id=row["id"],
            username=row["username"],
            pin=row["pin"],
            role=row["role"],
            is_active=bool(row["is_active"]),
            created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None,
            updated_at=datetime.fromisoformat(row["updated_at"]) if row["updated_at"] else None
        )


class ProductRepository(BaseRepository):
    """Product repository for inventory management."""
    
    def __init__(self):
        super().__init__("products")
    
    def get_by_id(self, product_id: int) -> Optional[Product]:
        """Get product by ID."""
        with get_db_cursor(commit=False) as cursor:
            cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
            row = cursor.fetchone()
            return self._row_to_product(row) if row else None
    
    def get_by_barcode(self, barcode: str) -> Optional[Product]:
        """Get product by barcode."""
        with get_db_cursor(commit=False) as cursor:
            cursor.execute("SELECT * FROM products WHERE barcode = ?", (barcode,))
            row = cursor.fetchone()
            return self._row_to_product(row) if row else None
    
    def search(self, query: str, limit: int = 50) -> List[Product]:
        """Search products by name or barcode."""
        search_pattern = f"%{query}%"
        with get_db_cursor(commit=False) as cursor:
            cursor.execute("""
                SELECT * FROM products 
                WHERE name LIKE ? OR barcode LIKE ? OR category LIKE ?
                ORDER BY name
                LIMIT ?
            """, (search_pattern, search_pattern, search_pattern, limit))
            rows = cursor.fetchall()
            return [self._row_to_product(row) for row in rows]
    
    def get_all(self, limit: int = 1000) -> List[Product]:
        """Get all products."""
        with get_db_cursor(commit=False) as cursor:
            cursor.execute("SELECT * FROM products ORDER BY name LIMIT ?", (limit,))
            rows = cursor.fetchall()
            return [self._row_to_product(row) for row in rows]
    
    def get_low_stock(self) -> List[Product]:
        """Get products with low stock."""
        with get_db_cursor(commit=False) as cursor:
            cursor.execute("""
                SELECT * FROM products 
                WHERE stock_qty <= reorder_level 
                ORDER BY stock_qty ASC
            """)
            rows = cursor.fetchall()
            return [self._row_to_product(row) for row in rows]
    
    def get_categories(self) -> List[str]:
        """Get all product categories."""
        with get_db_cursor(commit=False) as cursor:
            cursor.execute("SELECT DISTINCT category FROM products ORDER BY category")
            rows = cursor.fetchall()
            return [row["category"] for row in rows if row["category"]]
    
    def create(self, product: Product) -> Optional[Product]:
        """Create new product."""
        with get_db_cursor() as cursor:
            cursor.execute("""
                INSERT INTO products (name, barcode, category, cost_price, sale_price, stock_qty, reorder_level)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (product.name, product.barcode, product.category, 
                  float(product.cost_price), float(product.sale_price), 
                  product.stock_qty, product.reorder_level))
            product.id = cursor.lastrowid
            return product
    
    def update(self, product: Product) -> bool:
        """Update product."""
        with get_db_cursor() as cursor:
            cursor.execute("""
                UPDATE products 
                SET name = ?, barcode = ?, category = ?, cost_price = ?, 
                    sale_price = ?, stock_qty = ?, reorder_level = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (product.name, product.barcode, product.category, 
                  float(product.cost_price), float(product.sale_price),
                  product.stock_qty, product.reorder_level, product.id))
            return cursor.rowcount > 0
    
    def update_stock(self, product_id: int, new_qty: int) -> bool:
        """Update product stock quantity."""
        with get_db_cursor() as cursor:
            cursor.execute("""
                UPDATE products 
                SET stock_qty = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (new_qty, product_id))
            return cursor.rowcount > 0
    
    def delete(self, product_id: int) -> bool:
        """Delete product (only if not referenced in sales)."""
        with get_db_cursor() as cursor:
            # Check if product is referenced in sales
            cursor.execute("SELECT COUNT(*) as count FROM sale_items WHERE product_id = ?", (product_id,))
            if cursor.fetchone()["count"] > 0:
                raise ValueError("Cannot delete product that has been sold")
            
            cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
            return cursor.rowcount > 0
    
    def _row_to_product(self, row: Row) -> Product:
        """Convert database row to Product model."""
        return Product(
            id=row["id"],
            name=row["name"],
            barcode=row["barcode"],
            category=row["category"],
            cost_price=Decimal(str(row["cost_price"])),
            sale_price=Decimal(str(row["sale_price"])),
            stock_qty=row["stock_qty"],
            reorder_level=row["reorder_level"],
            created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None,
            updated_at=datetime.fromisoformat(row["updated_at"]) if row["updated_at"] else None
        )


class SaleRepository(BaseRepository):
    """Sale repository for sales management."""
    
    def __init__(self):
        super().__init__("sales")
    
    def get_by_id(self, sale_id: int, include_items: bool = True) -> Optional[Sale]:
        """Get sale by ID with optional items."""
        with get_db_cursor(commit=False) as cursor:
            cursor.execute("SELECT * FROM sales WHERE id = ?", (sale_id,))
            row = cursor.fetchone()
            if not row:
                return None
            
            sale = self._row_to_sale(row)
            
            if include_items:
                cursor.execute("SELECT * FROM sale_items WHERE sale_id = ?", (sale_id,))
                item_rows = cursor.fetchall()
                sale.items = [self._row_to_sale_item(item_row) for item_row in item_rows]
            
            return sale
    
    def get_by_invoice_no(self, invoice_no: str, include_items: bool = True) -> Optional[Sale]:
        """Get sale by invoice number."""
        with get_db_cursor(commit=False) as cursor:
            cursor.execute("SELECT * FROM sales WHERE invoice_no = ?", (invoice_no,))
            row = cursor.fetchone()
            if not row:
                return None
            
            return self.get_by_id(row["id"], include_items)
    
    def get_sales_by_date_range(self, start_date: date, end_date: date, include_items: bool = False) -> List[Sale]:
        """Get sales within date range."""
        start_str = start_date.strftime('%Y-%m-%d')
        end_str = (end_date.strftime('%Y-%m-%d 23:59:59'))
        
        with get_db_cursor(commit=False) as cursor:
            cursor.execute("""
                SELECT * FROM sales 
                WHERE created_at BETWEEN ? AND ?
                ORDER BY created_at DESC
            """, (start_str, end_str))
            rows = cursor.fetchall()
            
            sales = [self._row_to_sale(row) for row in rows]
            
            if include_items:
                for sale in sales:
                    cursor.execute("SELECT * FROM sale_items WHERE sale_id = ?", (sale.id,))
                    item_rows = cursor.fetchall()
                    sale.items = [self._row_to_sale_item(item_row) for item_row in item_rows]
            
            return sales
    
    def get_today_sales(self, include_items: bool = False) -> List[Sale]:
        """Get today's sales."""
        today = date.today()
        return self.get_sales_by_date_range(today, today, include_items)
    
    def create(self, sale: Sale) -> Optional[Sale]:
        """Create new sale with items."""
        with get_db_cursor() as cursor:
            # Insert sale
            cursor.execute("""
                INSERT INTO sales (invoice_no, user_id, subtotal, discount_amount, 
                                 grand_total, paid_amount, change_amount)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (sale.invoice_no, sale.user_id, float(sale.subtotal), 
                  float(sale.discount_amount), float(sale.grand_total),
                  float(sale.paid_amount), float(sale.change_amount)))
            sale.id = cursor.lastrowid
            
            # Insert sale items
            for item in sale.items:
                item.sale_id = sale.id
                cursor.execute("""
                    INSERT INTO sale_items (sale_id, product_id, barcode, name, 
                                          qty, unit_price, line_total)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (item.sale_id, item.product_id, item.barcode, item.name,
                      item.qty, float(item.unit_price), float(item.line_total)))
                item.id = cursor.lastrowid
            
            return sale
    
    def _row_to_sale(self, row: Row) -> Sale:
        """Convert database row to Sale model."""
        return Sale(
            id=row["id"],
            invoice_no=row["invoice_no"],
            user_id=row["user_id"],
            subtotal=Decimal(str(row["subtotal"])),
            discount_amount=Decimal(str(row["discount_amount"])),
            grand_total=Decimal(str(row["grand_total"])),
            paid_amount=Decimal(str(row["paid_amount"])),
            change_amount=Decimal(str(row["change_amount"])),
            created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None
        )
    
    def _row_to_sale_item(self, row: Row) -> SaleItem:
        """Convert database row to SaleItem model."""
        return SaleItem(
            id=row["id"],
            sale_id=row["sale_id"],
            product_id=row["product_id"],
            barcode=row["barcode"],
            name=row["name"],
            qty=row["qty"],
            unit_price=Decimal(str(row["unit_price"])),
            line_total=Decimal(str(row["line_total"]))
        )


class StockMovementRepository(BaseRepository):
    """Stock movement repository for inventory tracking."""
    
    def __init__(self):
        super().__init__("stock_movements")
    
    def create(self, movement: StockMovement) -> Optional[StockMovement]:
        """Create new stock movement."""
        with get_db_cursor() as cursor:
            cursor.execute("""
                INSERT INTO stock_movements (product_id, change_qty, reason, ref_id, notes)
                VALUES (?, ?, ?, ?, ?)
            """, (movement.product_id, movement.change_qty, movement.reason,
                  movement.ref_id, movement.notes))
            movement.id = cursor.lastrowid
            return movement
    
    def get_by_product_id(self, product_id: int, limit: int = 100) -> List[StockMovement]:
        """Get stock movements for a product."""
        with get_db_cursor(commit=False) as cursor:
            cursor.execute("""
                SELECT * FROM stock_movements 
                WHERE product_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            """, (product_id, limit))
            rows = cursor.fetchall()
            return [self._row_to_stock_movement(row) for row in rows]
    
    def _row_to_stock_movement(self, row: Row) -> StockMovement:
        """Convert database row to StockMovement model."""
        return StockMovement(
            id=row["id"],
            product_id=row["product_id"],
            change_qty=row["change_qty"],
            reason=row["reason"],
            ref_id=row["ref_id"],
            notes=row["notes"],
            created_at=datetime.fromisoformat(row["created_at"]) if row["created_at"] else None
        )


class SettingRepository(BaseRepository):
    """Settings repository for application configuration."""
    
    def __init__(self):
        super().__init__("settings")
    
    def get(self, key: str, default: str = "") -> str:
        """Get setting value by key."""
        with get_db_cursor(commit=False) as cursor:
            cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
            row = cursor.fetchone()
            return row["value"] if row else default
    
    def set(self, key: str, value: str) -> bool:
        """Set setting value."""
        with get_db_cursor() as cursor:
            cursor.execute("""
                INSERT OR REPLACE INTO settings (key, value, updated_at) 
                VALUES (?, ?, CURRENT_TIMESTAMP)
            """, (key, value))
            return cursor.rowcount > 0
    
    def get_shop_info(self) -> ShopInfo:
        """Get shop information from settings."""
        with get_db_cursor(commit=False) as cursor:
            cursor.execute("SELECT key, value FROM settings")
            rows = cursor.fetchall()
            settings = {row["key"]: row["value"] for row in rows}
            
            return ShopInfo(
                name=settings.get("shop_name", ""),
                phone=settings.get("shop_phone", ""),
                address=settings.get("shop_address", ""),
                invoice_prefix=settings.get("invoice_prefix", "SP-"),
                invoice_counter=int(settings.get("invoice_counter", "1")),
                paper_width=settings.get("paper_width", "58"),
                currency_symbol=settings.get("currency_symbol", "Rs"),
                decimal_places=int(settings.get("decimal_places", "2")),
                receipt_footer=settings.get("receipt_footer", "")
            )
    
    def get_printer_config(self) -> PrinterConfig:
        """Get printer configuration from settings."""
        with get_db_cursor(commit=False) as cursor:
            cursor.execute("SELECT key, value FROM settings")
            rows = cursor.fetchall()
            settings = {row["key"]: row["value"] for row in rows}
            
            return PrinterConfig(
                printer_type=settings.get("printer_type", "usb"),
                usb_vendor_id=settings.get("usb_vendor_id", "0x04b8"),
                usb_product_id=settings.get("usb_product_id", "0x0202"),
                network_host=settings.get("network_host", "192.168.1.100"),
                network_port=settings.get("network_port", "9100"),
                paper_width=settings.get("paper_width", "58")
            )
    
    def update_shop_info(self, shop_info: ShopInfo) -> bool:
        """Update shop information."""
        settings = {
            "shop_name": shop_info.name,
            "shop_phone": shop_info.phone,
            "shop_address": shop_info.address,
            "invoice_prefix": shop_info.invoice_prefix,
            "invoice_counter": str(shop_info.invoice_counter),
            "paper_width": shop_info.paper_width,
            "currency_symbol": shop_info.currency_symbol,
            "decimal_places": str(shop_info.decimal_places),
            "receipt_footer": shop_info.receipt_footer
        }
        
        for key, value in settings.items():
            self.set(key, value)
        return True


class ReportRepository:
    """Repository for generating reports and statistics."""
    
    def get_dashboard_stats(self) -> DashboardStats:
        """Get dashboard statistics."""
        with get_db_cursor(commit=False) as cursor:
            stats = DashboardStats()
            
            # Total products
            cursor.execute("SELECT COUNT(*) as count FROM products")
            stats.total_products = cursor.fetchone()["count"]
            
            # Low stock products
            cursor.execute("SELECT COUNT(*) as count FROM products WHERE stock_qty <= reorder_level")
            stats.low_stock_products = cursor.fetchone()["count"]
            
            # Today's sales
            today = date.today().strftime('%Y-%m-%d')
            cursor.execute("""
                SELECT COUNT(*) as count, COALESCE(SUM(grand_total), 0) as revenue
                FROM sales 
                WHERE DATE(created_at) = ?
            """, (today,))
            row = cursor.fetchone()
            stats.today_sales_count = row["count"]
            stats.today_revenue = Decimal(str(row["revenue"]))
            
            # Total stock value
            cursor.execute("""
                SELECT COALESCE(SUM(cost_price * stock_qty), 0) as total_value
                FROM products
            """)
            stats.total_stock_value = Decimal(str(cursor.fetchone()["total_value"]))
            
            return stats
    
    def get_sales_report(self, start_date: date, end_date: date) -> List[ReportData]:
        """Get sales report for date range."""
        start_str = start_date.strftime('%Y-%m-%d')
        end_str = end_date.strftime('%Y-%m-%d 23:59:59')
        
        with get_db_cursor(commit=False) as cursor:
            cursor.execute("""
                SELECT 
                    DATE(created_at) as date,
                    COUNT(*) as sales_count,
                    SUM(grand_total) as total_revenue,
                    SUM((SELECT SUM(qty) FROM sale_items WHERE sale_id = sales.id)) as total_items,
                    AVG(grand_total) as avg_sale_amount
                FROM sales
                WHERE created_at BETWEEN ? AND ?
                GROUP BY DATE(created_at)
                ORDER BY date DESC
            """, (start_str, end_str))
            
            rows = cursor.fetchall()
            return [ReportData(
                date=row["date"],
                sales_count=row["sales_count"],
                total_revenue=Decimal(str(row["total_revenue"])),
                total_items=row["total_items"] or 0,
                avg_sale_amount=Decimal(str(row["avg_sale_amount"]))
            ) for row in rows]
    
    def get_top_products(self, limit: int = 10) -> List[ProductSalesReport]:
        """Get top selling products."""
        with get_db_cursor(commit=False) as cursor:
            cursor.execute("""
                SELECT 
                    p.id as product_id,
                    p.name as product_name,
                    p.barcode,
                    p.category,
                    SUM(si.qty) as total_qty_sold,
                    SUM(si.line_total) as total_revenue,
                    AVG(si.unit_price) as avg_selling_price
                FROM products p
                JOIN sale_items si ON p.id = si.product_id
                GROUP BY p.id, p.name, p.barcode, p.category
                ORDER BY total_revenue DESC
                LIMIT ?
            """, (limit,))
            
            rows = cursor.fetchall()
            return [ProductSalesReport(
                product_id=row["product_id"],
                product_name=row["product_name"],
                barcode=row["barcode"],
                category=row["category"],
                total_qty_sold=row["total_qty_sold"],
                total_revenue=Decimal(str(row["total_revenue"])),
                avg_selling_price=Decimal(str(row["avg_selling_price"]))
            ) for row in rows]


# Repository instances
user_repo = UserRepository()
product_repo = ProductRepository()
sale_repo = SaleRepository()
stock_movement_repo = StockMovementRepository()
setting_repo = SettingRepository()
report_repo = ReportRepository()
