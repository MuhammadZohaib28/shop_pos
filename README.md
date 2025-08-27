# Shop POS - Desktop Inventory & Point of Sale System

A complete offline desktop POS and inventory management system designed specifically for mobile accessories shops in Karachi. Features barcode scanner integration, thermal receipt printing, and comprehensive inventory management.

![Shop POS](https://img.shields.io/badge/Version-1.0.0-blue)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey)
![Python](https://img.shields.io/badge/Python-3.10%2B-green)

## 🌟 Features

### 💰 Point of Sale
- **Barcode Scanner Integration** - USB HID keyboard-mode scanners
- **Shopping Cart Management** - Add, remove, update quantities
- **Multiple Payment Methods** - Cash transactions with change calculation
- **Discount Support** - Apply discounts to individual items or total
- **Keyboard Shortcuts** - F2 (New Sale), F9 (Discount), F10 (Pay)

### 📦 Inventory Management
- **Product Management** - Add, edit, delete products with categories
- **Stock Tracking** - Real-time stock updates with movement history
- **Low Stock Alerts** - Automatic reorder notifications
- **Barcode Generation** - Support for EAN-13, UPC-A, Code128
- **Category Organization** - Group products by categories

### 🖨️ Receipt Printing
- **Thermal Printer Support** - ESC/POS compatible printers
- **Multiple Paper Sizes** - 58mm and 80mm receipt formats
- **USB & Network Printers** - Flexible printer connectivity
- **Custom Receipt Headers** - Shop name, address, phone number
- **Automatic Cash Drawer** - Open cash drawer after printing

### 📊 Reporting & Analytics
- **Sales Reports** - Daily, weekly, monthly summaries
- **Product Analytics** - Top-selling items, performance metrics
- **Excel Export** - Export data for external analysis
- **Dashboard Insights** - Real-time business metrics

### 🔧 Technical Features
- **Offline Operation** - No internet required, SQLite database
- **Data Backup** - Automatic database backups
- **User Management** - Multiple user accounts with roles
- **Settings Management** - Configurable shop and printer settings

## 🛠️ Installation & Setup

### Prerequisites

1. **Windows 10/11** with administrative privileges
2. **Python 3.10+** installed with PATH enabled
3. **Thermal Printer** (ESC/POS compatible) with Windows driver
4. **USB Barcode Scanner** (HID keyboard-mode)

### Step 1: Download and Extract

```bash
# Clone or download the project
git clone <repository-url>
cd shop_pos
```

### Step 2: Install Python Dependencies

```bash
# Install required packages
pip install -r requirements.txt

# Optional: For USB printers that need direct USB access
pip install pyusb==1.2.1
```

### Step 3: Initialize Database and Sample Data

```bash
# Create database and add sample data
python scripts/seed.py
```

### Step 4: Run the Application

```bash
# Start the application
python main.py
```

## 🔧 Hardware Setup

### Barcode Scanner Configuration

1. **Connect USB Scanner** - Plug into any USB port
2. **Configure Scanner** - Set to "keyboard wedge" mode with CR/LF suffix
3. **Test Scanner** - Scan barcodes from `assets/sample_barcodes.txt`

**Scanner Settings Required:**
- Mode: HID Keyboard (default)
- Suffix: Carriage Return (CR) or Line Feed (LF)
- Prefix: None (recommended)

### Thermal Printer Setup

1. **Install Printer Driver** - Use manufacturer's Windows driver
2. **Connect Printer** - USB cable or network connection
3. **Configure in Application**:
   - Go to Settings → Printer Configuration
   - Select connection type (USB/Network)
   - Enter printer details (Vendor ID, Product ID, or IP/Port)
   - Choose paper width (58mm or 80mm)

**Supported Printer Interfaces:**
- **USB**: Requires Vendor ID and Product ID
- **Network**: Requires IP address and port (usually 9100)

**Common Printer Settings:**
- Epson TM-T88 series: `0x04b8:0x0202`
- Star TSP series: `0x0519:0x0003`
- Generic ESC/POS: Check device manager

## 🚀 Building Executable

Create a standalone `.exe` file for distribution:

```bash
# Build single-file executable
pyinstaller --noconfirm --onefile --windowed --name ShopPOS --icon=assets/app.ico main.py

# Output will be in dist/ShopPOS.exe
```

## 📖 User Guide

### First Time Setup

1. **Run Application** - Double-click `ShopPOS.exe` or run `python main.py`
2. **Login** - Use default credentials:
   - Username: `owner`, PIN: `1234` (Owner)
   - Username: `cashier`, PIN: `1111` (Cashier)
3. **Configure Shop** - Go to Settings and update shop information
4. **Setup Printer** - Configure printer connection in Settings
5. **Add Products** - Use sample data or add your own products

### Daily Operations

#### Making a Sale
1. Click **"New Sale"** or press `F2`
2. **Scan products** or enter barcode manually
3. **Adjust quantities** if needed
4. **Apply discount** (press `F9`)
5. **Complete payment** (press `F10`)
6. **Print receipt** and complete transaction

#### Managing Inventory
1. Go to **Inventory** tab
2. **Add products** with barcode, prices, and stock
3. **Adjust stock levels** when receiving inventory
4. **Monitor low stock** alerts on dashboard

#### Viewing Reports
1. Go to **Reports** tab
2. **Select date range** (Today, Week, Month, Custom)
3. **View sales summaries** and product performance
4. **Export to Excel** for detailed analysis

### Keyboard Shortcuts

| Shortcut | Function |
|----------|----------|
| `F1` | Help/Shortcuts |
| `F2` | New Sale |
| `F9` | Apply Discount |
| `F10` | Complete Payment |
| `Delete` | Remove Selected Item |
| `Escape` | Cancel/Clear |
| `Ctrl+I` | Inventory |
| `Ctrl+R` | Reports |
| `Ctrl+S` | Save |

## 🔧 Troubleshooting

### Scanner Issues

**Scanner not working:**
- Check USB connection
- Verify scanner is in "keyboard wedge" mode
- Configure scanner to send CR/LF suffix
- Test in notepad - should type characters when scanned

**Scanned text appears garbled:**
- Scanner may be in wrong mode
- Reconfigure scanner using manufacturer's configuration barcodes
- Ensure HID keyboard mode is enabled

### Printer Issues

**Printer not found:**
- Check USB/Network connection
- Verify Windows driver is installed
- Check printer settings in application
- Try different USB port or restart printer

**Receipt prints garbage:**
- Printer may not be ESC/POS compatible
- Check printer model and drivers
- Verify correct paper width setting (58mm/80mm)
- Ensure printer is ready (paper loaded, lid closed)

**Network printer not responding:**
- Verify IP address and port (usually 9100)
- Check network connectivity
- Ensure printer is powered on and connected to network

### Database Issues

**Application won't start:**
- Check file permissions in application folder
- Run as administrator once to initialize database
- Check `app.log` file for detailed error messages

**Data not saving:**
- Ensure application has write permissions
- Check available disk space
- Close application properly to save data

## 📁 Project Structure

```
shop_pos/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── core/                  # Business logic and data
│   ├── config.py          # Configuration settings
│   ├── database.py        # Database management
│   ├── models.py          # Data models
│   ├── repository.py      # Data access layer
│   └── services.py        # Business services
├── ui/                    # User interface
│   ├── app.py             # Main application window
│   ├── views_dashboard.py # Dashboard view
│   ├── views_sales.py     # Sales/POS view
│   ├── views_inventory.py # Inventory management
│   └── views_reports.py   # Reports and analytics
├── utils/                 # Utility functions
│   ├── helpers.py         # Helper functions
│   ├── scanner.py         # Barcode scanner handling
│   └── shortcuts.py       # Keyboard shortcuts
├── printing/              # Receipt printing
│   ├── printer.py         # Printer interface
│   └── receipts.py        # Receipt formatting
├── reports/               # Report generation
│   └── report_service.py  # Excel export service
├── assets/                # Application assets
│   ├── app.ico            # Application icon
│   ├── logo.png           # Shop logo
│   └── sample_barcodes.txt # Test barcodes
└── scripts/               # Utility scripts
    └── seed.py            # Sample data generator
```

## 📝 Default Login Credentials

| Username | PIN  | Role    | Description |
|----------|------|---------|-------------|
| owner    | 1234 | Owner   | Full system access |
| cashier  | 1111 | Cashier | Sales and basic inventory |
| manager  | 2222 | Owner   | Full system access |

> ⚠️ **Security Note**: Change default PINs after first login!

## 🤝 Support & Updates

- **Version**: 1.0.0
- **Platform**: Windows 10/11
- **Python**: 3.10+
- **Contact**: support@shoppos.com

## 📄 License

This project is licensed under the MIT License. See LICENSE file for details.

## 🔄 Version History

### v1.0.0 (Current)
- ✅ Complete POS system with barcode scanning
- ✅ Inventory management with stock tracking
- ✅ Thermal receipt printing (58mm/80mm)
- ✅ Sales reporting and Excel export
- ✅ Multi-user support with roles
- ✅ Offline operation with SQLite database
- ✅ Dashboard with real-time analytics

---

**Happy Selling! 🛍️**
