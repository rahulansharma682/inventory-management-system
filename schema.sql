-- Inventory Management System Database Schema
-- This script creates the database and tables needed for the application

-- Create database
CREATE DATABASE IF NOT EXISTS inventory_db;
USE inventory_db;

-- Drop tables if they exist (for clean setup)
DROP TABLE IF EXISTS stock_movements;
DROP TABLE IF EXISTS products;

-- Products table
CREATE TABLE products (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    sku VARCHAR(100) NOT NULL UNIQUE,
    quantity INT NOT NULL DEFAULT 0,
    reorder_level INT NOT NULL DEFAULT 0,
    unit_price DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_sku (sku),
    INDEX idx_quantity (quantity),
    CONSTRAINT chk_quantity CHECK (quantity >= 0),
    CONSTRAINT chk_reorder_level CHECK (reorder_level >= 0),
    CONSTRAINT chk_unit_price CHECK (unit_price >= 0)
);

-- Stock movements table (tracks all inventory changes)
CREATE TABLE stock_movements (
    id INT PRIMARY KEY AUTO_INCREMENT,
    product_id INT NOT NULL,
    change_type ENUM('IN', 'OUT') NOT NULL,
    quantity_change INT NOT NULL,
    note VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    INDEX idx_product_id (product_id),
    INDEX idx_created_at (created_at)
);

-- Insert some sample data for testing
INSERT INTO products (name, sku, quantity, reorder_level, unit_price) VALUES
    ('Laptop Dell XPS 13', 'LPT-001', 15, 5, 1299.99),
    ('Wireless Mouse', 'MSE-001', 50, 10, 29.99),
    ('USB-C Cable', 'CBL-001', 100, 20, 9.99),
    ('Monitor 27" 4K', 'MON-001', 8, 3, 449.99),
    ('Keyboard Mechanical', 'KBD-001', 25, 5, 89.99);

-- Verify the setup
SELECT 'Database setup complete!' AS status;
SELECT COUNT(*) AS product_count FROM products;
