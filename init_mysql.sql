-- MySQL 5.7 Database Initialization Script
-- E-commerce API Database Setup

-- Create database if not exists
CREATE DATABASE IF NOT EXISTS ecommerce CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Use the database
USE ecommerce;

-- Create user (optional, for non-root access)
-- CREATE USER IF NOT EXISTS 'ecommerce_user'@'%' IDENTIFIED BY 'ecommerce_pass';
-- GRANT ALL PRIVILEGES ON ecommerce.* TO 'ecommerce_user'@'%';
-- FLUSH PRIVILEGES;

-- Tables will be created automatically by SQLAlchemy on first run
-- This script is mainly for manual database setup if needed
