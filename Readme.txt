--- Create database (Backend) for MVC system ---
1. 
use recommendation_system;
 
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    email varchar(100) UNIQUE NOT NULL,
    password varchar(100) NOT NULL,
    role varchar(100) NOT NULL,
    status VARCHAR(20) DEFAULT 'active'
);

ALTER TABLE users ADD COLUMN name VARCHAR(100) DEFAULT '';

INSERT INTO users (email, password, role) VALUES 
('admin@example.com', 'admin123', 'Admin'),
('manager@example.com', 'manager123', 'Manager'),
('distributor@example.com', 'dist123', 'Distributor'),
('superdist@example.com', 'super123', 'Super Distributor'),
  ('retailer@example.com', 'reta123', 'Retailer'),
('customer@example.com', 'cust123', 'Customer');   

-- LOGS TABLE
CREATE TABLE logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user VARCHAR(100),
    action TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ROLE PERMISSIONS TABLE
CREATE TABLE roles_permissions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    role_name VARCHAR(50) UNIQUE,
    can_read BOOLEAN DEFAULT TRUE,
    can_write BOOLEAN DEFAULT FALSE,
    can_delete BOOLEAN DEFAULT FALSE
);

-- Seed permissions
INSERT INTO roles_permissions (role_name, can_read, can_write, can_delete) VALUES
('Admin', TRUE, TRUE, TRUE),
('Manager', TRUE, TRUE, TRUE),
('Distributor', TRUE, TRUE, FALSE),
('Super Distributor', TRUE, TRUE, FALSE),
('Retailer', TRUE, TRUE, FALSE),
('Customer', TRUE, FALSE, FALSE);
UPDATE roles_permissions SET can_write = TRUE WHERE role_name = 'Retailer';

SELECT * FROM recommendation_system.users WHERE email = 'customer@example.com';

use recommendation_system;
 
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    email varchar(100) UNIQUE NOT NULL,
    password varchar(100) NOT NULL,
    role varchar(100) NOT NULL,
    status VARCHAR(20) DEFAULT 'active'
);

ALTER TABLE users ADD COLUMN name VARCHAR(100) DEFAULT '';

INSERT INTO users (email, password, role) VALUES 
('admin@example.com', 'admin123', 'Admin'),
('manager@example.com', 'manager123', 'Manager'),
('distributor@example.com', 'dist123', 'Distributor'),
('superdist@example.com', 'super123', 'Super Distributor'),
  ('retailer@example.com', 'reta123', 'Retailer'),
('customer@example.com', 'cust123', 'Customer');   

-- LOGS TABLE
CREATE TABLE logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user VARCHAR(100),
    action TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ROLE PERMISSIONS TABLE
CREATE TABLE roles_permissions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    role_name VARCHAR(50) UNIQUE,
    can_read BOOLEAN DEFAULT TRUE,
    can_write BOOLEAN DEFAULT FALSE,
    can_delete BOOLEAN DEFAULT FALSE
);

-- Seed permissions
INSERT INTO roles_permissions (role_name, can_read, can_write, can_delete) VALUES
('Admin', TRUE, TRUE, TRUE),
('Manager', TRUE, TRUE, TRUE),
('Distributor', TRUE, TRUE, FALSE),
('Super Distributor', TRUE, TRUE, FALSE),
('Retailer', TRUE, TRUE, FALSE),
('Customer', TRUE, FALSE, FALSE);
UPDATE roles_permissions SET can_write = TRUE WHERE role_name = 'Retailer';

SELECT * FROM recommendation_system.users WHERE email = 'customer@example.com';

--- to change the the user status (active / Inactive)
UPDATE users
SET status = 'active'
WHERE email = 'example@gmail.com';

2. 
CREATE TABLE customers (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100),
  phone VARCHAR(20),
  pincode VARCHAR(10),
  city VARCHAR(50),
  state VARCHAR(50),
  address TEXT
);

