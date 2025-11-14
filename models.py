"""
Data Access Layer (Models)
---------------------------
Contains all database CRUD operations for products and stock movements.
"""

from typing import Optional, List, Dict, Any
from decimal import Decimal
import db


# ============================================================================
# PRODUCT OPERATIONS
# ============================================================================

def create_product(name: str, sku: str, quantity: int, reorder_level: int, unit_price: float) -> int:
    """
    Create a new product in the database.

    Args:
        name: Product name
        sku: Stock Keeping Unit (unique identifier)
        quantity: Initial quantity
        reorder_level: Minimum stock level before reorder
        unit_price: Price per unit

    Returns:
        int: ID of the newly created product

    Raises:
        Exception: If product creation fails (e.g., duplicate SKU)
    """
    query = """
        INSERT INTO products (name, sku, quantity, reorder_level, unit_price)
        VALUES (%s, %s, %s, %s, %s)
    """
    with db.get_cursor() as (conn, cursor):
        cursor.execute(query, (name, sku, quantity, reorder_level, unit_price))
        return cursor.lastrowid


def update_product(product_id: int, name: str, sku: str, reorder_level: int, unit_price: float) -> bool:
    """
    Update product information (excluding quantity).

    Args:
        product_id: ID of the product to update
        name: New product name
        sku: New SKU
        reorder_level: New reorder level
        unit_price: New unit price

    Returns:
        bool: True if update successful, False otherwise
    """
    query = """
        UPDATE products
        SET name = %s, sku = %s, reorder_level = %s, unit_price = %s
        WHERE id = %s
    """
    with db.get_cursor() as (conn, cursor):
        cursor.execute(query, (name, sku, reorder_level, unit_price, product_id))
        return cursor.rowcount > 0


def update_product_quantity(product_id: int, new_quantity: int) -> bool:
    """
    Update product quantity directly.

    Args:
        product_id: ID of the product
        new_quantity: New quantity value

    Returns:
        bool: True if update successful, False otherwise
    """
    if new_quantity < 0:
        raise ValueError("Quantity cannot be negative")

    query = "UPDATE products SET quantity = %s WHERE id = %s"
    with db.get_cursor() as (conn, cursor):
        cursor.execute(query, (new_quantity, product_id))
        return cursor.rowcount > 0


def increment_product_quantity(product_id: int, delta: int) -> bool:
    """
    Increase product quantity by a specified amount.

    Args:
        product_id: ID of the product
        delta: Amount to increase

    Returns:
        bool: True if update successful, False otherwise
    """
    if delta <= 0:
        raise ValueError("Delta must be positive")

    query = "UPDATE products SET quantity = quantity + %s WHERE id = %s"
    with db.get_cursor() as (conn, cursor):
        cursor.execute(query, (delta, product_id))
        return cursor.rowcount > 0


def decrement_product_quantity(product_id: int, delta: int) -> bool:
    """
    Decrease product quantity by a specified amount.
    Prevents quantity from going negative.

    Args:
        product_id: ID of the product
        delta: Amount to decrease

    Returns:
        bool: True if update successful, False otherwise

    Raises:
        ValueError: If resulting quantity would be negative
    """
    if delta <= 0:
        raise ValueError("Delta must be positive")

    # Check current quantity first
    product = get_product_by_id(product_id)
    if not product:
        raise ValueError("Product not found")

    if product['quantity'] < delta:
        raise ValueError(f"Insufficient stock. Available: {product['quantity']}, Requested: {delta}")

    query = "UPDATE products SET quantity = quantity - %s WHERE id = %s"
    with db.get_cursor() as (conn, cursor):
        cursor.execute(query, (delta, product_id))
        return cursor.rowcount > 0


def delete_product(product_id: int) -> bool:
    """
    Delete a product from the database.
    Also deletes associated stock movements (CASCADE).

    Args:
        product_id: ID of the product to delete

    Returns:
        bool: True if deletion successful, False otherwise
    """
    query = "DELETE FROM products WHERE id = %s"
    with db.get_cursor() as (conn, cursor):
        cursor.execute(query, (product_id,))
        return cursor.rowcount > 0


