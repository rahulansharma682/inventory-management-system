# Inventory Management System

A desktop inventory management application built with Python, Tkinter, and MySQL. This application provides a complete solution for managing product inventory with features like stock tracking, low-stock alerts, and comprehensive CRUD operations.

**Note:** This project is an extension of a Mini Project for the Database Management Systems course at Amrita Vishwa Vidyapeetham, 2021.

## Tech Stack

- **Python 3** - Core programming language
- **MySQL** - Relational database management system
- **Tkinter** - GUI framework (included with Python)
- **mysql-connector-python** - MySQL database connector

## Features

### Product Management
- **Add Products** - Create new products with name, SKU, quantity, reorder level, and unit price
- **Edit Products** - Update product information (name, SKU, reorder level, price)
- **Delete Products** - Remove products from inventory with confirmation
- **Search Products** - Search by product name or SKU
- **View All Products** - Comprehensive table view with all product details

### Stock Management
- **Stock In** - Increase product quantity with movement tracking
- **Stock Out** - Decrease product quantity with validation to prevent negative stock
- **Stock Movement History** - Track all inventory changes with timestamps
- **Low Stock Alerts** - Visual indicators and dedicated view for products at or below reorder level

### User Interface
- **Clean Tkinter Interface** - Professional-looking desktop application
- **Sortable Table View** - Click column headers to sort
- **Real-time Search** - Quick search functionality
- **Visual Indicators** - Color-coded low-stock items
- **Status Bar** - Shows inventory statistics (total products, total value, low-stock count)
- **Menu Bar & Toolbar** - Easy access to all features

## Project Structure

```
Inventory-Management-System/
│
├── README.md              # Project documentation
├── requirements.txt       # Python dependencies
├── schema.sql            # Database schema and sample data
├── config.py             # Database configuration settings
├── db.py                 # Database connection helpers
├── models.py             # Data access layer (CRUD operations)
├── service.py            # Business logic layer
├── gui.py                # Tkinter GUI interface
└── main.py               # Application entry point
```

## Database Schema

### Products Table
- `id` - Primary key (auto-increment)
- `name` - Product name (VARCHAR 255)
- `sku` - Stock Keeping Unit, unique identifier (VARCHAR 100)
- `quantity` - Current stock quantity (INT)
- `reorder_level` - Minimum stock level before reorder (INT)
- `unit_price` - Price per unit (DECIMAL 10,2)
- `created_at` - Timestamp of creation
- `updated_at` - Timestamp of last update

### Stock Movements Table
- `id` - Primary key (auto-increment)
- `product_id` - Foreign key to products table
- `change_type` - ENUM('IN', 'OUT')
- `quantity_change` - Amount changed (INT)
- `note` - Optional description (VARCHAR 255)
- `created_at` - Timestamp of movement

## Setup Instructions

### Prerequisites
- Python 3.7 or higher
- MySQL Server 5.7 or higher

### Installation Steps

1. **Clone or download this repository**
   ```bash
   git clone <repository-url>
   cd Inventory-Management-System
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install required dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up MySQL database**
   - Ensure MySQL server is running
   - Open MySQL client or workbench
   - Run the schema.sql file:
     ```bash
     mysql -u root -p < schema.sql
     ```
   - This will create the `inventory_db` database and tables with sample data

5. **Configure database credentials**
   - Open `config.py`
   - Update the database settings:
     ```python
     DB_CONFIG = {
         'host': 'localhost',
         'port': 3306,
         'user': 'your_mysql_username',
         'password': 'your_mysql_password',
         'database': 'inventory_db'
     }
     ```

6. **Test database connection**
   ```bash
   python db.py
   ```
   - You should see "✓ Database connection successful!"

7. **Run the application**
   ```bash
   python main.py
   ```

## Usage Guide

### Adding a Product
1. Click "Add Product" button in toolbar or menu
2. Fill in the form:
   - **Name**: Product name
   - **SKU**: Unique identifier (e.g., "LPT-001")
   - **Quantity**: Initial stock quantity
   - **Reorder Level**: Minimum stock before reorder
   - **Unit Price**: Price per unit
3. Click "Save"

### Editing a Product
1. Select a product in the table
2. Click "Edit Product" or double-click the row
3. Modify the fields (quantity is changed via Stock In/Out)
4. Click "Save"

### Deleting a Product
1. Select a product in the table
2. Click "Delete Product"
3. Confirm deletion

### Managing Stock
1. **Increase Stock**: Select product → Click "Stock In" → Enter quantity
2. **Decrease Stock**: Select product → Click "Stock Out" → Enter quantity
3. Stock movements are automatically logged

### Viewing Low Stock
- Click "Low Stock" button to see products at or below reorder level
- Low-stock items are highlighted in red in the main table

### Searching Products
- Use the search box in the toolbar
- Type product name or SKU
- Press Enter or click "Go"
- Click "Clear" to show all products

## Screenshots

![Main-Interface](screenshots/main_interface.png)
![Add-Product-Dialog](screenshots/add_product.png)
![Low-Stock-View](screenshots/low_stock.png)

## Code Architecture

### Layered Architecture
1. **Presentation Layer** (gui.py) - Tkinter interface
2. **Business Logic Layer** (service.py) - Validation and business rules
3. **Data Access Layer** (models.py) - Database operations
4. **Database Layer** (db.py) - Connection management

### Design Patterns
- **MVC Pattern** - Separation of concerns
- **Context Manager** - Safe database operations with automatic cleanup
- **Service Layer Pattern** - Business logic abstraction

## Error Handling

The application includes comprehensive error handling:
- Database connection errors with helpful messages
- Input validation (non-empty fields, positive numbers, etc.)
- Duplicate SKU prevention
- Negative stock prevention
- User-friendly error messages via message boxes

## Future Enhancements

Potential features for future versions:
- Multi-user support with authentication
- Product categories and tags
- Barcode scanning support
- Export to CSV/Excel
- Import from CSV
- Advanced reporting and analytics
- Product images
- Supplier management
- Purchase order tracking
- Email notifications for low stock

## Contributing

This is an academic portfolio project, but suggestions and improvements are welcome!

## License

This project is open source and available for educational purposes.

## Author

Academic Project - Extended from Database Management Systems course Mini Project
Amrita Vishwa Vidyapeetham, 2021

## Troubleshooting

### Database Connection Issues
- Verify MySQL server is running: `mysql -u root -p`
- Check credentials in `config.py`
- Ensure database exists: `SHOW DATABASES;`

### Module Import Errors
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

### GUI Not Displaying
- Verify Tkinter is installed (included with most Python installations)
- On Linux, install: `sudo apt-get install python3-tk`

## Support

For issues or questions, please open an issue in the repository.

---

**Note**: This application is designed for educational and portfolio demonstration purposes. For production use, consider adding authentication, logging, backup strategies, and additional security measures.
