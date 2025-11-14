"""
Business Logic Layer (Service)
-------------------------------
Contains validation and business rules for inventory operations.
Wraps model functions with additional logic and error handling.
"""

from typing import Optional, List, Dict, Any, Tuple
import models


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


# ============================================================================
# VALIDATION FUNCTIONS
# ============================================================================

def validate_product_data(name: str, sku: str, quantity: int, reorder_level: int, unit_price: float) -> None:
    """
    Validate product data before creating or updating.

    Args:
        name: Product name
        sku: Stock Keeping Unit
        quantity: Product quantity
        reorder_level: Reorder level
        unit_price: Unit price

    Raises:
        ValidationError: If validation fails
    """
    if not name or not name.strip():
        raise ValidationError("Product name cannot be empty")

    if len(name) > 255:
        raise ValidationError("Product name cannot exceed 255 characters")

    if not sku or not sku.strip():
        raise ValidationError("SKU cannot be empty")

    if len(sku) > 100:
        raise ValidationError("SKU cannot exceed 100 characters")

    if quantity < 0:
        raise ValidationError("Quantity cannot be negative")

    if reorder_level < 0:
        raise ValidationError("Reorder level cannot be negative")

    if unit_price < 0:
        raise ValidationError("Unit price cannot be negative")


def validate_quantity_change(delta: int) -> None:
    """
    Validate quantity change value.

    Args:
        delta: Quantity change amount

    Raises:
        ValidationError: If validation fails
    """
    if delta <= 0:
        raise ValidationError("Quantity change must be greater than zero")

    if delta > 1000000:
        raise ValidationError("Quantity change is unreasonably large")


# ============================================================================
# PRODUCT SERVICES
# ============================================================================

def add_new_product(name: str, sku: str, quantity: int, reorder_level: int, unit_price: float) -> Tuple[bool, str, Optional[int]]:
    """
    Add a new product with validation and stock movement logging.

    Args:
        name: Product name
        sku: Stock Keeping Unit
        quantity: Initial quantity
        reorder_level: Reorder level
        unit_price: Unit price

    Returns:
        Tuple of (success: bool, message: str, product_id: Optional[int])
    """
    try:
        # Validate input
        validate_product_data(name, sku, quantity, reorder_level, unit_price)

        # Check for duplicate SKU
        existing = models.get_product_by_sku(sku)
        if existing:
            return False, f"SKU '{sku}' already exists", None

        # Create product
        product_id = models.create_product(name, sku, quantity, reorder_level, unit_price)

        # Log initial stock if quantity > 0
        if quantity > 0:
            models.create_stock_movement(
                product_id=product_id,
                change_type='IN',
                quantity_change=quantity,
                note='Initial stock'
            )

        return True, f"Product '{name}' added successfully", product_id

    except ValidationError as e:
        return False, str(e), None
    except Exception as e:
        return False, f"Failed to add product: {str(e)}", None


def edit_product(product_id: int, name: str, sku: str, reorder_level: int, unit_price: float) -> Tuple[bool, str]:
    """
    Edit an existing product with validation.

    Args:
        product_id: ID of the product to edit
        name: New product name
        sku: New SKU
        reorder_level: New reorder level
        unit_price: New unit price

    Returns:
        Tuple of (success: bool, message: str)
    """
    try:
        # Validate input (use 0 for quantity as we're not updating it)
        validate_product_data(name, sku, 0, reorder_level, unit_price)

        # Check if product exists
        existing = models.get_product_by_id(product_id)
        if not existing:
            return False, "Product not found"

        # Check for duplicate SKU (excluding current product)
        sku_check = models.get_product_by_sku(sku)
        if sku_check and sku_check['id'] != product_id:
            return False, f"SKU '{sku}' already exists for another product"

        # Update product
        success = models.update_product(product_id, name, sku, reorder_level, unit_price)

        if success:
            return True, f"Product '{name}' updated successfully"
        else:
            return False, "Failed to update product"

    except ValidationError as e:
        return False, str(e)
    except Exception as e:
        return False, f"Failed to edit product: {str(e)}"


def delete_product_by_id(product_id: int) -> Tuple[bool, str]:
    """
    Delete a product after validation.

    Args:
        product_id: ID of the product to delete

    Returns:
        Tuple of (success: bool, message: str)
    """
    try:
        # Check if product exists
        product = models.get_product_by_id(product_id)
        if not product:
            return False, "Product not found"

        product_name = product['name']

        # Delete product
        success = models.delete_product(product_id)

        if success:
            return True, f"Product '{product_name}' deleted successfully"
        else:
            return False, "Failed to delete product"

    except Exception as e:
        return False, f"Failed to delete product: {str(e)}"