def get_product_by_id(product_id: int) -> Optional[Dict[str, Any]]:
    """
    Retrieve a product by its ID.

    Args:
        product_id: ID of the product

    Returns:
        Dict containing product data, or None if not found
    """
    query = "SELECT * FROM products WHERE id = %s"
    results = db.execute_query(query, (product_id,), fetch=True)
    return results[0] if results else None


def get_product_by_sku(sku: str) -> Optional[Dict[str, Any]]:
    """
    Retrieve a product by its SKU.

    Args:
        sku: Stock Keeping Unit

    Returns:
        Dict containing product data, or None if not found
    """
    query = "SELECT * FROM products WHERE sku = %s"
    results = db.execute_query(query, (sku,), fetch=True)
    return results[0] if results else None


def get_all_products() -> List[Dict[str, Any]]:
    """
    Retrieve all products from the database.

    Returns:
        List of dictionaries containing product data
    """
    query = "SELECT * FROM products ORDER BY name"
    return db.execute_query(query, fetch=True) or []


def get_products_below_reorder_level() -> List[Dict[str, Any]]:
    """
    Retrieve products with quantity at or below reorder level.

    Returns:
        List of dictionaries containing low-stock products
    """
    query = """
        SELECT * FROM products
        WHERE quantity <= reorder_level
        ORDER BY quantity ASC, name
    """
    return db.execute_query(query, fetch=True) or []


# ============================================================================
# STOCK MOVEMENT OPERATIONS
# ============================================================================

def create_stock_movement(product_id: int, change_type: str, quantity_change: int, note: str = "") -> int:
    """
    Record a stock movement (IN or OUT).

    Args:
        product_id: ID of the product
        change_type: 'IN' or 'OUT'
        quantity_change: Quantity changed
        note: Optional note about the movement

    Returns:
        int: ID of the created stock movement record

    Raises:
        ValueError: If change_type is invalid
    """
    if change_type not in ('IN', 'OUT'):
        raise ValueError("change_type must be 'IN' or 'OUT'")

    query = """
        INSERT INTO stock_movements (product_id, change_type, quantity_change, note)
        VALUES (%s, %s, %s, %s)
    """
    with db.get_cursor() as (conn, cursor):
        cursor.execute(query, (product_id, change_type, quantity_change, note))
        return cursor.lastrowid


def get_stock_movements_by_product(product_id: int, limit: int = 50) -> List[Dict[str, Any]]:
    """
    Retrieve stock movement history for a specific product.

    Args:
        product_id: ID of the product
        limit: Maximum number of records to retrieve (default: 50)

    Returns:
        List of dictionaries containing stock movement data
    """
    query = """
        SELECT * FROM stock_movements
        WHERE product_id = %s
        ORDER BY created_at DESC
        LIMIT %s
    """
    return db.execute_query(query, (product_id, limit), fetch=True) or []


def get_all_stock_movements(limit: int = 100) -> List[Dict[str, Any]]:
    """
    Retrieve recent stock movements across all products.

    Args:
        limit: Maximum number of records to retrieve (default: 100)

    Returns:
        List of dictionaries containing stock movement data
    """
    query = """
        SELECT sm.*, p.name as product_name, p.sku
        FROM stock_movements sm
        JOIN products p ON sm.product_id = p.id
        ORDER BY sm.created_at DESC
        LIMIT %s
    """
    return db.execute_query(query, (limit,), fetch=True) or []


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def get_total_inventory_value() -> Decimal:
    """
    Calculate the total value of all inventory.

    Returns:
        Decimal: Total inventory value
    """
    query = "SELECT SUM(quantity * unit_price) as total FROM products"
    results = db.execute_query(query, fetch=True)
    return results[0]['total'] if results and results[0]['total'] else Decimal('0.00')


def get_product_count() -> int:
    """
    Get the total number of products.

    Returns:
        int: Total product count
    """
    query = "SELECT COUNT(*) as count FROM products"
    results = db.execute_query(query, fetch=True)
    return results[0]['count'] if results else 0


def search_products(search_term: str) -> List[Dict[str, Any]]:
    """
    Search products by name or SKU.

    Args:
        search_term: Search string

    Returns:
        List of matching products
    """
    query = """
        SELECT * FROM products
        WHERE name LIKE %s OR sku LIKE %s
        ORDER BY name
    """
    pattern = f"%{search_term}%"
    return db.execute_query(query, (pattern, pattern), fetch=True) or []
