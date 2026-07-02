import sqlite3
import os

print("Initializing database...")
print("Current dir:", os.getcwd())

conn = sqlite3.connect("users.db")
cursor = conn.cursor()

# ================= USERS TABLE =================
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    is_admin INTEGER DEFAULT 0
)
""")

# ================= PRODUCTS TABLE =================
cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT NOT NULL,
    category TEXT NOT NULL,

    brand TEXT,
    model TEXT,

    ram TEXT,
    storage TEXT,
    battery TEXT,
    camera TEXT,

    price REAL DEFAULT 0,
    stock INTEGER DEFAULT 0,

    description TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")
# ================= ORDERS TABLE =================
cursor.execute("""
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    customer_name TEXT NOT NULL,
    customer_email TEXT,
    customer_phone TEXT,
    customer_address TEXT,

    product_name TEXT NOT NULL,

    quantity INTEGER DEFAULT 1,
    total_price REAL DEFAULT 0,

    delivery_status TEXT DEFAULT 'Pending',

    notes TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

# ================= CHATS TABLE =================
cursor.execute("""
CREATE TABLE IF NOT EXISTS chats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

# ================= MESSAGES TABLE =================
cursor.execute("""
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id INTEGER NOT NULL,
    sender TEXT NOT NULL,
    message TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()
conn.close()

print("Database ready ✔")