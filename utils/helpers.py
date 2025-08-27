"""
Helper utilities for Shop POS system.
Contains formatting, validation, and general utility functions.
"""
import re
import tkinter as tk
from decimal import Decimal, InvalidOperation
from datetime import datetime, date
from typing import Union, Optional, Any, Callable
import logging

logger = logging.getLogger(__name__)


class CurrencyHelper:
    """Helper class for currency formatting and operations."""
    
    @staticmethod
    def format_currency(amount: Union[Decimal, float, int], 
                       currency_symbol: str = "Rs", 
                       decimal_places: int = 2) -> str:
        """Format amount as currency string."""
        try:
            if isinstance(amount, (int, float)):
                amount = Decimal(str(amount))
            
            if decimal_places == 0:
                return f"{currency_symbol} {amount:.0f}"
            else:
                return f"{currency_symbol} {amount:.{decimal_places}f}"
        except (InvalidOperation, ValueError):
            return f"{currency_symbol} 0.00"
    
    @staticmethod
    def parse_currency_input(input_str: str) -> Optional[Decimal]:
        """Parse currency input string to Decimal."""
        if not input_str:
            return None
        
        # Remove currency symbols and extra spaces
        cleaned = re.sub(r'[^\d.,]', '', input_str.strip())
        
        # Handle comma as decimal separator
        if ',' in cleaned and '.' in cleaned:
            # Both comma and dot - assume comma is thousands separator
            cleaned = cleaned.replace(',', '')
        elif ',' in cleaned:
            # Only comma - could be decimal separator
            if cleaned.count(',') == 1 and len(cleaned.split(',')[1]) <= 2:
                cleaned = cleaned.replace(',', '.')
        
        try:
            return Decimal(cleaned)
        except (InvalidOperation, ValueError):
            return None


class DateHelper:
    """Helper class for date formatting and operations."""
    
    @staticmethod
    def format_date(date_obj: Union[datetime, date], format_str: str = "%d/%m/%Y") -> str:
        """Format date object as string."""
        try:
            if isinstance(date_obj, datetime):
                return date_obj.strftime(format_str)
            elif isinstance(date_obj, date):
                return date_obj.strftime(format_str)
            else:
                return str(date_obj)
        except (AttributeError, ValueError):
            return ""
    
    @staticmethod
    def format_datetime(datetime_obj: Union[datetime, str], 
                       format_str: str = "%d/%m/%Y %I:%M %p") -> str:
        """Format datetime object as string."""
        try:
            if isinstance(datetime_obj, str):
                # Try to parse string to datetime
                try:
                    datetime_obj = datetime.fromisoformat(datetime_obj)
                except ValueError:
                    return datetime_obj
            
            if isinstance(datetime_obj, datetime):
                return datetime_obj.strftime(format_str)
            else:
                return str(datetime_obj)
        except (AttributeError, ValueError):
            return ""
    
    @staticmethod
    def get_date_range_presets() -> dict:
        """Get predefined date range presets."""
        today = date.today()
        yesterday = date.today().replace(day=today.day - 1)
        
        # Calculate week start (Monday)
        week_start = today - datetime.timedelta(days=today.weekday())
        
        # Calculate month start
        month_start = today.replace(day=1)
        
        return {
            "Today": (today, today),
            "Yesterday": (yesterday, yesterday),
            "This Week": (week_start, today),
            "This Month": (month_start, today),
            "Last 7 Days": (today - datetime.timedelta(days=7), today),
            "Last 30 Days": (today - datetime.timedelta(days=30), today)
        }


class ValidationHelper:
    """Helper class for input validation."""
    
    @staticmethod
    def validate_number_input(input_str: str, 
                             min_value: Optional[float] = None,
                             max_value: Optional[float] = None,
                             allow_decimal: bool = True) -> tuple[bool, str]:
        """
        Validate number input string.
        Returns: (is_valid, error_message)
        """
        if not input_str.strip():
            return False, "Value is required"
        
        try:
            if allow_decimal:
                value = float(input_str)
            else:
                # Check if it's a whole number
                if '.' in input_str:
                    return False, "Decimal values are not allowed"
                value = int(input_str)
            
            if min_value is not None and value < min_value:
                return False, f"Value must be at least {min_value}"
            
            if max_value is not None and value > max_value:
                return False, f"Value must not exceed {max_value}"
            
            return True, ""
            
        except ValueError:
            return False, "Invalid number format"
    
    @staticmethod
    def validate_barcode_format(barcode: str) -> tuple[bool, str]:
        """Validate barcode format."""
        if not barcode.strip():
            return False, "Barcode is required"
        
        # Remove spaces and special characters
        cleaned = re.sub(r'[^\w]', '', barcode.strip())
        
        if len(cleaned) < 4:
            return False, "Barcode must be at least 4 characters"
        
        if len(cleaned) > 20:
            return False, "Barcode cannot exceed 20 characters"
        
        return True, ""
    
    @staticmethod
    def sanitize_text_input(text: str, max_length: Optional[int] = None) -> str:
        """Sanitize text input by removing extra spaces and limiting length."""
        if not text:
            return ""
        
        # Remove extra whitespace
        sanitized = ' '.join(text.strip().split())
        
        # Limit length if specified
        if max_length and len(sanitized) > max_length:
            sanitized = sanitized[:max_length].strip()
        
        return sanitized


