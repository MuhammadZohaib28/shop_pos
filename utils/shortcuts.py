"""
Keyboard shortcuts management for Shop POS system.
Provides global keyboard shortcuts for common operations.
"""
import tkinter as tk
from typing import Dict, Callable, Optional, List
import logging
from core.config import (
    SHORTCUT_NEW_SALE, SHORTCUT_DISCOUNT, SHORTCUT_PAY, 
    SHORTCUT_CLEAR_LINE, SHORTCUT_ESCAPE
)

logger = logging.getLogger(__name__)


class ShortcutManager:
    """
    Manages keyboard shortcuts across the application.
    Provides centralized shortcut registration and handling.
    """
    
    def __init__(self):
        self.shortcuts: Dict[str, Callable] = {}
        self.bound_widgets: List[tk.Widget] = []
        
    def register_shortcut(self, key_sequence: str, callback: Callable, description: str = ""):
        """
        Register a keyboard shortcut.
        
        Args:
            key_sequence: Tkinter key sequence (e.g., '<F2>', '<Control-s>')
            callback: Function to call when shortcut is pressed
            description: Human-readable description of the shortcut
        """
        self.shortcuts[key_sequence] = {
            'callback': callback,
            'description': description
        }
        
        # Bind to all previously registered widgets
        for widget in self.bound_widgets:
            self._bind_shortcut(widget, key_sequence)
        
        logger.debug(f"Registered shortcut: {key_sequence} - {description}")
    
    def unregister_shortcut(self, key_sequence: str):
        """Unregister a keyboard shortcut."""
        if key_sequence in self.shortcuts:
            # Unbind from all widgets
            for widget in self.bound_widgets:
                try:
                    widget.unbind(key_sequence)
                except tk.TclError:
                    pass
            
            del self.shortcuts[key_sequence]
            logger.debug(f"Unregistered shortcut: {key_sequence}")
    
    def bind_to_widget(self, widget: tk.Widget):
        """
        Bind all registered shortcuts to a widget.
        This should be called for top-level windows and frames.
        """
        if widget not in self.bound_widgets:
            self.bound_widgets.append(widget)
            
            # Bind all existing shortcuts
            for key_sequence in self.shortcuts:
                self._bind_shortcut(widget, key_sequence)
            
            logger.debug(f"Bound shortcuts to widget: {widget}")
    
    def unbind_from_widget(self, widget: tk.Widget):
        """Unbind all shortcuts from a widget."""
        if widget in self.bound_widgets:
            self.bound_widgets.remove(widget)
            
            # Unbind all shortcuts
            for key_sequence in self.shortcuts:
                try:
                    widget.unbind(key_sequence)
                except tk.TclError:
                    pass
            
            logger.debug(f"Unbound shortcuts from widget: {widget}")
    
    def _bind_shortcut(self, widget: tk.Widget, key_sequence: str):
        """Bind a specific shortcut to a widget."""
        shortcut_info = self.shortcuts.get(key_sequence)
        if shortcut_info:
            def handler(event):
                try:
                    shortcut_info['callback']()
                except Exception as e:
                    logger.error(f"Error executing shortcut {key_sequence}: {e}")
            
            widget.bind(key_sequence, handler)
    
    def get_shortcuts_help(self) -> List[Dict]:
        """Get list of all registered shortcuts with descriptions."""
        shortcuts_list = []
        for key_sequence, info in self.shortcuts.items():
            shortcuts_list.append({
                'key': key_sequence,
                'description': info['description']
            })
        return shortcuts_list
    
    def clear_all_shortcuts(self):
        """Clear all registered shortcuts."""
        for widget in self.bound_widgets:
            for key_sequence in self.shortcuts:
                try:
                    widget.unbind(key_sequence)
                except tk.TclError:
                    pass
        
        self.shortcuts.clear()
        logger.debug("Cleared all shortcuts")


# Global shortcut manager instance
shortcut_manager = ShortcutManager()


class SalesShortcuts:
    """Predefined shortcuts for sales operations."""
    
    @staticmethod
    def setup_sales_shortcuts(
        new_sale_callback: Callable = None,
        discount_callback: Callable = None,
        pay_callback: Callable = None,
        clear_line_callback: Callable = None,
        escape_callback: Callable = None
    ):
        """
        Setup standard sales shortcuts.
        
        Args:
            new_sale_callback: Function to call for New Sale (F2)
            discount_callback: Function to call for Discount (F9)
            pay_callback: Function to call for Pay (F10)
            clear_line_callback: Function to call for Clear Line (Delete)
            escape_callback: Function to call for Escape
        """
        if new_sale_callback:
            shortcut_manager.register_shortcut(
                f'<{SHORTCUT_NEW_SALE}>',
                new_sale_callback,
                f"{SHORTCUT_NEW_SALE} - New Sale"
            )
        
        if discount_callback:
            shortcut_manager.register_shortcut(
                f'<{SHORTCUT_DISCOUNT}>',
                discount_callback,
                f"{SHORTCUT_DISCOUNT} - Apply Discount"
            )
        
        if pay_callback:
            shortcut_manager.register_shortcut(
                f'<{SHORTCUT_PAY}>',
                pay_callback,
                f"{SHORTCUT_PAY} - Payment"
            )
        
        if clear_line_callback:
            shortcut_manager.register_shortcut(
                f'<{SHORTCUT_CLEAR_LINE}>',
                clear_line_callback,
                f"{SHORTCUT_CLEAR_LINE} - Remove Selected Item"
            )
        
        if escape_callback:
            shortcut_manager.register_shortcut(
                f'<{SHORTCUT_ESCAPE}>',
                escape_callback,
                f"{SHORTCUT_ESCAPE} - Cancel/Clear"
            )


