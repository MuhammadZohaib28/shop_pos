"""
Data models for Shop POS system using dataclasses.
"""
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from enum import Enum


class UserRole(Enum):
    """User roles enumeration."""
    OWNER = "owner"
    CASHIER = "cashier"


class StockMovementReason(Enum):
    """Stock movement reasons enumeration."""
    PURCHASE = "purchase"
    SALE = "sale"
    ADJUSTMENT = "adjustment"
    RETURN = "return"


@dataclass
class User:
    """User data model."""
    id: Optional[int] = None
    username: str = ""
    pin: str = ""
    role: str = UserRole.OWNER.value
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    def is_owner(self) -> bool:
        """Check if user is an owner."""
        return self.role == UserRole.OWNER.value


@dataclass
class Product:
    """Product data model."""
    id: Optional[int] = None
    name: str = ""
    barcode: str = ""
    category: str = "General"
    cost_price: Decimal = field(default_factory=lambda: Decimal('0.00'))
    sale_price: Decimal = field(default_factory=lambda: Decimal('0.00'))
    stock_qty: int = 0
    reorder_level: int = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    @property
    def profit_margin(self) -> Decimal:
        """Calculate profit margin percentage."""
        if self.cost_price > 0:
            return ((self.sale_price - self.cost_price) / self.cost_price) * 100
        return Decimal('0.00')
    
    @property
    def is_low_stock(self) -> bool:
        """Check if product is low on stock."""
        return self.stock_qty <= self.reorder_level
    
    def __post_init__(self):
        """Convert float prices to Decimal for precision."""
        if isinstance(self.cost_price, (int, float)):
            self.cost_price = Decimal(str(self.cost_price))
        if isinstance(self.sale_price, (int, float)):
            self.sale_price = Decimal(str(self.sale_price))


@dataclass
class SaleItem:
    """Sale item data model."""
    id: Optional[int] = None
    sale_id: Optional[int] = None
    product_id: int = 0
    barcode: str = ""
    name: str = ""
    qty: int = 1
    unit_price: Decimal = field(default_factory=lambda: Decimal('0.00'))
    line_total: Decimal = field(default_factory=lambda: Decimal('0.00'))
    
    def calculate_line_total(self) -> Decimal:
        """Calculate and update line total."""
        self.line_total = self.unit_price * self.qty
        return self.line_total
    
    def __post_init__(self):
        """Convert float prices to Decimal and calculate line total."""
        if isinstance(self.unit_price, (int, float)):
            self.unit_price = Decimal(str(self.unit_price))
        if isinstance(self.line_total, (int, float)):
            self.line_total = Decimal(str(self.line_total))
        
        # Auto-calculate line total if not provided
        if self.line_total == Decimal('0.00') and self.unit_price > 0:
            self.calculate_line_total()


@dataclass
class Sale:
    """Sale data model."""
    id: Optional[int] = None
    invoice_no: str = ""
    user_id: Optional[int] = None
    subtotal: Decimal = field(default_factory=lambda: Decimal('0.00'))
    discount_amount: Decimal = field(default_factory=lambda: Decimal('0.00'))
    grand_total: Decimal = field(default_factory=lambda: Decimal('0.00'))
    paid_amount: Decimal = field(default_factory=lambda: Decimal('0.00'))
    change_amount: Decimal = field(default_factory=lambda: Decimal('0.00'))
    created_at: Optional[datetime] = None
    items: List[SaleItem] = field(default_factory=list)
    
    def calculate_totals(self):
        """Calculate all totals based on items."""
        self.subtotal = sum(item.line_total for item in self.items)
        self.grand_total = self.subtotal - self.discount_amount
        self.change_amount = self.paid_amount - self.grand_total
    
    def add_item(self, item: SaleItem):
        """Add item to sale."""
        # Check if item with same barcode already exists
        existing_item = next((i for i in self.items if i.barcode == item.barcode), None)
        if existing_item:
            existing_item.qty += item.qty
            existing_item.calculate_line_total()
        else:
            self.items.append(item)
        self.calculate_totals()
    
    def remove_item(self, barcode: str):
        """Remove item by barcode."""
        self.items = [item for item in self.items if item.barcode != barcode]
        self.calculate_totals()
    
    def update_item_qty(self, barcode: str, new_qty: int):
        """Update item quantity."""
        item = next((i for i in self.items if i.barcode == barcode), None)
        if item:
            if new_qty <= 0:
                self.remove_item(barcode)
            else:
                item.qty = new_qty
                item.calculate_line_total()
                self.calculate_totals()
    
    @property
    def total_items(self) -> int:
        """Get total number of items."""
        return sum(item.qty for item in self.items)
    
    def __post_init__(self):
        """Convert float amounts to Decimal."""
        for field_name in ['subtotal', 'discount_amount', 'grand_total', 'paid_amount', 'change_amount']:
            value = getattr(self, field_name)
            if isinstance(value, (int, float)):
                setattr(self, field_name, Decimal(str(value)))


