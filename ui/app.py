"""
Main UI framework for Shop POS system.
Contains the root window, global styles, and navigation management.
"""
import tkinter as tk
from tkinter import ttk
import logging
from typing import Dict, Type, Optional, Any
from core.config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FONT_SIZE_NORMAL, FONT_SIZE_LARGE,
    FONT_SIZE_XLARGE, APP_NAME, APP_VERSION
)
from utils.shortcuts import bind_widget_shortcuts, GlobalShortcuts
from utils.helpers import ErrorHelper

logger = logging.getLogger(__name__)


class StyleManager:
    """Manages global UI styles and themes."""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.setup_styles()
    
    def setup_styles(self):
        """Setup global styles for the application."""
        # Configure ttk styles
        style = ttk.Style()
        
        # Use a modern theme if available
        available_themes = style.theme_names()
        if 'clam' in available_themes:
            style.theme_use('clam')
        elif 'alt' in available_themes:
            style.theme_use('alt')
        
        # Configure button styles
        style.configure(
            'Large.TButton',
            font=('Arial', FONT_SIZE_LARGE, 'bold'),
            padding=(20, 10)
        )
        
        style.configure(
            'Dashboard.TButton',
            font=('Arial', FONT_SIZE_NORMAL, 'bold'),
            padding=(15, 8)
        )
        
        style.configure(
            'Action.TButton',
            font=('Arial', FONT_SIZE_NORMAL),
            padding=(10, 5)
        )
        
        # Configure label styles
        style.configure(
            'Title.TLabel',
            font=('Arial', FONT_SIZE_XLARGE, 'bold'),
            foreground='#2c3e50'
        )
        
        style.configure(
            'Heading.TLabel',
            font=('Arial', FONT_SIZE_LARGE, 'bold'),
            foreground='#34495e'
        )
        
        style.configure(
            'Currency.TLabel',
            font=('Arial', FONT_SIZE_LARGE, 'bold'),
            foreground='#27ae60'
        )
        
        style.configure(
            'Error.TLabel',
            font=('Arial', FONT_SIZE_NORMAL),
            foreground='#e74c3c'
        )
        
        # Configure frame styles
        style.configure(
            'Card.TFrame',
            relief='solid',
            borderwidth=1,
            padding=(10, 10)
        )
        
        # Configure treeview styles
        style.configure(
            'Treeview.Heading',
            font=('Arial', FONT_SIZE_NORMAL, 'bold')
        )
        
        style.configure(
            'Treeview',
            font=('Arial', FONT_SIZE_NORMAL),
            rowheight=25
        )
        
        # Root window configuration
        self.root.configure(bg='#ecf0f1')


class NavigationManager:
    """Manages navigation between different views."""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.current_view: Optional[Any] = None
        self.views: Dict[str, Type] = {}
        self.main_frame: Optional[tk.Frame] = None
        
    def register_view(self, name: str, view_class: Type):
        """Register a view class."""
        self.views[name] = view_class
        logger.debug(f"Registered view: {name}")
    
    def show_view(self, name: str, **kwargs):
        """Show a specific view."""
        if name not in self.views:
            logger.error(f"View '{name}' not found")
            return
        
        try:
            # Destroy current view if exists
            if self.current_view:
                if hasattr(self.current_view, 'on_hide'):
                    self.current_view.on_hide()
                self.current_view.destroy()
            
            # Create and show new view
            view_class = self.views[name]
            self.current_view = view_class(self.main_frame, **kwargs)
            self.current_view.pack(fill=tk.BOTH, expand=True)
            
            # Call on_show if available
            if hasattr(self.current_view, 'on_show'):
                self.current_view.on_show()
            
            logger.info(f"Showed view: {name}")
            
        except Exception as e:
            logger.error(f"Error showing view '{name}': {e}")
            ErrorHelper.show_error(self.root, "Navigation Error", 
                                 f"Failed to open {name}: {str(e)}")
    
    def get_current_view(self):
        """Get the currently active view."""
        return self.current_view
    
    def set_main_frame(self, frame: tk.Frame):
        """Set the main content frame."""
        self.main_frame = frame