def adjust_stock(product_id: int, delta: int, direction: str, note: str = "") -> Tuple[bool, str]:
    """
    Adjust product stock (increase or decrease) with validation and logging.

    Args:
        product_id: ID of the product
        delta: Amount to adjust (must be positive)
        direction: 'IN' (increase) or 'OUT' (decrease)
        note: Optional note about the adjustment

    Returns:
        Tuple of (success: bool, message: str)
    """
    try:
        # Validate direction
        if direction not in ('IN', 'OUT'):
            return False, "Direction must be 'IN' or 'OUT'"

        # Validate delta
        validate_quantity_change(delta)

        # Check if product exists
        product = models.get_product_by_id(product_id)
        if not product:
            return False, "Product not found"

        # Adjust quantity
        if direction == 'IN':
            success = models.increment_product_quantity(product_id, delta)
            action = "increased"
        else:  # OUT
            success = models.decrement_product_quantity(product_id, delta)
            action = "decreased"

        if not success:
            return False, f"Failed to {action} stock"

        # Log stock movement
        models.create_stock_movement(
            product_id=product_id,
            change_type=direction,
            quantity_change=delta,
            note=note or f"Stock {action}"
        )

        # Get updated product info
        updated = models.get_product_by_id(product_id)
        new_quantity = updated['quantity'] if updated else 0

        # Check if below reorder level
        warning = ""
        if updated and updated['quantity'] <= updated['reorder_level']:
            warning = f"\n⚠ Warning: Stock is at or below reorder level ({updated['reorder_level']})"

        return True, f"Stock {action} by {delta}. New quantity: {new_quantity}{warning}"

    except ValidationError as e:
        return False, str(e)
    except ValueError as e:
        return False, str(e)
    except Exception as e:
        return False, f"Failed to adjust stock: {str(e)}"


# ============================================================================
# QUERY SERVICES
# ============================================================================

def list_all_products() -> List[Dict[str, Any]]:
    """
    Retrieve all products.

    Returns:
        List of all products
    """
    try:
        return models.get_all_products()
    except Exception as e:
        print(f"Error listing products: {e}")
        return []


def list_low_stock_products() -> List[Dict[str, Any]]:
    """
    Retrieve products with stock at or below reorder level.

    Returns:
        List of low-stock products
    """
    try:
        return models.get_products_below_reorder_level()
    except Exception as e:
        print(f"Error listing low-stock products: {e}")
        return []


def get_product_info(product_id: int) -> Optional[Dict[str, Any]]:
    """
    Get detailed product information.

    Args:
        product_id: ID of the product

    Returns:
        Product data or None
    """
    try:
        return models.get_product_by_id(product_id)
    except Exception as e:
        print(f"Error getting product info: {e}")
        return None


def search_products_by_term(search_term: str) -> List[Dict[str, Any]]:
    """
    Search for products by name or SKU.

    Args:
        search_term: Search string

    Returns:
        List of matching products
    """
    try:
        if not search_term or not search_term.strip():
            return []
        return models.search_products(search_term.strip())
    except Exception as e:
        print(f"Error searching products: {e}")
        return []


def get_inventory_summary() -> Dict[str, Any]:
    """
    Get inventory summary statistics.

    Returns:
        Dictionary containing inventory statistics
    """
    try:
        total_products = models.get_product_count()
        total_value = models.get_total_inventory_value()
        low_stock_count = len(models.get_products_below_reorder_level())

        return {
            'total_products': total_products,
            'total_value': float(total_value),
            'low_stock_count': low_stock_count
        }
    except Exception as e:
        print(f"Error getting inventory summary: {e}")
        return {
            'total_products': 0,
            'total_value': 0.0,
            'low_stock_count': 0
        }


def get_stock_history(product_id: int, limit: int = 50) -> List[Dict[str, Any]]:
    """
    Get stock movement history for a product.

    Args:
        product_id: ID of the product
        limit: Maximum number of records

    Returns:
        List of stock movements
    """
    try:
        return models.get_stock_movements_by_product(product_id, limit)
    except Exception as e:
        print(f"Error getting stock history: {e}")
        return []