@dataclass
class StockMovement:
    """Stock movement data model."""
    id: Optional[int] = None
    product_id: int = 0
    change_qty: int = 0
    reason: str = StockMovementReason.ADJUSTMENT.value
    ref_id: Optional[int] = None
    notes: str = ""
    created_at: Optional[datetime] = None
    
    @property
    def is_increase(self) -> bool:
        """Check if this is a stock increase."""
        return self.change_qty > 0
    
    @property
    def is_decrease(self) -> bool:
        """Check if this is a stock decrease."""
        return self.change_qty < 0


@dataclass
class Setting:
    """Setting data model."""
    key: str = ""
    value: str = ""
    updated_at: Optional[datetime] = None


@dataclass
class ShopInfo:
    """Shop information data model."""
    name: str = ""
    phone: str = ""
    address: str = ""
    invoice_prefix: str = ""
    invoice_counter: int = 1
    paper_width: str = "58"
    currency_symbol: str = "Rs"
    decimal_places: int = 2
    receipt_footer: str = ""
    
    def get_next_invoice_no(self) -> str:
        """Generate next invoice number."""
        invoice_no = f"{self.invoice_prefix}{self.invoice_counter:06d}"
        self.invoice_counter += 1
        return invoice_no


@dataclass
class PrinterConfig:
    """Printer configuration data model."""
    printer_type: str = "usb"  # 'usb' or 'network'
    usb_vendor_id: str = "0x04b8"
    usb_product_id: str = "0x0202"
    network_host: str = "192.168.1.100"
    network_port: str = "9100"
    paper_width: str = "58"  # '58' or '80' mm
    
    @property
    def is_usb(self) -> bool:
        """Check if printer is USB."""
        return self.printer_type == "usb"
    
    @property
    def is_network(self) -> bool:
        """Check if printer is network."""
        return self.printer_type == "network"
    
    @property
    def usb_vendor_id_int(self) -> int:
        """Get USB vendor ID as integer."""
        return int(self.usb_vendor_id, 16)
    
    @property
    def usb_product_id_int(self) -> int:
        """Get USB product ID as integer."""
        return int(self.usb_product_id, 16)
    
    @property
    def network_port_int(self) -> int:
        """Get network port as integer."""
        return int(self.network_port)
    
    @property
    def paper_width_int(self) -> int:
        """Get paper width as integer."""
        return int(self.paper_width)


@dataclass
class DashboardStats:
    """Dashboard statistics data model."""
    total_products: int = 0
    low_stock_products: int = 0
    today_sales_count: int = 0
    today_revenue: Decimal = field(default_factory=lambda: Decimal('0.00'))
    total_stock_value: Decimal = field(default_factory=lambda: Decimal('0.00'))
    
    def __post_init__(self):
        """Convert float amounts to Decimal."""
        if isinstance(self.today_revenue, (int, float)):
            self.today_revenue = Decimal(str(self.today_revenue))
        if isinstance(self.total_stock_value, (int, float)):
            self.total_stock_value = Decimal(str(self.total_stock_value))


@dataclass
class ReportData:
    """Report data model for sales summaries."""
    date: str = ""
    sales_count: int = 0
    total_revenue: Decimal = field(default_factory=lambda: Decimal('0.00'))
    total_items: int = 0
    avg_sale_amount: Decimal = field(default_factory=lambda: Decimal('0.00'))
    
    def __post_init__(self):
        """Convert float amounts to Decimal."""
        if isinstance(self.total_revenue, (int, float)):
            self.total_revenue = Decimal(str(self.total_revenue))
        if isinstance(self.avg_sale_amount, (int, float)):
            self.avg_sale_amount = Decimal(str(self.avg_sale_amount))


@dataclass
class ProductSalesReport:
    """Product sales report data model."""
    product_id: int = 0
    product_name: str = ""
    barcode: str = ""
    category: str = ""
    total_qty_sold: int = 0
    total_revenue: Decimal = field(default_factory=lambda: Decimal('0.00'))
    avg_selling_price: Decimal = field(default_factory=lambda: Decimal('0.00'))
    
    def __post_init__(self):
        """Convert float amounts to Decimal."""
        if isinstance(self.total_revenue, (int, float)):
            self.total_revenue = Decimal(str(self.total_revenue))
        if isinstance(self.avg_selling_price, (int, float)):
            self.avg_selling_price = Decimal(str(self.avg_selling_price))
