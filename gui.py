"""
Tkinter GUI Module
------------------
Main graphical user interface for the Inventory Management System.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import Optional
import config
import service


class InventoryApp:
    """Main application class for Inventory Management GUI."""

    def __init__(self, root):
        """
        Initialize the Inventory Management application.

        Args:
            root: Tkinter root window
        """
        self.root = root
        self.root.title(config.APP_TITLE)
        self.root.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")

        # Configure style
        self.style = ttk.Style()
        self.style.theme_use('clam')

        # Create main UI
        self.create_menu()
        self.create_toolbar()
        self.create_product_table()
        self.create_status_bar()

        # Load initial data
        self.refresh_table()

    def create_menu(self):
        """Create the application menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Refresh", command=self.refresh_table)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)

        # Products menu
        products_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Products", menu=products_menu)
        products_menu.add_command(label="Add Product", command=self.add_product_dialog)
        products_menu.add_command(label="Edit Product", command=self.edit_product_dialog)
        products_menu.add_command(label="Delete Product", command=self.delete_product)
        products_menu.add_separator()
        products_menu.add_command(label="Search Products", command=self.search_dialog)

        # Stock menu
        stock_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Stock", menu=stock_menu)
        stock_menu.add_command(label="Increase Stock", command=self.increase_stock)
        stock_menu.add_command(label="Decrease Stock", command=self.decrease_stock)
        stock_menu.add_separator()
        stock_menu.add_command(label="Show Low Stock", command=self.show_low_stock)

        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self.show_about)

    def create_toolbar(self):
        """Create the toolbar with action buttons."""
        toolbar = ttk.Frame(self.root, padding="5")
        toolbar.pack(side=tk.TOP, fill=tk.X)

        # Buttons
        ttk.Button(toolbar, text="Add Product", command=self.add_product_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Edit Product", command=self.edit_product_dialog).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Delete Product", command=self.delete_product).pack(side=tk.LEFT, padx=2)

        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)

        ttk.Button(toolbar, text="Stock In", command=self.increase_stock).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Stock Out", command=self.decrease_stock).pack(side=tk.LEFT, padx=2)

        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)

        ttk.Button(toolbar, text="Low Stock", command=self.show_low_stock).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Refresh", command=self.refresh_table).pack(side=tk.LEFT, padx=2)

        # Search box
        ttk.Label(toolbar, text="Search:").pack(side=tk.LEFT, padx=(20, 5))
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(toolbar, textvariable=self.search_var, width=20)
        search_entry.pack(side=tk.LEFT, padx=2)
        search_entry.bind('<Return>', lambda e: self.perform_search())
        ttk.Button(toolbar, text="Go", command=self.perform_search).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="Clear", command=self.clear_search).pack(side=tk.LEFT, padx=2)

    def create_product_table(self):
        """Create the product table view."""
        # Frame for table
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Scrollbars
        vsb = ttk.Scrollbar(table_frame, orient="vertical")
        hsb = ttk.Scrollbar(table_frame, orient="horizontal")

        # Treeview (table)
        self.tree = ttk.Treeview(
            table_frame,
            columns=config.TABLE_COLUMNS,
            show='headings',
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set
        )

        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)

        # Column configuration
        column_widths = {
            'ID': 50,
            'Name': 250,
            'SKU': 120,
            'Quantity': 100,
            'Reorder Level': 120,
            'Unit Price': 100
        }

        for col in config.TABLE_COLUMNS:
            self.tree.heading(col, text=col, command=lambda c=col: self.sort_by_column(c))
            self.tree.column(col, width=column_widths.get(col, 100), anchor='center' if col in ['ID', 'Quantity', 'Reorder Level', 'Unit Price'] else 'w')

        # Pack elements
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
        self.tree.pack(fill=tk.BOTH, expand=True)

        # Bind double-click to edit
        self.tree.bind('<Double-1>', lambda e: self.edit_product_dialog())

        # Tag for low stock items
        self.tree.tag_configure('low_stock', background='#ffcccc')

    def create_status_bar(self):
        """Create the status bar at the bottom."""
        self.status_bar = ttk.Label(self.root, text="Ready", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def update_status(self, message: str):
        """Update status bar message."""
        self.status_bar.config(text=message)

    def refresh_table(self, products=None):
        """
        Refresh the product table with current data.

        Args:
            products: Optional list of products to display. If None, loads all products.
        """
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Load products
        if products is None:
            products = service.list_all_products()

        # Insert products
        for product in products:
            values = (
                product['id'],
                product['name'],
                product['sku'],
                product['quantity'],
                product['reorder_level'],
                f"${product['unit_price']:.2f}"
            )

            # Highlight low stock items
            if product['quantity'] <= product['reorder_level']:
                self.tree.insert('', tk.END, values=values, tags=('low_stock',))
            else:
                self.tree.insert('', tk.END, values=values)

        # Update status
        summary = service.get_inventory_summary()
        status = f"Total Products: {summary['total_products']} | "
        status += f"Total Value: ${summary['total_value']:.2f} | "
        status += f"Low Stock Items: {summary['low_stock_count']}"
        self.update_status(status)

    def get_selected_product_id(self) -> Optional[int]:
        """Get the ID of the currently selected product."""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a product first.")
            return None

        item = self.tree.item(selection[0])
        return int(item['values'][0])

    def sort_by_column(self, col: str):
        """Sort table by column."""
        # This is a simplified sort - you could enhance it further
        data = [(self.tree.set(item, col), item) for item in self.tree.get_children('')]

        # Try numeric sort, fall back to string sort
        try:
            data.sort(key=lambda t: float(t[0].replace('$', '')))
        except ValueError:
            data.sort()

        for index, (val, item) in enumerate(data):
            self.tree.move(item, '', index)

    # ========================================================================
    # PRODUCT CRUD OPERATIONS
    # ========================================================================

    def add_product_dialog(self):
        """Show dialog to add a new product."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Add New Product")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()

        # Form fields
        ttk.Label(dialog, text="Product Name:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        name_entry = ttk.Entry(dialog, width=30)
        name_entry.grid(row=0, column=1, padx=10, pady=5)

        ttk.Label(dialog, text="SKU:").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        sku_entry = ttk.Entry(dialog, width=30)
        sku_entry.grid(row=1, column=1, padx=10, pady=5)

        ttk.Label(dialog, text="Quantity:").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        quantity_entry = ttk.Entry(dialog, width=30)
        quantity_entry.insert(0, "0")
        quantity_entry.grid(row=2, column=1, padx=10, pady=5)

        ttk.Label(dialog, text="Reorder Level:").grid(row=3, column=0, sticky=tk.W, padx=10, pady=5)
        reorder_entry = ttk.Entry(dialog, width=30)
        reorder_entry.insert(0, "0")
        reorder_entry.grid(row=3, column=1, padx=10, pady=5)

        ttk.Label(dialog, text="Unit Price ($):").grid(row=4, column=0, sticky=tk.W, padx=10, pady=5)
        price_entry = ttk.Entry(dialog, width=30)
        price_entry.insert(0, "0.00")
        price_entry.grid(row=4, column=1, padx=10, pady=5)

        def save_product():
            try:
                name = name_entry.get().strip()
                sku = sku_entry.get().strip()
                quantity = int(quantity_entry.get())
                reorder_level = int(reorder_entry.get())
                unit_price = float(price_entry.get())

                success, message, product_id = service.add_new_product(name, sku, quantity, reorder_level, unit_price)

                if success:
                    messagebox.showinfo("Success", message)
                    dialog.destroy()
                    self.refresh_table()
                else:
                    messagebox.showerror("Error", message)

            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter valid numeric values for quantity, reorder level, and price.")

        # Buttons
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=5, column=0, columnspan=2, pady=20)

        ttk.Button(button_frame, text="Save", command=save_product).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)

        name_entry.focus()

    def edit_product_dialog(self):
        """Show dialog to edit selected product."""
        product_id = self.get_selected_product_id()
        if not product_id:
            return

        # Get product data
        product = service.get_product_info(product_id)
        if not product:
            messagebox.showerror("Error", "Product not found.")
            return

        # Create dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Product")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()

        # Form fields with current values
        ttk.Label(dialog, text="Product Name:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        name_entry = ttk.Entry(dialog, width=30)
        name_entry.insert(0, product['name'])
        name_entry.grid(row=0, column=1, padx=10, pady=5)

        ttk.Label(dialog, text="SKU:").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        sku_entry = ttk.Entry(dialog, width=30)
        sku_entry.insert(0, product['sku'])
        sku_entry.grid(row=1, column=1, padx=10, pady=5)

        ttk.Label(dialog, text="Current Quantity:").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        ttk.Label(dialog, text=str(product['quantity']), font=('TkDefaultFont', 9, 'bold')).grid(row=2, column=1, sticky=tk.W, padx=10, pady=5)

        ttk.Label(dialog, text="Reorder Level:").grid(row=3, column=0, sticky=tk.W, padx=10, pady=5)
        reorder_entry = ttk.Entry(dialog, width=30)
        reorder_entry.insert(0, str(product['reorder_level']))
        reorder_entry.grid(row=3, column=1, padx=10, pady=5)

        ttk.Label(dialog, text="Unit Price ($):").grid(row=4, column=0, sticky=tk.W, padx=10, pady=5)
        price_entry = ttk.Entry(dialog, width=30)
        price_entry.insert(0, str(product['unit_price']))
        price_entry.grid(row=4, column=1, padx=10, pady=5)

        ttk.Label(dialog, text="(Use Stock In/Out to adjust quantity)", font=('TkDefaultFont', 8, 'italic')).grid(row=5, column=0, columnspan=2, pady=5)

        def save_changes():
            try:
                name = name_entry.get().strip()
                sku = sku_entry.get().strip()
                reorder_level = int(reorder_entry.get())
                unit_price = float(price_entry.get())

                success, message = service.edit_product(product_id, name, sku, reorder_level, unit_price)

                if success:
                    messagebox.showinfo("Success", message)
                    dialog.destroy()
                    self.refresh_table()
                else:
                    messagebox.showerror("Error", message)

            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter valid numeric values.")

        # Buttons
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)

        ttk.Button(button_frame, text="Save", command=save_changes).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side=tk.LEFT, padx=5)

        name_entry.focus()

    def delete_product(self):
        """Delete the selected product."""
        product_id = self.get_selected_product_id()
        if not product_id:
            return

        # Get product info for confirmation
        product = service.get_product_info(product_id)
        if not product:
            messagebox.showerror("Error", "Product not found.")
            return

        # Confirm deletion
        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete:\n\n{product['name']} (SKU: {product['sku']})\n\nThis action cannot be undone."
        )

        if confirm:
            success, message = service.delete_product_by_id(product_id)

            if success:
                messagebox.showinfo("Success", message)
                self.refresh_table()
            else:
                messagebox.showerror("Error", message)

    # ========================================================================
    # STOCK OPERATIONS
    # ========================================================================

    def increase_stock(self):
        """Increase stock for selected product."""
        product_id = self.get_selected_product_id()
        if not product_id:
            return

        product = service.get_product_info(product_id)
        if not product:
            messagebox.showerror("Error", "Product not found.")
            return

        # Prompt for quantity
        quantity = simpledialog.askinteger(
            "Increase Stock",
            f"Product: {product['name']}\nCurrent Quantity: {product['quantity']}\n\nEnter quantity to add:",
            minvalue=1,
            maxvalue=1000000
        )

        if quantity:
            success, message = service.adjust_stock(product_id, quantity, 'IN', "Manual stock increase")

            if success:
                messagebox.showinfo("Success", message)
                self.refresh_table()
            else:
                messagebox.showerror("Error", message)

    def decrease_stock(self):
        """Decrease stock for selected product."""
        product_id = self.get_selected_product_id()
        if not product_id:
            return

        product = service.get_product_info(product_id)
        if not product:
            messagebox.showerror("Error", "Product not found.")
            return

        # Prompt for quantity
        quantity = simpledialog.askinteger(
            "Decrease Stock",
            f"Product: {product['name']}\nCurrent Quantity: {product['quantity']}\n\nEnter quantity to remove:",
            minvalue=1,
            maxvalue=product['quantity']
        )

        if quantity:
            success, message = service.adjust_stock(product_id, quantity, 'OUT', "Manual stock decrease")

            if success:
                messagebox.showinfo("Success", message)
                self.refresh_table()
            else:
                messagebox.showerror("Error", message)

    def show_low_stock(self):
        """Display products with low stock."""
        low_stock_products = service.list_low_stock_products()

        if not low_stock_products:
            messagebox.showinfo("Low Stock", "No products are currently below reorder level.")
            return

        # Create window
        dialog = tk.Toplevel(self.root)
        dialog.title("Low Stock Products")
        dialog.geometry("800x400")
        dialog.transient(self.root)

        ttk.Label(dialog, text="Products at or below reorder level:", font=('TkDefaultFont', 10, 'bold')).pack(pady=10)

        # Create table
        frame = ttk.Frame(dialog)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        vsb = ttk.Scrollbar(frame, orient="vertical")
        tree = ttk.Treeview(
            frame,
            columns=('Name', 'SKU', 'Quantity', 'Reorder Level', 'Unit Price'),
            show='headings',
            yscrollcommand=vsb.set
        )

        vsb.config(command=tree.yview)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        for col in ('Name', 'SKU', 'Quantity', 'Reorder Level', 'Unit Price'):
            tree.heading(col, text=col)
            tree.column(col, width=150)

        for product in low_stock_products:
            tree.insert('', tk.END, values=(
                product['name'],
                product['sku'],
                product['quantity'],
                product['reorder_level'],
                f"${product['unit_price']:.2f}"
            ))

        tree.pack(fill=tk.BOTH, expand=True)

        ttk.Button(dialog, text="Close", command=dialog.destroy).pack(pady=10)

    # ========================================================================
    # SEARCH OPERATIONS
    # ========================================================================

    def perform_search(self):
        """Search for products based on search term."""
        search_term = self.search_var.get().strip()

        if not search_term:
            self.refresh_table()
            return

        products = service.search_products_by_term(search_term)

        if products:
            self.refresh_table(products)
            self.update_status(f"Found {len(products)} product(s) matching '{search_term}'")
        else:
            self.refresh_table([])
            self.update_status(f"No products found matching '{search_term}'")

    def clear_search(self):
        """Clear search and show all products."""
        self.search_var.set("")
        self.refresh_table()

    def search_dialog(self):
        """Show search dialog."""
        search_term = simpledialog.askstring("Search Products", "Enter product name or SKU:")

        if search_term:
            self.search_var.set(search_term)
            self.perform_search()

    # ========================================================================
    # UTILITY METHODS
    # ========================================================================

    def show_about(self):
        """Show about dialog."""
        about_text = f"""{config.APP_TITLE}
Version {config.APP_VERSION}

A desktop inventory management application
built with Python, Tkinter, and MySQL.

Features:
• Add, edit, and delete products
• Track stock levels
• Low stock alerts
• Stock movement history
• Search functionality
"""
        messagebox.showinfo("About", about_text)


def run_app():
    """Initialize and run the Tkinter application."""
    # Test database connection first
    try:
        import db
        if not db.test_connection():
            print("\n" + "="*60)
            print("DATABASE CONNECTION FAILED")
            print("="*60)
            print("\nPlease ensure:")
            print("1. MySQL server is running")
            print("2. Database 'inventory_db' exists (run schema.sql)")
            print("3. Credentials in config.py are correct")
            print("\n" + "="*60)
            return
    except Exception as e:
        print(f"\nFailed to connect to database: {e}")
        print("\nPlease check your database configuration in config.py")
        return

    # Create and run app
    root = tk.Tk()
    app = InventoryApp(root)
    root.mainloop()


if __name__ == "__main__":
    run_app()
