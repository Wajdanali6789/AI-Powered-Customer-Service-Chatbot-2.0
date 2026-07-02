"""
============================================================
                ADMIN BLUEPRINT (admin.py)
============================================================

Purpose:
This module provides all administrative backend
functionalities for the AI Customer Service Chatbot.

Responsibilities:
• Admin Authentication
• User Management
• Product Management
• Order Management
• Chat Statistics
• Message Statistics

Framework:
Flask + SQLite

============================================================
"""

# ============================================================
#                       IMPORTS
# ============================================================

from flask import (
    Blueprint,
    session,
    render_template,
    jsonify,
    request
)

import sqlite3


# ============================================================
#                   BLUEPRINT INITIALIZATION
# ============================================================

"""
Purpose:
Creates the Admin Blueprint used to organize
all admin-related routes separately from the
main application.
"""

admin_bp = Blueprint(

    "admin",
    __name__

)


# ============================================================
#               PART 1 : ADMIN AUTHENTICATION
# ============================================================

"""
Purpose:
This section contains helper functions related
to administrator authentication and database
connection.

Functions Included:
1. is_admin()
2. get_db()

============================================================
"""


# ============================================================
#                   FUNCTION : is_admin()
# ============================================================

"""
Purpose:
Checks whether the currently logged-in user
has administrator privileges.

Returns:
True  -> User is Admin
False -> User is not Admin
"""

def is_admin():

    return session.get("is_admin") == 1


# ============================================================
#                   FUNCTION : get_db()
# ============================================================

"""
Purpose:
Creates a connection with the SQLite database.

Returns:
SQLite database connection object.
"""

def get_db():

    conn = sqlite3.connect("users.db")

    conn.row_factory = sqlite3.Row

    return conn


    # ============================================================
#               PART 2 : USER MANAGEMENT
# ============================================================

"""
Purpose:
This section manages administrator access and
user-related operations.

Functions Included:
1. admin()
2. users()
3. delete_user()

============================================================
"""


# ============================================================
#               FUNCTION : admin()
# ============================================================

"""
Purpose:
Loads the Admin Dashboard.

Workflow:
1. Check admin permissions.
2. Deny access if user is not an admin.
3. Render the Admin Dashboard page.

Route:
GET /admin
"""

@admin_bp.route("/admin")
def admin():

    # Verify administrator access
    if not is_admin():

        return "Access Denied ❌", 403

    # Load Admin Dashboard
    return render_template("admin.html")


# ============================================================
#               FUNCTION : users()
# ============================================================

"""
Purpose:
Retrieves all registered users from the database.

Workflow:
1. Verify administrator access.
2. Connect to the database.
3. Fetch all users.
4. Return user list as JSON.

Route:
GET /admin/users
"""

@admin_bp.route("/admin/users")
def users():

    # Verify administrator access
    if not is_admin():

        return jsonify({"error": "access denied"}), 403

    # Create database connection
    conn = get_db()

    cursor = conn.cursor()

    # Retrieve all users
    cursor.execute("""

        SELECT
            id,
            username,
            email,
            is_admin

        FROM users

        ORDER BY id ASC

    """)

    users = cursor.fetchall()

    conn.close()

    # Return user list
    return jsonify({

        "users": [list(user) for user in users]

    })


# ============================================================
#             FUNCTION : delete_user()
# ============================================================

"""
Purpose:
Deletes a normal user from the database.

Security Rules:
• Only administrators can delete users.
• An admin cannot delete themselves.
• An admin cannot delete another admin.

Workflow:
1. Verify administrator access.
2. Prevent self-deletion.
3. Check whether the user exists.
4. Prevent deletion of admin accounts.
5. Delete the selected user.

Route:
DELETE /admin/delete-user/<user_id>
"""

@admin_bp.route(
    "/admin/delete-user/<int:user_id>",
    methods=["DELETE"]
)
def delete_user(user_id):

    # Verify administrator access
    if not is_admin():

        return jsonify({"error": "access denied"}), 403

    # Prevent self deletion
    if session.get("user_id") == user_id:

        return jsonify({

            "error": "cannot delete yourself"

        }), 400

    conn = get_db()

    cursor = conn.cursor()

    # Check selected user
    cursor.execute(

        "SELECT is_admin FROM users WHERE id=?",

        (user_id,)

    )

    user = cursor.fetchone()

    # User not found
    if not user:

        conn.close()

        return jsonify({

            "error": "user not found"

        }), 404

    # Prevent deleting another admin
    if user["is_admin"] == 1:

        conn.close()

        return jsonify({

            "error": "cannot delete admin"

        }), 403

    # Delete user
    cursor.execute(

        "DELETE FROM users WHERE id=?",

        (user_id,)

    )

    conn.commit()

    conn.close()

    return jsonify({

        "success": True

    })



# ============================================================
#               PART 3A : PRODUCT MANAGEMENT
# ============================================================

"""
Purpose:
This section manages product-related operations
for the Admin Panel.

Functions Included:
1. get_products()
2. add_product()

============================================================
"""


# ============================================================
#               FUNCTION : get_products()
# ============================================================

