"""
Dashboard view for Shop POS system.
Shows overview statistics, quick actions, and navigation.
"""
import tkinter as tk
from tkinter import ttk
import logging
from decimal import Decimal
from core.repository import report_repo
from core.services import sales_service
from utils.helpers import CurrencyHelper, ErrorHelper

logger = logging.getLogger(__name__)


class DashboardView(tk.Frame):
    """Main dashboard view with statistics and quick actions."""
    
    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.stats = None
        self.create_widgets()
        self.refresh_stats()
    
    def create_widgets(self):
        """Create dashboard widgets."""
        # Main container with padding
        main_container = tk.Frame(self, bg='#ecf0f1', padx=20, pady=20)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = tk.Label(
            main_container,
            text="📊 Dashboard",
            font=('Arial', 24, 'bold'),
            bg='#ecf0f1',
            fg='#2c3e50'
        )
        title_label.pack(pady=(0, 20))
        
        # Statistics cards container
        stats_frame = tk.Frame(main_container, bg='#ecf0f1')
        stats_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Create statistics cards
        self.create_stats_cards(stats_frame)
        
        # Quick actions section
        actions_frame = tk.Frame(main_container, bg='#ecf0f1')
        actions_frame.pack(fill=tk.X, pady=(0, 20))
        
        actions_label = tk.Label(
            actions_frame,
            text="Quick Actions",
            font=('Arial', 18, 'bold'),
            bg='#ecf0f1',
            fg='#34495e'
        )
        actions_label.pack(anchor=tk.W, pady=(0, 10))
        
        self.create_quick_actions(actions_frame)
        
        # Recent activity section
        activity_frame = tk.Frame(main_container, bg='#ecf0f1')
        activity_frame.pack(fill=tk.BOTH, expand=True)
        
        activity_label = tk.Label(
            activity_frame,
            text="Today's Activity",
            font=('Arial', 18, 'bold'),
            bg='#ecf0f1',
            fg='#34495e'
        )
        activity_label.pack(anchor=tk.W, pady=(0, 10))
        
        self.create_activity_section(activity_frame)
    
    def create_stats_cards(self, parent):
        """Create statistics cards."""
        # Container for cards
        cards_container = tk.Frame(parent, bg='#ecf0f1')
        cards_container.pack(fill=tk.X)
        
        # Configure grid weights for equal distribution
        for i in range(4):
            cards_container.grid_columnconfigure(i, weight=1)
        
        # Card configurations
        self.cards = {}
        card_configs = [
            {
                'key': 'products',
                'title': 'Total Products',
                'value': '0',
                'color': '#3498db',
                'icon': '📦'
            },
            {
                'key': 'low_stock',
                'title': 'Low Stock',
                'value': '0',
                'color': '#e74c3c',
                'icon': '⚠️'
            },
            {
                'key': 'today_sales',
                'title': "Today's Sales",
                'value': '0',
                'color': '#27ae60',
                'icon': '💰'
            },
            {
                'key': 'today_revenue',
                'title': "Today's Revenue",
                'value': 'Rs 0',
                'color': '#f39c12',
                'icon': '📈'
            }
        ]
        
        for i, config in enumerate(card_configs):
            card = self.create_stat_card(cards_container, config)
            card.grid(row=0, column=i, padx=10, pady=10, sticky='ew')
            self.cards[config['key']] = card
    
    def create_stat_card(self, parent, config):
        """Create a single statistics card."""
        # Card frame with border and background
        card_frame = tk.Frame(
            parent,
            bg='white',
            relief=tk.RAISED,
            bd=1,
            padx=20,
            pady=15
        )
        
        # Icon and title row
        header_frame = tk.Frame(card_frame, bg='white')
        header_frame.pack(fill=tk.X, pady=(0, 5))
        
        icon_label = tk.Label(
            header_frame,
            text=config['icon'],
            font=('Arial', 20),
            bg='white',
            fg=config['color']
        )
        icon_label.pack(side=tk.LEFT)
        
        title_label = tk.Label(
            header_frame,
            text=config['title'],
            font=('Arial', 11),
            bg='white',
            fg='#7f8c8d'
        )
        title_label.pack(side=tk.RIGHT)
        
        # Value label
        value_label = tk.Label(
            card_frame,
            text=config['value'],
            font=('Arial', 18, 'bold'),
            bg='white',
            fg=config['color']
        )
        value_label.pack(anchor=tk.W)
        
        # Store reference to value label for updates
        card_frame.value_label = value_label
        
        return card_frame
    
    def create_quick_actions(self, parent):
        """Create quick action buttons."""
        actions_container = tk.Frame(parent, bg='#ecf0f1')
        actions_container.pack(fill=tk.X)
        
        button_config = {
            'font': ('Arial', 12, 'bold'),
            'relief': tk.FLAT,
            'cursor': 'hand2',
            'padx': 20,
            'pady': 10
        }
        
        # New Sale button
        new_sale_btn = tk.Button(
            actions_container,
            text="🛒 New Sale",
            bg='#27ae60',
            fg='white',
            command=self.on_new_sale,
            **button_config
        )
        new_sale_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Add Product button
        add_product_btn = tk.Button(
            actions_container,
            text="➕ Add Product",
            bg='#3498db',
            fg='white',
            command=self.on_add_product,
            **button_config
        )
        add_product_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # View Reports button
        reports_btn = tk.Button(
            actions_container,
            text="📊 View Reports",
            bg='#9b59b6',
            fg='white',
            command=self.on_view_reports,
            **button_config
        )
        reports_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Manage Inventory button
        inventory_btn = tk.Button(
            actions_container,
            text="📋 Manage Inventory",
            bg='#e67e22',
            fg='white',
            command=self.on_manage_inventory,
            **button_config
        )
        inventory_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Refresh button
        refresh_btn = tk.Button(
            actions_container,
            text="🔄 Refresh",
            bg='#95a5a6',
            fg='white',
            command=self.refresh_stats,
            **button_config
        )
        refresh_btn.pack(side=tk.RIGHT)
    
    def create_activity_section(self, parent):
        """Create today's activity section."""
        # Activity summary frame
        summary_frame = tk.Frame(parent, bg='white', relief=tk.RAISED, bd=1, padx=15, pady=15)
        summary_frame.pack(fill=tk.BOTH, expand=True)
        
        # Summary text
        self.activity_text = tk.Text(
            summary_frame,
            height=8,
            font=('Arial', 11),
            wrap=tk.WORD,
            state=tk.DISABLED,
            bg='#f8f9fa',
            relief=tk.FLAT
        )
        self.activity_text.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbar for text
        scrollbar = tk.Scrollbar(summary_frame, orient=tk.VERTICAL, command=self.activity_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.activity_text.config(yscrollcommand=scrollbar.set)
    
    def refresh_stats(self):
        """Refresh dashboard statistics."""
        try:
            # Get dashboard statistics
            self.stats = report_repo.get_dashboard_stats()
            
            # Update cards
            if 'products' in self.cards:
                self.cards['products'].value_label.config(text=str(self.stats.total_products))
            
            if 'low_stock' in self.cards:
                self.cards['low_stock'].value_label.config(text=str(self.stats.low_stock_products))
            
            if 'today_sales' in self.cards:
                self.cards['today_sales'].value_label.config(text=str(self.stats.today_sales_count))
            
            if 'today_revenue' in self.cards:
                revenue_text = CurrencyHelper.format_currency(self.stats.today_revenue)
                self.cards['today_revenue'].value_label.config(text=revenue_text)
            
            # Update activity section
            self.update_activity_summary()
            
            logger.info("Dashboard stats refreshed successfully")
            
        except Exception as e:
            logger.error(f"Error refreshing dashboard stats: {e}")
            ErrorHelper.show_error(self, "Dashboard Error", 
                                 f"Failed to refresh statistics: {str(e)}")
    
    def update_activity_summary(self):
        """Update the activity summary section."""
        try:
            # Get today's sales summary
            summary = sales_service.get_today_sales_summary()
            
            # Prepare activity text
            activity_lines = [
                f"📈 Sales Overview for Today:",
                f"",
                f"• Total Sales: {summary['total_sales']} transactions",
                f"• Total Revenue: {CurrencyHelper.format_currency(summary['total_revenue'])}",
                f"• Items Sold: {summary['total_items']} pieces",
                f"• Average Sale: {CurrencyHelper.format_currency(summary['avg_sale_amount'])}",
                f"",
            ]
            
            if summary['total_sales'] > 0:
                activity_lines.extend([
                    f"📋 Recent Sales:",
                    f""
                ])
                
                # Show last 5 sales
                recent_sales = summary['sales'][:5]
                for sale in recent_sales:
                    time_str = sale.created_at.strftime("%H:%M") if sale.created_at else "N/A"
                    activity_lines.append(
                        f"• {time_str} - Invoice {sale.invoice_no} - "
                        f"{CurrencyHelper.format_currency(sale.grand_total)}"
                    )
            else:
                activity_lines.extend([
                    f"💡 No sales recorded today yet.",
                    f"   Click 'New Sale' to start selling!"
                ])
            
            # Stock alerts
            if self.stats and self.stats.low_stock_products > 0:
                activity_lines.extend([
                    f"",
                    f"⚠️ Stock Alerts:",
                    f"• {self.stats.low_stock_products} products are running low on stock",
                    f"  Check inventory to reorder items."
                ])
            
            # Update text widget
            self.activity_text.config(state=tk.NORMAL)
            self.activity_text.delete(1.0, tk.END)
            self.activity_text.insert(tk.END, "\n".join(activity_lines))
            self.activity_text.config(state=tk.DISABLED)
            
        except Exception as e:
            logger.error(f"Error updating activity summary: {e}")
            self.activity_text.config(state=tk.NORMAL)
            self.activity_text.delete(1.0, tk.END)
            self.activity_text.insert(tk.END, f"Error loading activity summary: {str(e)}")
            self.activity_text.config(state=tk.DISABLED)
    
    def on_new_sale(self):
        """Handle new sale button click."""
        try:
            # Navigate to sales view
            parent = self.winfo_toplevel()
            if hasattr(parent, 'navigation'):
                parent.navigation.show_view('sales')
            else:
                ErrorHelper.show_info(self, "Navigation", 
                                    "Sales view will be implemented soon.")
        except Exception as e:
            logger.error(f"Error navigating to sales: {e}")
            ErrorHelper.show_error(self, "Navigation Error", str(e))
    
    def on_add_product(self):
        """Handle add product button click."""
        try:
            # Navigate to inventory view with add mode
            parent = self.winfo_toplevel()
            if hasattr(parent, 'navigation'):
                parent.navigation.show_view('inventory', mode='add')
            else:
                ErrorHelper.show_info(self, "Navigation", 
                                    "Add Product dialog will be implemented soon.")
        except Exception as e:
            logger.error(f"Error navigating to add product: {e}")
            ErrorHelper.show_error(self, "Navigation Error", str(e))
    
    def on_view_reports(self):
        """Handle view reports button click."""
        try:
            # Navigate to reports view
            parent = self.winfo_toplevel()
            if hasattr(parent, 'navigation'):
                parent.navigation.show_view('reports')
            else:
                ErrorHelper.show_info(self, "Navigation", 
                                    "Reports view will be implemented soon.")
        except Exception as e:
            logger.error(f"Error navigating to reports: {e}")
            ErrorHelper.show_error(self, "Navigation Error", str(e))
    
    def on_manage_inventory(self):
        """Handle manage inventory button click."""
        try:
            # Navigate to inventory view
            parent = self.winfo_toplevel()
            if hasattr(parent, 'navigation'):
                parent.navigation.show_view('inventory')
            else:
                ErrorHelper.show_info(self, "Navigation", 
                                    "Inventory view will be implemented soon.")
        except Exception as e:
            logger.error(f"Error navigating to inventory: {e}")
            ErrorHelper.show_error(self, "Navigation Error", str(e))
    
    def on_show(self):
        """Called when view becomes visible."""
        self.refresh_stats()
    
    def on_hide(self):
        """Called when view is hidden."""
        pass