class MenuManager:
    """Manages the application menu bar."""
    
    def __init__(self, root: tk.Tk, navigation: NavigationManager):
        self.root = root
        self.navigation = navigation
        self.menubar = tk.Menu(root)
        self.setup_menus()
        
    def setup_menus(self):
        """Setup application menus."""
        # File menu
        file_menu = tk.Menu(self.menubar, tearoff=0)
        file_menu.add_command(label="New Sale", command=lambda: self.navigation.show_view('sales'))
        file_menu.add_separator()
        file_menu.add_command(label="Settings", command=self.show_settings)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        self.menubar.add_cascade(label="File", menu=file_menu)
        
        # Inventory menu
        inventory_menu = tk.Menu(self.menubar, tearoff=0)
        inventory_menu.add_command(label="Manage Products", command=lambda: self.navigation.show_view('inventory'))
        inventory_menu.add_command(label="Low Stock Report", command=self.show_low_stock)
        inventory_menu.add_separator()
        inventory_menu.add_command(label="Add Product", command=self.add_product)
        inventory_menu.add_command(label="Adjust Stock", command=self.adjust_stock)
        self.menubar.add_cascade(label="Inventory", menu=inventory_menu)
        
        # Sales menu
        sales_menu = tk.Menu(self.menubar, tearoff=0)
        sales_menu.add_command(label="Point of Sale", command=lambda: self.navigation.show_view('sales'))
        sales_menu.add_command(label="Sales History", command=self.show_sales_history)
        sales_menu.add_separator()
        sales_menu.add_command(label="Today's Summary", command=self.show_today_summary)
        self.menubar.add_cascade(label="Sales", menu=sales_menu)
        
        # Reports menu
        reports_menu = tk.Menu(self.menubar, tearoff=0)
        reports_menu.add_command(label="Sales Reports", command=lambda: self.navigation.show_view('reports'))
        reports_menu.add_command(label="Product Reports", command=self.show_product_reports)
        reports_menu.add_separator()
        reports_menu.add_command(label="Export Data", command=self.export_data)
        self.menubar.add_cascade(label="Reports", menu=reports_menu)
        
        # Help menu
        help_menu = tk.Menu(self.menubar, tearoff=0)
        help_menu.add_command(label="Keyboard Shortcuts", command=self.show_shortcuts)
        help_menu.add_command(label="User Guide", command=self.show_user_guide)
        help_menu.add_separator()
        help_menu.add_command(label="About", command=self.show_about)
        self.menubar.add_cascade(label="Help", menu=help_menu)
        
        self.root.config(menu=self.menubar)
    
    def show_settings(self):
        """Show settings dialog."""
        # This will be implemented when settings view is created
        logger.info("Settings menu clicked")
    
    def show_low_stock(self):
        """Show low stock report."""
        logger.info("Low stock menu clicked")
    
    def add_product(self):
        """Show add product dialog."""
        logger.info("Add product menu clicked")
    
    def adjust_stock(self):
        """Show stock adjustment dialog."""
        logger.info("Adjust stock menu clicked")
    
    def show_sales_history(self):
        """Show sales history."""
        logger.info("Sales history menu clicked")
    
    def show_today_summary(self):
        """Show today's sales summary."""
        logger.info("Today's summary menu clicked")
    
    def show_product_reports(self):
        """Show product reports."""
        logger.info("Product reports menu clicked")
    
    def export_data(self):
        """Show export data dialog."""
        logger.info("Export data menu clicked")
    
    def show_shortcuts(self):
        """Show keyboard shortcuts help."""
        from utils.shortcuts import show_shortcuts_help
        show_shortcuts_help(self.root)
    
    def show_user_guide(self):
        """Show user guide."""
        ErrorHelper.show_info(self.root, "User Guide", 
                            "User guide will be available in the final version.")
    
    def show_about(self):
        """Show about dialog."""
        about_text = f"""
{APP_NAME} {APP_VERSION}

Desktop Inventory & POS System
For mobile accessories shops in Karachi

Features:
• Barcode scanner integration
• Thermal receipt printing
• Inventory management
• Sales reporting
• Offline operation

Contact: support@shoppos.com
"""
        ErrorHelper.show_info(self.root, "About", about_text)