"""
Purpose:
Retrieves all products from the database and
returns them as JSON.

Workflow:
1. Verify administrator access.
2. Connect to the database.
3. Retrieve all products.
4. Return product list.

Route:
GET /admin/products
"""

@admin_bp.route("/admin/products")
def get_products():

    # Verify administrator access
    if not is_admin():

        return jsonify({"error": "access denied"}), 403

    # Create database connection
    conn = get_db()

    cursor = conn.cursor()

    # Retrieve all products
    cursor.execute("""

        SELECT

            id,
            name,
            category,
            brand,
            model,
            ram,
            storage,
            battery,
            camera,
            price,
            stock,
            description

        FROM products

        ORDER BY id ASC

    """)

    products = cursor.fetchall()

    conn.close()

    # Return product list
    return jsonify({

        "products": [list(product) for product in products]

    })


# ============================================================
#               FUNCTION : add_product()
# ============================================================

"""
Purpose:
Adds a new product to the database.

Workflow:
1. Verify administrator access.
2. Read product data from request.
3. Validate required fields.
4. Insert product into database.
5. Save changes.
6. Return success response.

Route:
POST /admin/add-product
"""

@admin_bp.route(
    "/admin/add-product",
    methods=["POST"]
)
def add_product():

    # Verify administrator access
    if not is_admin():

        return jsonify({"error": "access denied"}), 403

    # Read JSON request data
    data = request.json or {}

    # Validate required fields
    if not data.get("name") or not data.get("category"):

        return jsonify({

            "error": "name and category required"

        }), 400

    # Create database connection
    conn = get_db()

    cursor = conn.cursor()

    # Insert new product
    cursor.execute("""

        INSERT INTO products (

            name,
            category,
            brand,
            model,
            ram,
            storage,
            battery,
            camera,
            price,
            stock,
            description

        )

        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

    """, (

        data.get("name"),
        data.get("category"),
        data.get("brand", ""),
        data.get("model", ""),
        data.get("ram", ""),
        data.get("storage", ""),
        data.get("battery", ""),
        data.get("camera", ""),
        data.get("price", 0),
        data.get("stock", 0),
        data.get("description", "")

    ))

    # Save changes
    conn.commit()

    conn.close()

    # Return success response
    return jsonify({

        "success": True

    })



# ============================================================
#               PART 3B : PRODUCT MANAGEMENT
# ============================================================

"""
Purpose:
This section contains product update and
product deletion operations.

Functions Included:
1. update_product()
2. delete_product()

============================================================
"""


# ============================================================
#               FUNCTION : update_product()
# ============================================================

"""
Purpose:
Updates an existing product in the database.

Workflow:
1. Verify administrator access.
2. Read updated product data.
3. Update the selected product.
4. Save changes.
5. Return success response.

Route:
PUT /admin/update-product/<product_id>
"""

@admin_bp.route(
    "/admin/update-product/<int:product_id>",
    methods=["PUT"]
)
def update_product(product_id):

    # Verify administrator access
    if not is_admin():

        return jsonify({"error": "access denied"}), 403

    # Read JSON request data
    data = request.json or {}

    # Create database connection
    conn = get_db()

    cursor = conn.cursor()

    # Update product information
    cursor.execute("""

        UPDATE products

        SET

            name=?,
            category=?,
            brand=?,
            model=?,
            ram=?,
            storage=?,
            battery=?,
            camera=?,
            price=?,
            stock=?,
            description=?

        WHERE id=?

    """, (

        data.get("name"),
        data.get("category"),
        data.get("brand"),
        data.get("model"),
        data.get("ram"),
        data.get("storage"),
        data.get("battery"),
        data.get("camera"),
        data.get("price"),
        data.get("stock"),
        data.get("description"),
        product_id

    ))

    # Save changes
    conn.commit()

    conn.close()

    # Return success response
    return jsonify({

        "success": True

    })


# ============================================================
#               FUNCTION : delete_product()
# ============================================================

"""
Purpose:
Deletes a product from the database.

Workflow:
1. Verify administrator access.
2. Delete the selected product.
3. Save changes.
4. Return success response.

Route:
DELETE /admin/delete-product/<id>
"""

@admin_bp.route(
    "/admin/delete-product/<int:id>",
    methods=["DELETE"]
)
def delete_product(id):

    # Verify administrator access
    if not is_admin():

        return jsonify({"error": "access denied"}), 403

    # Create database connection
    conn = get_db()

    cursor = conn.cursor()

    # Delete selected product
    cursor.execute(

        "DELETE FROM products WHERE id=?",

        (id,)

    )

    # Save changes
    conn.commit()

    conn.close()

    # Return success response
    return jsonify({

        "success": True

    })


# ============================================================
#           PART 4 : ORDERS & SYSTEM STATISTICS
# ============================================================

"""
Purpose:
This section retrieves customer orders and
system statistics for the Admin Dashboard.

Functions Included:
1. get_orders()
2. chat_count()
3. message_count()

============================================================
"""


# ============================================================
#               FUNCTION : get_orders()
# ============================================================

