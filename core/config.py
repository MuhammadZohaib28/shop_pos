"""
Configuration constants and settings for Shop POS system.
"""
import os
from pathlib import Path
from typing import Final

# Application Info
APP_NAME: Final[str] = "Shop POS"
APP_VERSION: Final[str] = "1.0.0"
DATABASE_NAME: Final[str] = "db.sqlite3"

# Paths
PROJECT_ROOT: Final[Path] = Path(__file__).parent.parent
DATABASE_PATH: Final[Path] = PROJECT_ROOT / DATABASE_NAME
ASSETS_PATH: Final[Path] = PROJECT_ROOT / "assets"
REPORTS_PATH: Final[Path] = PROJECT_ROOT / "reports" / "exports"

# Ensure directories exist
REPORTS_PATH.mkdir(parents=True, exist_ok=True)

# UI Configuration
WINDOW_WIDTH: Final[int] = 1200
WINDOW_HEIGHT: Final[int] = 800
FONT_SIZE_SMALL: Final[int] = 10
FONT_SIZE_NORMAL: Final[int] = 12
FONT_SIZE_LARGE: Final[int] = 14
FONT_SIZE_XLARGE: Final[int] = 16
BUTTON_MIN_HEIGHT: Final[int] = 44

# Currency
DEFAULT_CURRENCY_SYMBOL: Final[str] = "Rs"
DECIMAL_PLACES: Final[int] = 2

# Receipt Configuration
RECEIPT_WIDTH_58MM: Final[int] = 32  # characters per line
RECEIPT_WIDTH_80MM: Final[int] = 48  # characters per line

# Default Settings
DEFAULT_SHOP_NAME: Final[str] = "Tehzeeb Mobile Accessories"
DEFAULT_SHOP_PHONE: Final[str] = "0300-1234567"
DEFAULT_SHOP_ADDRESS: Final[str] = "Plot 12, Main Road, Karachi"
DEFAULT_INVOICE_PREFIX: Final[str] = "SP-"
DEFAULT_PAPER_WIDTH: Final[str] = "58"

# Database Settings
SQLITE_TIMEOUT: Final[int] = 30
MAX_RETRIES: Final[int] = 3

# Keyboard Shortcuts
SHORTCUT_NEW_SALE: Final[str] = "F2"
SHORTCUT_DISCOUNT: Final[str] = "F9"
SHORTCUT_PAY: Final[str] = "F10"
SHORTCUT_CLEAR_LINE: Final[str] = "Delete"
SHORTCUT_ESCAPE: Final[str] = "Escape"

# Barcode Settings
BARCODE_INPUT_TIMEOUT: Final[float] = 0.1  # seconds between keystrokes
BARCODE_MIN_LENGTH: Final[int] = 4
BARCODE_MAX_LENGTH: Final[int] = 20

# Stock Settings
ALLOW_NEGATIVE_STOCK: Final[bool] = False
LOW_STOCK_THRESHOLD: Final[int] = 5
