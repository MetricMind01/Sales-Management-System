CREATE DATABASE sales_management;
USE sales_management;

##1. Create branches table
CREATE TABLE branches (
    branch_id INT PRIMARY KEY AUTO_INCREMENT,
    branch_name VARCHAR(100),
    branch_admin_name VARCHAR(100)
);

##2. Create users table
CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100),
    password VARCHAR(255),
    branch_id INT,
    role ENUM('Super Admin', 'Admin'),
    email VARCHAR(255) UNIQUE,
    FOREIGN KEY (branch_id) REFERENCES branches(branch_id)
);

##4. Create customer_sales table
CREATE TABLE customer_sales (
    sale_id INT PRIMARY KEY AUTO_INCREMENT,
    branch_id INT,
    date DATE,
    name VARCHAR(100),
    mobile_number VARCHAR(15) UNIQUE,
    product_name VARCHAR(30),
    gross_sales DECIMAL(12,2),
    received_amount DECIMAL(12,2) DEFAULT 0.00,
    -- pending_amount is automatically calculated 
    pending_amount DECIMAL(12,2) GENERATED ALWAYS AS (gross_sales - received_amount) STORED,
    status ENUM('Open', 'Close'),
    FOREIGN KEY (branch_id) REFERENCES branches(branch_id)
);

## 5. Create payment_splits table
CREATE TABLE payment_splits (
    payment_id INT PRIMARY KEY AUTO_INCREMENT,
    sale_id INT,
    payment_date DATE,
    amount_paid DECIMAL(12,2),
    payment_method VARCHAR(50),
    FOREIGN KEY (sale_id) REFERENCES customer_sales(sale_id)
);


## TRIGGER###
DELIMITER //
CREATE TRIGGER after_payment_insert
AFTER INSERT ON payment_splits
FOR EACH ROW
BEGIN
    UPDATE customer_sales
    SET received_amount = (
        SELECT SUM(amount_paid)
        FROM payment_splits
        WHERE sale_id = NEW.sale_id
    )
    WHERE sale_id = NEW.sale_id;
END //
DELIMITER ;

INSERT INTO users (username, password, role, email) 
VALUES ('superadmin', 'super123', 'Super Admin', 'superadmin@company.com');

USE sales_management;

select * from users;
select * from branches;
select * from customer_sales;