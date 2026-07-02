"""
============================================================
            UPDATE ORDERS TABLE
============================================================

Purpose:
This script updates the existing 'orders' table by
adding new columns required for the chatbot system.

New Columns:
1. customer_email
2. customer_address

If a column already exists, the script skips it and
continues without stopping.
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
create a cursor object for executing SQL commands.
"""

conn = sqlite3.connect("users.db")
cursor = conn.cursor()


# ============================================================
#            ADD CUSTOMER EMAIL COLUMN
# ============================================================

"""
Purpose:
Add a new column to store the customer's email address.

Note:
-----
If the column already exists, SQLite raises an error.
The try-except block prevents the program from stopping.
"""

try:
    cursor.execute(
        "ALTER TABLE orders ADD COLUMN customer_email TEXT"
    )
    print("customer_email column added successfully.")
except:
    print("customer_email already exists")


# ============================================================
#           ADD CUSTOMER ADDRESS COLUMN
# ============================================================

"""
Purpose:
Add a new column to store the customer's delivery address.

Note:
-----
If the column already exists, the exception is ignored
and the script continues executing.
"""

try:
    cursor.execute(
        "ALTER TABLE orders ADD COLUMN customer_address TEXT"
    )
    print("customer_address column added successfully.")
except:
    print("customer_address already exists")


# ============================================================
#                 SAVE DATABASE CHANGES
# ============================================================

"""
Purpose:
Commit all modifications permanently to the database.
"""

conn.commit()


# ============================================================
#                CLOSE DATABASE CONNECTION
# ============================================================

"""
Purpose:
Close the database connection to free system resources.
"""

conn.close()


# ============================================================
#                 SUCCESS MESSAGE
# ============================================================

"""
Purpose:
Display a confirmation message indicating that the
orders table update process has finished.
"""

print("Orders table updated successfully.")