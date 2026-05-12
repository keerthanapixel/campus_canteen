# Canteen Food Management System (Oracle DB)

This is a full-stack DBMS mini-project built with Flask, Oracle Database (via `oracledb`), and Bootstrap 5. It uses pure raw SQL to manage all database interactions.

## Prerequisites
- Python 3.8+
- Oracle Database (e.g., Oracle 21c Express Edition / XE)

## Setup Instructions

### 1. Database Setup
1. Log into your Oracle Database using SQL*Plus or SQL Developer as an admin user (or a user with permissions to create tables, triggers, and procedures).
2. Create a new user (optional but recommended) or use an existing schema.
3. Run the `schema.sql` file provided in this directory.
   ```bash
   sqlplus username/password@localhost:1521/XEPDB1 @schema.sql
   ```
   *Note: This script drops existing tables and recreates them. It also inserts seed data.*

### 2. Python Environment Setup
1. Open a terminal in the `canteen_fms` directory.
2. (Optional) Create a virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On Mac/Linux:
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### 3. Application Configuration
1. Open `config.py` in a text editor.
2. Update the Oracle connection credentials to match your database:
   - `DB_USER` (e.g., your Oracle username)
   - `DB_PASSWORD` (e.g., your Oracle password)
   - `DB_DSN` (e.g., `localhost:1521/XEPDB1` or `localhost:1521/XE`)

### 4. Running the Application
1. Start the Flask server:
   ```bash
   python app.py
   ```
2. Open a web browser and navigate to `http://localhost:5000`.

### 5. Testing the Application
- **Admin Login:** `admin` / `admin123`
- **Student Login:** `student1` / `student123`

The admin dashboard provides insights into revenue, low stock alerts, and allows managing the menu and inventory. Students can view the menu, add items to their local cart, place orders, and view their order history.