CREATE TABLE orders (
  id INT AUTO_INCREMENT PRIMARY KEY,
  customer_id INT,
  total_amount DECIMAL(10, 2),
  payment_method VARCHAR(50),
  order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (customer_id) REFERENCES customers(id)
);

CREATE TABLE order_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  order_id INT,
  product_name VARCHAR(100),
  specs TEXT,
  price DECIMAL(10, 2),
  quantity INT,
  protection_fee DECIMAL(10, 2),
  FOREIGN KEY (order_id) REFERENCES orders(id)
);

CREATE TABLE manager_reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_type VARCHAR(50) NOT NULL,
    name VARCHAR(100) NOT NULL,
    region VARCHAR(50) NOT NULL,
    sales DECIMAL(10,2) DEFAULT 0,
    stock DECIMAL(10,2) DEFAULT 0,
    due DECIMAL(10,2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO manager_reports (user_type, name, region, sales, stock, due)
VALUES 
('Distributor', 'Rajesh Sharma', 'North', 150000.50, 50000.00, 20000.00),
('Retailer', 'Sunil Verma', 'East', 85000.75, 30000.50, 15000.25),
('Distributor', 'Anjali Patel', 'West', 120000.00, 40000.00, 10000.00),
('Retailer', 'Vikas Mehta', 'South', 95000.00, 35000.00, 12000.50),
('Distributor', 'Pooja Nair', 'Central', 175000.25, 60000.75, 25000.00),
('Distributor', 'Durvesh Choudhari', 'South', 195000.25, 75000.75, 30000.00);
--- delete columns command---
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;

3.
-- Customers Table
CREATE TABLE customers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    pincode VARCHAR(10) NOT NULL,
    city VARCHAR(50) NOT NULL,
    state VARCHAR(50) NOT NULL,
    address TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Orders Table
CREATE TABLE orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    payment_method VARCHAR(50) NOT NULL,
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'pending',
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);

-- Order Items Table
CREATE TABLE order_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_name VARCHAR(100) NOT NULL,
    specs TEXT,
    price DECIMAL(10,2) NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    protection_fee DECIMAL(10,2) DEFAULT 0,
    image_url VARCHAR(255),
    FOREIGN KEY (order_id) REFERENCES orders(id)
);

-- Additional indexes for better performance
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_order_items_order ON order_items(order_id);

--- ALTER TABLE orders ---
ADD gst_amount DECIMAL(10,2) DEFAULT 0;

4. 
CREATE TABLE retailer_reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    region VARCHAR(50),
    sales DECIMAL(10,2),
    inventory DECIMAL(10,2),
    due DECIMAL(10,2)
);

CREATE TABLE customers_retailer (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    status VARCHAR(20),
    region VARCHAR(50)
);

INSERT INTO retailer_reports (name, region, sales, inventory, due) VALUES
('Retailer A', 'North', 120000.50, 50000.00, 15000.00),
('Retailer B', 'South', 95000.00, 40000.00, 12000.00),
('Retailer C', 'East', 78000.75, 30000.00, 8000.00),
('Retailer D', 'West', 110000.00, 60000.00, 20000.00),
('Retailer E', 'Central', 50000.00, 25000.00, 5000.00);

INSERT INTO customers_retailer (name, status, region) VALUES
('Customer 1', 'Active', 'North'),
('Customer 2', 'Inactive', 'South'),
('Customer 3', 'Active', 'North'),
('Customer 4', 'Active', 'East'),
('Customer 5', 'Inactive', 'West'),
('Customer 6', 'Active', 'Central'),
('Customer 7', 'Active', 'South'),
('Customer 8', 'Inactive', 'North'),
('Customer 9', 'Active', 'West'),
('Customer 10', 'Active', 'East'),
('Customer 11', 'Inactive', 'Central');

