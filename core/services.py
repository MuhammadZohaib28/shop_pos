"""
Business services layer for Shop POS system.
Contains business logic for sales, inventory, and validation.
"""
import logging
import hashlib
from datetime import datetime
from decimal import Decimal
from typing import List, Optional, Tuple, Dict, Any

from .models import (
    User, Product, Sale, SaleItem, StockMovement, 
    ShopInfo, StockMovementReason, UserRole
)
from .repository import (
    user_repo, product_repo, sale_repo, stock_movement_repo, 
    setting_repo, report_repo
)
from .config import ALLOW_NEGATIVE_STOCK

logger = logging.getLogger(__name__)


class AuthenticationService:
    """Service for user authentication and management."""
    
    @staticmethod
    def authenticate(username: str, pin: str) -> Optional[User]:
        """Authenticate user with username and PIN."""
        pin_hash = AuthenticationService._hash_pin(pin)
        return user_repo.authenticate(username, pin_hash)
    
    @staticmethod
    def create_user(username: str, pin: str, role: str = UserRole.CASHIER.value) -> Optional[User]:
        """Create new user with hashed PIN."""
        pin_hash = AuthenticationService._hash_pin(pin)
        user = User(username=username, pin=pin_hash, role=role)
        return user_repo.create(user)
    
    @staticmethod
    def change_pin(user_id: int, new_pin: str) -> bool:
        """Change user's PIN."""
        user = user_repo.get_by_id(user_id)
        if not user:
            return False
        
        user.pin = AuthenticationService._hash_pin(new_pin)
        return user_repo.update(user)
    
    @staticmethod
    def _hash_pin(pin: str) -> str:
        """Hash PIN using SHA256."""
        return hashlib.sha256(pin.encode()).hexdigest()


class ProductService:
    """Service for product and inventory management."""
    
    @staticmethod
    def create_product(name: str, barcode: str, category: str, 
                      cost_price: Decimal, sale_price: Decimal,
                      stock_qty: int = 0, reorder_level: int = 0) -> Tuple[bool, str, Optional[Product]]:
        """
        Create new product with validation.
        Returns: (success, message, product)
        """
        # Validate inputs
        if not name.strip():
            return False, "Product name is required", None
        
        if not barcode.strip():
            return False, "Barcode is required", None
        
        if cost_price < 0:
            return False, "Cost price cannot be negative", None
        
        if sale_price < 0:
            return False, "Sale price cannot be negative", None
        
        if stock_qty < 0:
            return False, "Stock quantity cannot be negative", None
        
        # Check if barcode already exists
        existing_product = product_repo.get_by_barcode(barcode)
        if existing_product:
            return False, f"Product with barcode {barcode} already exists", None
        
        # Warn if cost price is higher than sale price
        if cost_price > sale_price:
            logger.warning(f"Cost price ({cost_price}) is higher than sale price ({sale_price}) for product {name}")
        
        try:
            product = Product(
                name=name.strip(),
                barcode=barcode.strip(),
                category=category.strip() if category else "General",
                cost_price=cost_price,
                sale_price=sale_price,
                stock_qty=stock_qty,
                reorder_level=reorder_level
            )
            
            created_product = product_repo.create(product)
            if created_product:
                # Create initial stock movement if stock > 0
                if stock_qty > 0:
                    movement = StockMovement(
                        product_id=created_product.id,
                        change_qty=stock_qty,
                        reason=StockMovementReason.PURCHASE.value,
                        notes="Initial stock"
                    )
                    stock_movement_repo.create(movement)
                
                return True, "Product created successfully", created_product
            else:
                return False, "Failed to create product", None
                
        except Exception as e:
            logger.error(f"Error creating product: {e}")
            return False, f"Error creating product: {str(e)}", None
    
    @staticmethod
    def update_product(product: Product) -> Tuple[bool, str]:
        """
        Update existing product with validation.
        Returns: (success, message)
        """
        # Validate inputs
        if not product.name.strip():
            return False, "Product name is required"
        
        if not product.barcode.strip():
            return False, "Barcode is required"
        
        if product.cost_price < 0:
            return False, "Cost price cannot be negative"
        
        if product.sale_price < 0:
            return False, "Sale price cannot be negative"
        
        if product.stock_qty < 0:
            return False, "Stock quantity cannot be negative"
        
        # Check if barcode is used by another product
        existing_product = product_repo.get_by_barcode(product.barcode)
        if existing_product and existing_product.id != product.id:
            return False, f"Barcode {product.barcode} is already used by another product"
        
        try:
            success = product_repo.update(product)
            if success:
                return True, "Product updated successfully"
            else:
                return False, "Failed to update product"
                
        except Exception as e:
            logger.error(f"Error updating product: {e}")
            return False, f"Error updating product: {str(e)}"
    
    @staticmethod
    def adjust_stock(product_id: int, adjustment_qty: int, reason: str = "adjustment", 
                    notes: str = "") -> Tuple[bool, str]:
        """
        Adjust product stock with validation.
        Returns: (success, message)
        """
        if adjustment_qty == 0:
            return False, "Adjustment quantity cannot be zero"
        
        product = product_repo.get_by_id(product_id)
        if not product:
            return False, "Product not found"
        
        new_stock = product.stock_qty + adjustment_qty
        
        # Check for negative stock
        if new_stock < 0 and not ALLOW_NEGATIVE_STOCK:
            return False, f"Insufficient stock. Current: {product.stock_qty}, Adjustment: {adjustment_qty}"
        
        try:
            # Update stock
            success = product_repo.update_stock(product_id, max(0, new_stock))
            if success:
                # Record stock movement
                movement = StockMovement(
                    product_id=product_id,
                    change_qty=adjustment_qty,
                    reason=reason,
                    notes=notes
                )
                stock_movement_repo.create(movement)
                
                return True, f"Stock adjusted successfully. New stock: {max(0, new_stock)}"
            else:
                return False, "Failed to adjust stock"
                
        except Exception as e:
            logger.error(f"Error adjusting stock: {e}")
            return False, f"Error adjusting stock: {str(e)}"
    
    @staticmethod
    def search_products(query: str) -> List[Product]:
        """Search products by name, barcode, or category."""
        if not query.strip():
            return product_repo.get_all(limit=50)
        return product_repo.search(query.strip())
    
    @staticmethod
    def get_low_stock_products() -> List[Product]:
        """Get products with low stock."""
        return product_repo.get_low_stock()
    
    @staticmethod
    def delete_product(product_id: int) -> Tuple[bool, str]:
        """
        Delete product if not referenced in sales.
        Returns: (success, message)
        """
        try:
            success = product_repo.delete(product_id)
            if success:
                return True, "Product deleted successfully"
            else:
                return False, "Failed to delete product"
        except ValueError as e:
            return False, str(e)
        except Exception as e:
            logger.error(f"Error deleting product: {e}")
            return False, f"Error deleting product: {str(e)}"