"""
Purpose:
Retrieves all customer orders from the database.

Workflow:
1. Verify administrator access.
2. Connect to the database.
3. Retrieve all orders.
4. Return the order list as JSON.

Route:
GET /admin/orders
"""

@admin_bp.route("/admin/orders")
def get_orders():

    # Verify administrator access
    if not is_admin():

        return jsonify({"error": "access denied"}), 403

    # Create database connection
    conn = get_db()

    cursor = conn.cursor()

    # Retrieve all customer orders
    cursor.execute("""

        SELECT

            id,
            customer_name,
            customer_email,
            customer_phone,
            customer_address,
            product_name,
            quantity,
            total_price,
            delivery_status,
            notes,
            created_at

        FROM orders

        ORDER BY id ASC

    """)

    orders = cursor.fetchall()

    conn.close()

    # Return order list
    return jsonify({

        "orders": [list(order) for order in orders]

    })


# ============================================================
#               FUNCTION : chat_count()
# ============================================================

"""
Purpose:
Returns the total number of chat sessions.

Workflow:
1. Verify administrator access.
2. Count all chats.
3. Return total chat count.

Route:
GET /admin/chats/count
"""

@admin_bp.route("/admin/chats/count")
def chat_count():

    # Verify administrator access
    if not is_admin():

        return jsonify({"error": "access denied"}), 403

    # Create database connection
    conn = get_db()

    cursor = conn.cursor()

    # Count all chats
    cursor.execute(

        "SELECT COUNT(*) FROM chats"

    )

    count = cursor.fetchone()[0]

    conn.close()

    # Return total chats
    return jsonify({

        "chat_count": count

    })


# ============================================================
#               FUNCTION : message_count()
# ============================================================

"""
Purpose:
Returns the total number of messages stored
in the database.

Workflow:
1. Verify administrator access.
2. Count all messages.
3. Return total message count.

Route:
GET /admin/messages/count
"""

@admin_bp.route("/admin/messages/count")
def message_count():

    # Verify administrator access
    if not is_admin():

        return jsonify({"error": "access denied"}), 403

    # Create database connection
    conn = get_db()

    cursor = conn.cursor()

    # Count all messages
    cursor.execute(

        "SELECT COUNT(*) FROM messages"

    )

    count = cursor.fetchone()[0]

    conn.close()

    # Return total messages
    return jsonify({

        "message_count": count

    })



# ============================================================
#               PART 5 : ORDER MANAGEMENT
# ============================================================

"""
Purpose:
This section manages customer order operations.

Functions Included:
1. add_order()
2. delete_order()

============================================================
"""


# ============================================================
#               FUNCTION : add_order()
# ============================================================

"""
Purpose:
Adds a new customer order to the database.

Workflow:
1. Verify administrator access.
2. Read request data.
3. Validate required fields.
4. Insert order into the database.
5. Save changes.
6. Return success response.

Route:
POST /admin/add-order
"""

@admin_bp.route(
    "/admin/add-order",
    methods=["POST"]
)
def add_order():

    # Verify administrator access
    if not is_admin():

        return jsonify({"error": "access denied"}), 403

    # Read JSON request data
    data = request.json or {}

    # Validate required fields
    if not data.get("customer_name") or not data.get("product_name"):

        return jsonify({

            "error": "Customer name and Product name are required"

        }), 400

    # Create database connection
    conn = get_db()

    cursor = conn.cursor()

    # Insert new customer order
    cursor.execute("""

        INSERT INTO orders (

            customer_name,
            customer_email,
            customer_phone,
            customer_address,
            product_name,
            quantity,
            total_price,
            delivery_status,
            notes

        )

        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)

    """, (

        data.get("customer_name"),
        data.get("customer_email", ""),
        data.get("customer_phone", ""),
        data.get("customer_address", ""),
        data.get("product_name"),
        data.get("quantity", 1),
        data.get("total_price", 0),
        data.get("delivery_status", "Pending"),
        data.get("notes", "")

    ))

    # Save changes
    conn.commit()

    conn.close()

    # Return success response
    return jsonify({

        "success": True

    })


# ============================================================
#               FUNCTION : delete_order()
# ============================================================

"""
Purpose:
Deletes a customer order from the database.

Workflow:
1. Verify administrator access.
2. Delete the selected order.
3. Save changes.
4. Return success response.

Route:
DELETE /admin/delete-order/<order_id>
"""

@admin_bp.route(
    "/admin/delete-order/<int:order_id>",
    methods=["DELETE"]
)
def delete_order(order_id):

    # Verify administrator access
    if not is_admin():

        return jsonify({"error": "access denied"}), 403

    # Create database connection
    conn = get_db()

    cursor = conn.cursor()

    # Delete selected order
    cursor.execute(

        "DELETE FROM orders WHERE id=?",

        (order_id,)

    )

    # Save changes
    conn.commit()

    conn.close()

    # Return success response
    return jsonify({

        "success": True

    })


# ============================================================
#                   END OF ADMIN MODULE
# ============================================================

"""
The Admin Blueprint is responsible for managing:

• Administrator Authentication
• User Management
• Product Management
• Order Management
• Chat Statistics
• Message Statistics

Backend:
Flask + SQLite
"""