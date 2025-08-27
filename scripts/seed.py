"""
Sample data seeder script for Shop POS system.
Creates sample products and data for testing and demonstration.
"""
import sys
from pathlib import Path
from decimal import Decimal

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.database import init_database
from core.services import product_service, auth_service
from core.models import Product, UserRole
import logging

logger = logging.getLogger(__name__)


def seed_sample_products():
    """Create sample products for testing."""
    sample_products = [
        {
            'name': 'Samsung 25W Fast Charger',
            'barcode': '8806090012345',
            'category': 'Chargers',
            'cost_price': Decimal('3500.00'),
            'sale_price': Decimal('4500.00'),
            'stock_qty': 20,
            'reorder_level': 5
        },
        {
            'name': 'iPhone Type-C Cable 1m',
            'barcode': '1901990011111',
            'category': 'Cables',
            'cost_price': Decimal('2800.00'),
            'sale_price': Decimal('3500.00'),
            'stock_qty': 35,
            'reorder_level': 10
        },
        {
            'name': 'Wireless Handsfree XYZ',
            'barcode': '6951234509876',
            'category': 'Handsfree',
            'cost_price': Decimal('900.00'),
            'sale_price': Decimal('1200.00'),
            'stock_qty': 50,
            'reorder_level': 15
        },
        {
            'name': 'Universal Phone Stand',
            'barcode': '1234567890123',
            'category': 'Accessories',
            'cost_price': Decimal('800.00'),
            'sale_price': Decimal('1000.00'),
            'stock_qty': 25,
            'reorder_level': 8
        },
        {
            'name': 'Screen Protector iPhone 14',
            'barcode': '9876543210987',
            'category': 'Screen Protection',
            'cost_price': Decimal('500.00'),
            'sale_price': Decimal('750.00'),
            'stock_qty': 40,
            'reorder_level': 12
        },
        {
            'name': 'Samsung Galaxy Case S23',
            'barcode': '4567890123456',
            'category': 'Cases',
            'cost_price': Decimal('1200.00'),
            'sale_price': Decimal('1500.00'),
            'stock_qty': 30,
            'reorder_level': 10
        },
        {
            'name': 'Power Bank 20000mAh',
            'barcode': '7890123456789',
            'category': 'Power Banks',
            'cost_price': Decimal('4500.00'),
            'sale_price': Decimal('5500.00'),
            'stock_qty': 15,
            'reorder_level': 5
        },
        {
            'name': 'Bluetooth Speaker Mini',
            'barcode': '3456789012345',
            'category': 'Speakers',
            'cost_price': Decimal('3000.00'),
            'sale_price': Decimal('3800.00'),
            'stock_qty': 12,
            'reorder_level': 4
        },
        {
            'name': 'Car Charger Dual USB',
            'barcode': '6789012345678',
            'category': 'Chargers',
            'cost_price': Decimal('1500.00'),
            'sale_price': Decimal('2000.00'),
            'stock_qty': 18,
            'reorder_level': 6
        },
        {
            'name': 'Wireless Charging Pad',
            'barcode': '2345678901234',
            'category': 'Chargers',
            'cost_price': Decimal('2500.00'),
            'sale_price': Decimal('3200.00'),
            'stock_qty': 8,
            'reorder_level': 3
        },
        {
            'name': 'USB-C Hub 4-Port',
            'barcode': '5678901234567',
            'category': 'Accessories',
            'cost_price': Decimal('2200.00'),
            'sale_price': Decimal('2800.00'),
            'stock_qty': 22,
            'reorder_level': 7
        },
        {
            'name': 'Phone Grip Ring Stand',
            'barcode': '8901234567890',
            'category': 'Accessories',
            'cost_price': Decimal('300.00'),
            'sale_price': Decimal('450.00'),
            'stock_qty': 60,
            'reorder_level': 20
        }
    ]
    
    created_count = 0
    for product_data in sample_products:
        success, message, product = product_service.create_product(**product_data)
        if success:
            created_count += 1
            print(f"✓ Created: {product_data['name']}")
        else:
            print(f"✗ Failed to create {product_data['name']}: {message}")
    
    print(f"\nCreated {created_count} out of {len(sample_products)} sample products.")


def seed_sample_users():
    """Create sample users for testing."""
    sample_users = [
        {
            'username': 'cashier',
            'pin': '1111',
            'role': UserRole.CASHIER.value
        },
        {
            'username': 'manager',
            'pin': '2222',
            'role': UserRole.OWNER.value
        }
    ]
    
    created_count = 0
    for user_data in sample_users:
        user = auth_service.create_user(**user_data)
        if user:
            created_count += 1
            print(f"✓ Created user: {user_data['username']} ({user_data['role']})")
        else:
            print(f"✗ Failed to create user: {user_data['username']}")
    
    print(f"\nCreated {created_count} out of {len(sample_users)} sample users.")


def create_sample_barcodes_file():
    """Create a text file with sample barcodes for testing."""
    barcodes = [
        '8806090012345',  # Samsung Charger
        '1901990011111',  # iPhone Cable
        '6951234509876',  # Handsfree
        '1234567890123',  # Phone Stand
        '9876543210987',  # Screen Protector
        '4567890123456',  # Samsung Case
        '7890123456789',  # Power Bank
        '3456789012345',  # Bluetooth Speaker
        '6789012345678',  # Car Charger
        '2345678901234',  # Wireless Pad
        '5678901234567',  # USB-C Hub
        '8901234567890'   # Phone Grip
    ]
    
    assets_path = Path(__file__).parent.parent / 'assets'
    assets_path.mkdir(exist_ok=True)
    
    barcode_file = assets_path / 'sample_barcodes.txt'
    with open(barcode_file, 'w') as f:
        f.write("# Sample Barcodes for Testing\n")
        f.write("# Use these barcodes to test the scanner functionality\n\n")
        for barcode in barcodes:
            f.write(f"{barcode}\n")
    
    print(f"✓ Created sample barcodes file: {barcode_file}")


def main():
    """Main seeder function."""
    print("Shop POS Sample Data Seeder")
    print("=" * 40)
    
    # Initialize database
    print("Initializing database...")
    if not init_database():
        print("✗ Failed to initialize database")
        return
    print("✓ Database initialized")
    
    print("\nCreating sample data...")
    
    # Seed products
    print("\n1. Creating sample products:")
    seed_sample_products()
    
    # Seed users
    print("\n2. Creating sample users:")
    seed_sample_users()
    
    # Create sample barcodes file
    print("\n3. Creating sample barcodes file:")
    create_sample_barcodes_file()
    
    print("\n" + "=" * 40)
    print("Sample data creation completed!")
    print("\nDefault login credentials:")
    print("- Username: owner, PIN: 1234 (Owner)")
    print("- Username: cashier, PIN: 1111 (Cashier)")
    print("- Username: manager, PIN: 2222 (Owner)")
    print("\nYou can now run the main application to test with sample data.")


if __name__ == "__main__":
    main()
