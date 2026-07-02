"""
============================================================
            CREATE PRODUCTS TABLE
============================================================

Purpose:
This script creates the 'products' table in the SQLite
database if it does not already exist.

The table stores all product information that will be
used by the AI chatbot to answer customer queries.
"""

# ============================================================
#                 IMPORT REQUIRED MODULE
# ============================================================

"""
Purpose:
Import the SQLite library to interact with the database.
"""

import sqlite3


# ============================================================
#              CONNECT TO SQLITE DATABASE
# ============================================================

"""
Purpose:
Establish a connection with the SQLite database and
create a cursor object to execute SQL commands.
"""

conn = sqlite3.connect("users.db")
cursor = conn.cursor()


# ============================================================
#                CREATE PRODUCTS TABLE
# ============================================================

"""
Purpose:
Create the products table only if it does not already exist.

Table Fields:
-------------
id           -> Unique product ID
name         -> Product name
category     -> Product category
brand        -> Brand name
model        -> Model number/name
ram          -> RAM specification
storage      -> Internal storage
battery      -> Battery capacity
camera       -> Camera specification
price        -> Product price
stock        -> Available stock quantity
description  -> Product description
created_at   -> Record creation date and time

Note:
-----
The "IF NOT EXISTS" clause prevents SQLite from
creating the table again if it already exists.
"""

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


# ============================================================
#                 SAVE DATABASE CHANGES
# ============================================================

"""
Purpose:
Commit all changes permanently to the database.
"""

conn.commit()


# ============================================================
#                CLOSE DATABASE CONNECTION
# ============================================================

"""
Purpose:
Close the database connection to release system resources.
"""

conn.close()


# ============================================================
#                 SUCCESS MESSAGE
# ============================================================

"""
Purpose:
Display a confirmation message indicating that the
products table has been created successfully.
"""

print("Products table created ✔")