class TkinterHelper:
    """Helper class for Tkinter UI operations."""
    
    @staticmethod
    def center_window(window: tk.Toplevel, width: int = 400, height: int = 300):
        """Center a window on the screen."""
        # Get screen dimensions
        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()
        
        # Calculate position
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        # Set window geometry
        window.geometry(f"{width}x{height}+{x}+{y}")
    
    @staticmethod
    def bind_number_only(entry: tk.Entry, allow_decimal: bool = True):
        """Bind entry to accept only numbers."""
        def validate_number(char):
            if char.isdigit():
                return True
            if allow_decimal and char == '.' and '.' not in entry.get():
                return True
            return False
        
        vcmd = (entry.register(validate_number), '%S')
        entry.config(validate='key', validatecommand=vcmd)
    
    @staticmethod
    def bind_integer_only(entry: tk.Entry):
        """Bind entry to accept only integers."""
        def validate_integer(char):
            return char.isdigit()
        
        vcmd = (entry.register(validate_integer), '%S')
        entry.config(validate='key', validatecommand=vcmd)
    
    @staticmethod
    def create_tooltip(widget: tk.Widget, text: str):
        """Create tooltip for a widget."""
        def on_enter(event):
            tooltip = tk.Toplevel()
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
            label = tk.Label(tooltip, text=text, background="lightyellow", 
                           font=("Arial", 10), wraplength=200)
            label.pack()
            widget.tooltip = tooltip
        
        def on_leave(event):
            if hasattr(widget, 'tooltip'):
                widget.tooltip.destroy()
                del widget.tooltip
        
        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)
    
    @staticmethod
    def configure_treeview_columns(treeview: tk.ttk.Treeview, 
                                  columns: dict, 
                                  stretch_last: bool = True):
        """Configure treeview columns with widths and alignments."""
        for col_id, config in columns.items():
            width = config.get('width', 100)
            anchor = config.get('anchor', 'w')
            
            treeview.column(col_id, width=width, anchor=anchor)
            treeview.heading(col_id, text=config.get('text', col_id))
        
        # Make last column stretch by default
        if stretch_last and columns:
            last_col = list(columns.keys())[-1]
            treeview.column(last_col, stretch=True)


class FileHelper:
    """Helper class for file operations."""
    
    @staticmethod
    def safe_filename(filename: str, max_length: int = 100) -> str:
        """Create safe filename by removing invalid characters."""
        # Remove or replace invalid filename characters
        safe_chars = re.sub(r'[<>:"/\\|?*]', '_', filename)
        
        # Remove extra spaces and dots
        safe_chars = re.sub(r'\s+', ' ', safe_chars).strip(' .')
        
        # Limit length
        if len(safe_chars) > max_length:
            name, ext = safe_chars.rsplit('.', 1) if '.' in safe_chars else (safe_chars, '')
            max_name_length = max_length - len(ext) - 1 if ext else max_length
            safe_chars = name[:max_name_length] + ('.' + ext if ext else '')
        
        return safe_chars
    
    @staticmethod
    def get_safe_save_path(directory: str, filename: str, extension: str = "") -> str:
        """Get safe file path for saving, avoiding overwrites."""
        import os
        
        if extension and not extension.startswith('.'):
            extension = '.' + extension
        
        safe_name = FileHelper.safe_filename(filename)
        full_path = os.path.join(directory, safe_name + extension)
        
        # Add number suffix if file exists
        counter = 1
        while os.path.exists(full_path):
            name_part = safe_name
            full_path = os.path.join(directory, f"{name_part}_{counter}{extension}")
            counter += 1
        
        return full_path


class StringHelper:
    """Helper class for string operations."""
    
    @staticmethod
    def truncate_text(text: str, max_length: int, suffix: str = "...") -> str:
        """Truncate text to maximum length with suffix."""
        if len(text) <= max_length:
            return text
        
        return text[:max_length - len(suffix)] + suffix
    
    @staticmethod
    def wrap_text(text: str, width: int) -> list[str]:
        """Wrap text to specified width."""
        words = text.split()
        lines = []
        current_line = []
        current_length = 0
        
        for word in words:
            if current_length + len(word) + len(current_line) <= width:
                current_line.append(word)
                current_length += len(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
                current_length = len(word)
        
        if current_line:
            lines.append(' '.join(current_line))
        
        return lines
    
    @staticmethod
    def pad_right(text: str, width: int, fill_char: str = ' ') -> str:
        """Pad text to the right to reach specified width."""
        return text.ljust(width, fill_char)
    
    @staticmethod
    def pad_left(text: str, width: int, fill_char: str = ' ') -> str:
        """Pad text to the left to reach specified width."""
        return text.rjust(width, fill_char)
    
    @staticmethod
    def center_text(text: str, width: int, fill_char: str = ' ') -> str:
        """Center text within specified width."""
        return text.center(width, fill_char)


class ErrorHelper:
    """Helper class for error handling and display."""
    
    @staticmethod
    def show_error(parent: tk.Widget, title: str, message: str):
        """Show error dialog."""
        from tkinter import messagebox
        messagebox.showerror(title, message, parent=parent)
    
    @staticmethod
    def show_warning(parent: tk.Widget, title: str, message: str):
        """Show warning dialog."""
        from tkinter import messagebox
        messagebox.showwarning(title, message, parent=parent)
    
    @staticmethod
    def show_info(parent: tk.Widget, title: str, message: str):
        """Show info dialog."""
        from tkinter import messagebox
        messagebox.showinfo(title, message, parent=parent)
    
    @staticmethod
    def confirm(parent: tk.Widget, title: str, message: str) -> bool:
        """Show confirmation dialog."""
        from tkinter import messagebox
        return messagebox.askyesno(title, message, parent=parent)
    
    @staticmethod
    def log_error(error: Exception, context: str = ""):
        """Log error with context."""
        error_msg = f"Error in {context}: {str(error)}" if context else f"Error: {str(error)}"
        logger.error(error_msg, exc_info=True)