class SalesService:
    """Service for sales transactions and management."""
    
    @staticmethod
    def create_sale(user_id: int, items: List[SaleItem], 
                   discount_amount: Decimal = Decimal('0.00'),
                   paid_amount: Decimal = Decimal('0.00')) -> Tuple[bool, str, Optional[Sale]]:
        """
        Create new sale with stock validation and updates.
        Returns: (success, message, sale)
        """
        if not items:
            return False, "Sale must have at least one item", None
        
        if discount_amount < 0:
            return False, "Discount cannot be negative", None
        
        if paid_amount < 0:
            return False, "Paid amount cannot be negative", None
        
        try:
            # Validate stock availability
            for item in items:
                product = product_repo.get_by_id(item.product_id)
                if not product:
                    return False, f"Product with ID {item.product_id} not found", None
                
                if product.stock_qty < item.qty and not ALLOW_NEGATIVE_STOCK:
                    return False, f"Insufficient stock for {product.name}. Available: {product.stock_qty}, Required: {item.qty}", None
            
            # Get next invoice number
            shop_info = setting_repo.get_shop_info()
            invoice_no = shop_info.get_next_invoice_no()
            
            # Create sale
            sale = Sale(
                invoice_no=invoice_no,
                user_id=user_id,
                items=items,
                discount_amount=discount_amount,
                paid_amount=paid_amount
            )
            
            # Calculate totals
            sale.calculate_totals()
            
            # Validate payment
            if sale.paid_amount < sale.grand_total:
                return False, f"Insufficient payment. Required: {sale.grand_total}, Paid: {sale.paid_amount}", None
            
            # Save sale to database
            created_sale = sale_repo.create(sale)
            if not created_sale:
                return False, "Failed to create sale", None
            
            # Update stock and create movements
            for item in items:
                product = product_repo.get_by_id(item.product_id)
                new_stock = product.stock_qty - item.qty
                product_repo.update_stock(item.product_id, max(0, new_stock))
                
                # Record stock movement
                movement = StockMovement(
                    product_id=item.product_id,
                    change_qty=-item.qty,
                    reason=StockMovementReason.SALE.value,
                    ref_id=created_sale.id,
                    notes=f"Sale {invoice_no}"
                )
                stock_movement_repo.create(movement)
            
            # Update invoice counter
            setting_repo.set("invoice_counter", str(shop_info.invoice_counter))
            
            return True, f"Sale completed successfully. Invoice: {invoice_no}", created_sale
            
        except Exception as e:
            logger.error(f"Error creating sale: {e}")
            return False, f"Error creating sale: {str(e)}", None
    
    @staticmethod
    def validate_barcode_scan(barcode: str) -> Tuple[bool, str, Optional[Product]]:
        """
        Validate scanned barcode and return product.
        Returns: (success, message, product)
        """
        if not barcode.strip():
            return False, "Invalid barcode", None
        
        product = product_repo.get_by_barcode(barcode.strip())
        if not product:
            return False, f"Product with barcode {barcode} not found", None
        
        if product.stock_qty <= 0 and not ALLOW_NEGATIVE_STOCK:
            return False, f"Product {product.name} is out of stock", None
        
        return True, "Product found", product
    
    @staticmethod
    def create_sale_item_from_product(product: Product, qty: int = 1) -> SaleItem:
        """Create sale item from product."""
        return SaleItem(
            product_id=product.id,
            barcode=product.barcode,
            name=product.name,
            qty=qty,
            unit_price=product.sale_price
        )
    
    @staticmethod
    def get_today_sales_summary() -> Dict[str, Any]:
        """Get today's sales summary."""
        sales = sale_repo.get_today_sales(include_items=True)
        
        total_sales = len(sales)
        total_revenue = sum(sale.grand_total for sale in sales)
        total_items = sum(sale.total_items for sale in sales)
        avg_sale_amount = total_revenue / total_sales if total_sales > 0 else Decimal('0.00')
        
        return {
            'total_sales': total_sales,
            'total_revenue': total_revenue,
            'total_items': total_items,
            'avg_sale_amount': avg_sale_amount,
            'sales': sales
        }


