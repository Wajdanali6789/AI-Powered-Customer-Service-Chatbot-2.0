"""
=========================================
DATABASE UPDATE OPERATION (ADMIN SET)
=========================================

Purpose:
- Update a specific user's role in database
- Make a user admin by changing is_admin value

This is a simple SQL UPDATE example.
"""

import sqlite3


# ================= CONNECT DATABASE =================
conn = sqlite3.connect("users.db")
cursor = conn.cursor()


# ================= UPDATE QUERY =================
"""
This query updates the users table:

- Sets is_admin = 1 (means TRUE / ADMIN)
- Only for user where email = 'Admin1@gmail.com'
"""
email="admin1@gmail.com"
cursor.execute("UPDATE users SET is_admin = 1 WHERE email = ?", (email,))
email="admin2@gmail.com"
cursor.execute("UPDATE users SET is_admin = 1 WHERE email = ?", (email,))

# ================= SAVE CHANGES =================
conn.commit()

print("Rows affected", cursor.rowcount)  # Print number of rows affected by the update
# ================= CLOSE CONNECTION =================
conn.close()
print("Admin updated successfully ✅")