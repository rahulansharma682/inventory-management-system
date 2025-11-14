"""
Database Configuration
----------------------
Update these settings to match your local MySQL installation.
"""

# MySQL Database Configuration
DB_CONFIG = {
    'host': 'localhost',      # Change this if your MySQL server is on a different host
    'port': 3306,             # Default MySQL port
    'user': 'root',           # Change this to your MySQL username
    'password': 'your_password_here',  # Change this to your MySQL password
    'database': 'inventory_db',
    'raise_on_warnings': True
}

# Application Settings
APP_TITLE = "Inventory Management System"
APP_VERSION = "1.0.0"

# UI Settings
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 700
TABLE_COLUMNS = ('ID', 'Name', 'SKU', 'Quantity', 'Reorder Level', 'Unit Price')