class StatusBar:
    """Status bar at the bottom of the application."""
    
    def __init__(self, parent: tk.Widget):
        self.frame = tk.Frame(parent, relief=tk.SUNKEN, bd=1)
        self.frame.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Status label
        self.status_label = tk.Label(
            self.frame, 
            text="Ready", 
            anchor=tk.W,
            font=('Arial', 9)
        )
        self.status_label.pack(side=tk.LEFT, padx=5, pady=2)
        
        # Separator
        separator = tk.Frame(self.frame, width=2, bg='gray')
        separator.pack(side=tk.RIGHT, fill=tk.Y, padx=5)
        
        # Version label
        self.version_label = tk.Label(
            self.frame, 
            text=f"v{APP_VERSION}", 
            anchor=tk.E,
            font=('Arial', 9),
            fg='gray'
        )
        self.version_label.pack(side=tk.RIGHT, padx=5, pady=2)
        
    def set_status(self, message: str):
        """Set status message."""
        self.status_label.config(text=message)
        logger.debug(f"Status: {message}")


class ToolbarManager:
    """Manages the main toolbar."""
    
    def __init__(self, parent: tk.Widget, navigation: NavigationManager):
        self.navigation = navigation
        self.frame = tk.Frame(parent, bg='#34495e', height=60)
        self.frame.pack(side=tk.TOP, fill=tk.X)
        self.frame.pack_propagate(False)  # Maintain fixed height
        
        self.create_toolbar_buttons()
    
    def create_toolbar_buttons(self):
        """Create toolbar buttons."""
        button_config = {
            'font': ('Arial', FONT_SIZE_NORMAL, 'bold'),
            'bg': '#3498db',
            'fg': 'white',
            'relief': tk.FLAT,
            'padx': 20,
            'pady': 10,
            'cursor': 'hand2'
        }
        
        # Dashboard button
        dashboard_btn = tk.Button(
            self.frame,
            text="🏠 Dashboard",
            command=lambda: self.navigation.show_view('dashboard'),
            **button_config
        )
        dashboard_btn.pack(side=tk.LEFT, padx=5, pady=10)
        
        # Sales button
        sales_btn = tk.Button(
            self.frame,
            text="💰 Sales",
            command=lambda: self.navigation.show_view('sales'),
            bg='#27ae60',
            **{k: v for k, v in button_config.items() if k != 'bg'}
        )
        sales_btn.pack(side=tk.LEFT, padx=5, pady=10)
        
        # Inventory button
        inventory_btn = tk.Button(
            self.frame,
            text="📦 Inventory",
            command=lambda: self.navigation.show_view('inventory'),
            **button_config
        )
        inventory_btn.pack(side=tk.LEFT, padx=5, pady=10)
        
        # Reports button
        reports_btn = tk.Button(
            self.frame,
            text="📊 Reports",
            command=lambda: self.navigation.show_view('reports'),
            **button_config
        )
        reports_btn.pack(side=tk.LEFT, padx=5, pady=10)