class ValidationService:
    """Service for data validation and business rules."""
    
    @staticmethod
    def validate_barcode(barcode: str, exclude_product_id: Optional[int] = None) -> Tuple[bool, str]:
        """Validate barcode format and uniqueness."""
        if not barcode.strip():
            return False, "Barcode is required"
        
        # Basic length validation
        if len(barcode) < 4:
            return False, "Barcode must be at least 4 characters long"
        
        if len(barcode) > 20:
            return False, "Barcode cannot exceed 20 characters"
        
        # Check uniqueness
        existing_product = product_repo.get_by_barcode(barcode)
        if existing_product and existing_product.id != exclude_product_id:
            return False, f"Barcode {barcode} is already in use"
        
        return True, "Barcode is valid"
    
    @staticmethod
    def validate_price(price: Decimal, field_name: str = "Price") -> Tuple[bool, str]:
        """Validate price value."""
        if price < 0:
            return False, f"{field_name} cannot be negative"
        
        if price > 999999:
            return False, f"{field_name} is too large"
        
        return True, f"{field_name} is valid"
    
    @staticmethod
    def validate_stock_quantity(qty: int) -> Tuple[bool, str]:
        """Validate stock quantity."""
        if qty < 0:
            return False, "Stock quantity cannot be negative"
        
        if qty > 999999:
            return False, "Stock quantity is too large"
        
        return True, "Stock quantity is valid"
    
    @staticmethod
    def validate_product_name(name: str, exclude_product_id: Optional[int] = None) -> Tuple[bool, str]:
        """Validate product name."""
        if not name.strip():
            return False, "Product name is required"
        
        if len(name) > 200:
            return False, "Product name is too long (max 200 characters)"
        
        # Check for potentially duplicate names
        similar_products = product_repo.search(name)
        for product in similar_products:
            if (product.name.lower().strip() == name.lower().strip() and 
                product.id != exclude_product_id):
                return False, f"Similar product name already exists: {product.name}"
        
        return True, "Product name is valid"
    
    @staticmethod
    def validate_sale_payment(grand_total: Decimal, paid_amount: Decimal) -> Tuple[bool, str]:
        """Validate sale payment."""
        if paid_amount < 0:
            return False, "Paid amount cannot be negative"
        
        if paid_amount < grand_total:
            shortage = grand_total - paid_amount
            return False, f"Insufficient payment. Short by: {shortage}"
        
        return True, "Payment is valid"


class SettingsService:
    """Service for application settings management."""
    
    @staticmethod
    def get_shop_info() -> ShopInfo:
        """Get shop information."""
        return setting_repo.get_shop_info()
    
    @staticmethod
    def update_shop_info(shop_info: ShopInfo) -> Tuple[bool, str]:
        """Update shop information."""
        try:
            success = setting_repo.update_shop_info(shop_info)
            if success:
                return True, "Shop information updated successfully"
            else:
                return False, "Failed to update shop information"
        except Exception as e:
            logger.error(f"Error updating shop info: {e}")
            return False, f"Error updating shop information: {str(e)}"
    
    @staticmethod
    def get_setting(key: str, default: str = "") -> str:
        """Get setting value."""
        return setting_repo.get(key, default)
    
    @staticmethod
    def set_setting(key: str, value: str) -> bool:
        """Set setting value."""
        return setting_repo.set(key, value)


# Service instances for easy import
auth_service = AuthenticationService()
product_service = ProductService()
sales_service = SalesService()
validation_service = ValidationService()
settings_service = SettingsService()