5. 
CREATE TABLE retailers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255),
    sale FLOAT,
    profit FLOAT,
    revenue FLOAT,
    status VARCHAR(50),
    region VARCHAR(100),
	inventory DECIMAL(12,2) DEFAULT 0,
	due DECIMAL(12,2) DEFAULT 0,
	date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO retailers (name, sale, profit, revenue, status, region, inventory, due)
VALUES
('ABC Traders', 12000.50, 3200.75, 15200.25, 'Active', 'North', 5000.00, 1000.00),
('Global Mart', 8500.00, 2100.25, 10600.25, 'Active', 'South', 3200.00, 500.00),
('Retail Hub', 6400.75, 1800.50, 8201.25, 'Inactive', 'East', 2100.00, 750.00),
('Super Bazaar', 15000.00, 4500.00, 19500.00, 'Active', 'West', 8000.00, 0.00),
('City Stores', 7200.25, 1750.10, 8950.35, 'Pending', 'North', 2900.00, 1200.00),
('Metro Retail', 9600.00, 2500.00, 12100.00, 'Active', 'South', 3400.00, 600.00),
('QuickMart', 5300.00, 1300.00, 6600.00, 'Inactive', 'East', 1500.00, 900.00),
('Prime Sales', 11100.50, 3100.75, 14201.25, 'Active', 'West', 4700.00, 300.00),
('SmartBuy', 8800.00, 2000.00, 10800.00, 'Pending', 'North', 2500.00, 1000.00),
('Budget Mart', 4900.00, 1100.00, 6000.00, 'Active', 'South', 1800.00, 450.00);


-- Insert with custom date
INSERT INTO retailers (name, sale, profit, revenue, status, region, date_created)
VALUES ('Retailer E', 18000.00, 4000.00, 22000.00, 'active', 'North', '2025-08-01 10:30:00');

ALTER TABLE retailers ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP;

6.
use recommendation_system;
-- Table for distributors
CREATE TABLE distributors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    region VARCHAR(100) NOT NULL,
    sales DECIMAL(12,2) DEFAULT 0.00,
    stock DECIMAL(12,2) DEFAULT 0.00,
    due DECIMAL(12,2) DEFAULT 0.00,
    role VARCHAR(50) DEFAULT 'Distributor',
    status ENUM('active','blocked') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert sample data
INSERT INTO distributors (name, region, sales, stock, due, role) VALUES
('Amit Sharma', 'North', 120000, 80000, 10000, 'Distributor'),
('Ravi Kumar', 'South', 95000, 60000, 15000, 'Distributor'),
('Sneha Patel', 'East', 70000, 50000, 8000, 'Distributor'),
('Suraj Sharma', 'West', 120000, 80000, 10000, 'Distributor'),
('Ravindra Kumar', 'North', 95000, 60000, 15000, 'Distributor'),
('Shantanu Patel', 'West', 70000, 50000, 8000, 'Distributor');

7.
-- Table for Users / Reports
CREATE TABLE users_reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_type ENUM('Super Distributor','Distributor','Retailer') NOT NULL,
    name VARCHAR(100) NOT NULL,
    region ENUM('North','South','East','West') NOT NULL,
    sales DECIMAL(12,2) DEFAULT 0,
    stock DECIMAL(12,2) DEFAULT 0,
    due DECIMAL(12,2) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Dummy Data
INSERT INTO users_reports (user_type, name, region, sales, stock, due) VALUES
('Distributor', 'Saurabh', 'North', 200000, 90000, 10000),
('Retailer', 'Sushant', 'South', 80000, 40000, 6000),
('Super Distributor', 'Shashank', 'East', 100000, 50000, 5000),
('Distributor', 'Durvesh', 'West', 180000, 80000, 12000),
('Retailer', 'Tejas', 'East', 75000, 35000, 4000);

8.



--- Python Dependencies download in REC SYSTEM if myenv file is not available ---
--- Run the below code in commands in command prompt at the location of REC SYSTEM --- 
python -m venv myenv
myenv\Scripts\activate
pip install flask mysql-connector-python or pip install -r requirements.txt