class ShopPOSApp:
    """Main application class."""
    
    def __init__(self):
        self.root = tk.Tk()
        self.navigation = NavigationManager(self.root)
        self.style_manager = StyleManager(self.root)
        self.current_user = None
        
        self.setup_window()
        self.setup_ui()
        self.setup_shortcuts()
        
    def setup_window(self):
        """Setup main window properties."""
        self.root.title(f"{APP_NAME} - v{APP_VERSION}")
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.minsize(800, 600)
        
        # Center the window
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (WINDOW_WIDTH // 2)
        y = (self.root.winfo_screenheight() // 2) - (WINDOW_HEIGHT // 2)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{x}+{y}")
        
        # Set window icon (will be added later)
        # self.root.iconbitmap('assets/app.ico')
        
        # Handle window close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_ui(self):
        """Setup the main UI components."""
        # Create main content frame
        self.main_content_frame = tk.Frame(self.root)
        self.main_content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Setup navigation
        self.navigation.set_main_frame(self.main_content_frame)
        
        # Create toolbar
        self.toolbar = ToolbarManager(self.root, self.navigation)
        
        # Create menu
        self.menu = MenuManager(self.root, self.navigation)
        
        # Create status bar
        self.status_bar = StatusBar(self.root)
        
        # Register views (will be populated when views are imported)
        self.register_views()
    
    def register_views(self):
        """Register all application views."""
        try:
            # Import views here to avoid circular imports
            from ui.views_dashboard import DashboardView
            from ui.views_sales import SalesView
            from ui.views_inventory import InventoryView
            from ui.views_reports import ReportsView
            
            self.navigation.register_view('dashboard', DashboardView)
            self.navigation.register_view('sales', SalesView)
            self.navigation.register_view('inventory', InventoryView)
            self.navigation.register_view('reports', ReportsView)
            
            # Show default view
            self.navigation.show_view('dashboard')
            
        except ImportError as e:
            logger.warning(f"Some views not available: {e}")
            # Create placeholder view
            self.create_placeholder_view()
    
    def create_placeholder_view(self):
        """Create a placeholder view when actual views are not available."""
        placeholder = tk.Frame(self.main_content_frame)
        placeholder.pack(fill=tk.BOTH, expand=True)
        
        label = tk.Label(
            placeholder,
            text="Shop POS System\n\nViews are being implemented...",
            font=('Arial', 16),
            justify=tk.CENTER
        )
        label.pack(expand=True)
        
        self.status_bar.set_status("Application loaded - Views pending implementation")
    
    def setup_shortcuts(self):
        """Setup global keyboard shortcuts."""
        bind_widget_shortcuts(self.root)
        
        # Setup global shortcuts
        GlobalShortcuts.setup_global_shortcuts(
            settings_callback=self.show_settings,
            reports_callback=lambda: self.navigation.show_view('reports'),
            inventory_callback=lambda: self.navigation.show_view('inventory'),
            help_callback=self.show_help
        )
    
    def show_settings(self):
        """Show settings dialog."""
        self.status_bar.set_status("Opening settings...")
        # Settings dialog will be implemented later
        ErrorHelper.show_info(self.root, "Settings", 
                            "Settings dialog will be implemented soon.")
    
    def show_help(self):
        """Show help dialog."""
        from utils.shortcuts import show_shortcuts_help
        show_shortcuts_help(self.root)
    
    def set_current_user(self, user):
        """Set current logged-in user."""
        self.current_user = user
        if user:
            self.root.title(f"{APP_NAME} - {user.username} - v{APP_VERSION}")
            self.status_bar.set_status(f"Logged in as {user.username}")
        else:
            self.root.title(f"{APP_NAME} - v{APP_VERSION}")
            self.status_bar.set_status("Not logged in")
    
    def on_closing(self):
        """Handle application closing."""
        try:
            # Perform cleanup
            if hasattr(self, 'current_view') and self.current_view:
                if hasattr(self.current_view, 'on_hide'):
                    self.current_view.on_hide()
            
            # Close database connections
            from core.database import db_manager
            db_manager.close()
            
            logger.info("Application closing")
            self.root.destroy()
            
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")
            self.root.destroy()
    
    def run(self):
        """Start the application main loop."""
        try:
            logger.info("Starting Shop POS application")
            self.status_bar.set_status("Application started")
            self.root.mainloop()
        except Exception as e:
            logger.error(f"Error running application: {e}")
            ErrorHelper.show_error(None, "Application Error", 
                                 f"Failed to run application: {str(e)}")


def create_app() -> ShopPOSApp:
    """Factory function to create the main application."""
    return ShopPOSApp()