class GlobalShortcuts:
    """Global application shortcuts."""
    
    @staticmethod
    def setup_global_shortcuts(
        save_callback: Callable = None,
        settings_callback: Callable = None,
        reports_callback: Callable = None,
        inventory_callback: Callable = None,
        help_callback: Callable = None
    ):
        """
        Setup global application shortcuts.
        
        Args:
            save_callback: Function to call for Save (Ctrl+S)
            settings_callback: Function to call for Settings (Ctrl+,)
            reports_callback: Function to call for Reports (Ctrl+R)
            inventory_callback: Function to call for Inventory (Ctrl+I)
            help_callback: Function to call for Help (F1)
        """
        if save_callback:
            shortcut_manager.register_shortcut(
                '<Control-s>',
                save_callback,
                "Ctrl+S - Save"
            )
        
        if settings_callback:
            shortcut_manager.register_shortcut(
                '<Control-comma>',
                settings_callback,
                "Ctrl+, - Settings"
            )
        
        if reports_callback:
            shortcut_manager.register_shortcut(
                '<Control-r>',
                reports_callback,
                "Ctrl+R - Reports"
            )
        
        if inventory_callback:
            shortcut_manager.register_shortcut(
                '<Control-i>',
                inventory_callback,
                "Ctrl+I - Inventory"
            )
        
        if help_callback:
            shortcut_manager.register_shortcut(
                '<F1>',
                help_callback,
                "F1 - Help"
            )


class ShortcutHelpDialog:
    """Dialog to display available keyboard shortcuts."""
    
    @staticmethod
    def show_shortcuts_help(parent: tk.Widget):
        """Show dialog with all available shortcuts."""
        dialog = tk.Toplevel(parent)
        dialog.title("Keyboard Shortcuts")
        dialog.grab_set()  # Make it modal
        
        # Configure dialog
        dialog.geometry("400x300")
        dialog.transient(parent)
        
        # Create main frame
        main_frame = tk.Frame(dialog, padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = tk.Label(
            main_frame,
            text="Keyboard Shortcuts",
            font=("Arial", 14, "bold")
        )
        title_label.pack(pady=(0, 10))
        
        # Create scrollable text widget
        text_frame = tk.Frame(main_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        text_widget = tk.Text(
            text_frame,
            yscrollcommand=scrollbar.set,
            wrap=tk.WORD,
            font=("Arial", 10),
            state=tk.DISABLED
        )
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=text_widget.yview)
        
        # Get shortcuts and populate
        shortcuts = shortcut_manager.get_shortcuts_help()
        if shortcuts:
            text_widget.config(state=tk.NORMAL)
            for shortcut in shortcuts:
                key = shortcut['key'].replace('<', '').replace('>', '')
                description = shortcut['description']
                text_widget.insert(tk.END, f"{description}\n")
            text_widget.config(state=tk.DISABLED)
        else:
            text_widget.config(state=tk.NORMAL)
            text_widget.insert(tk.END, "No shortcuts configured.")
            text_widget.config(state=tk.DISABLED)
        
        # Close button
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=(10, 0))
        
        close_button = tk.Button(
            button_frame,
            text="Close",
            command=dialog.destroy,
            padx=20
        )
        close_button.pack()
        
        # Center the dialog
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (dialog.winfo_width() // 2)
        y = (dialog.winfo_screenheight() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
        
        # Focus on close button and bind Enter/Escape
        close_button.focus_set()
        dialog.bind('<Return>', lambda e: dialog.destroy())
        dialog.bind('<Escape>', lambda e: dialog.destroy())


def bind_widget_shortcuts(widget: tk.Widget):
    """Convenience function to bind shortcuts to a widget."""
    shortcut_manager.bind_to_widget(widget)


def register_shortcut(key_sequence: str, callback: Callable, description: str = ""):
    """Convenience function to register a shortcut."""
    shortcut_manager.register_shortcut(key_sequence, callback, description)


def show_shortcuts_help(parent: tk.Widget):
    """Convenience function to show shortcuts help."""
    ShortcutHelpDialog.show_shortcuts_help(parent)
