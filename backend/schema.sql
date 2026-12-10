-- Employee Management System — MySQL schema
-- Run this once against your database before starting the Flask app:
--   mysql -h <host> -P <port> -u <user> -p < schema.sql
-- or paste it into a MySQL client / VS Code's MySQL extension.

CREATE DATABASE IF NOT EXISTS ems;
USE ems;

CREATE TABLE IF NOT EXISTS employees (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    name           VARCHAR(120) NOT NULL,
    department     VARCHAR(80)  NOT NULL,
    salary         DECIMAL(12, 2) NOT NULL DEFAULT 0,
    manager_id     INT NULL,
    training_cost  INT NOT NULL DEFAULT 1000,
    benefit        DECIMAL(6, 2) NOT NULL DEFAULT 5,
    FOREIGN KEY (manager_id) REFERENCES employees(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS users (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    name           VARCHAR(120) NOT NULL,
    email          VARCHAR(190) NOT NULL UNIQUE,
    password_hash  VARCHAR(255) NOT NULL,
    token          VARCHAR(64) NULL,
    role           VARCHAR(20) NOT NULL DEFAULT 'employee',
    created_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS audit_log (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    user_id        INT NULL,
    user_name      VARCHAR(120) NULL,
    user_email     VARCHAR(190) NULL,
    action         VARCHAR(60) NOT NULL,
    details        VARCHAR(500) NULL,
    created_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS undo_history (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    payload        TEXT NOT NULL,
    created_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS onboarding_queue (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    payload        TEXT NOT NULL,
    created_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);