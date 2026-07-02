"use strict";

/* ============================================================
                    PART 1 : DASHBOARD MANAGEMENT
===============================================================

Purpose:
This section is responsible for loading and displaying
dashboard information inside the Admin Panel.

Functions Included:
1. loadDashboard()
   - Loads all registered users.
   - Updates total users count.
   - Displays users inside the dashboard table.

2. loadChatStats()
   - Loads total chat sessions.
   - Loads total messages.
   - Updates dashboard statistics.

=============================================================== */


/* ============================================================
                    FUNCTION : loadDashboard()
===============================================================

Purpose:
Fetches all users from the backend and displays them
inside the users table.

Workflow:
1. Request users from backend.
2. Convert response into JSON.
3. Update total users count.
4. Create table rows dynamically.
5. Protect admin accounts from deletion.

API Endpoint:
GET /admin/users

=============================================================== */

async function loadDashboard() {

    try {

        // Request all users from backend
        const res = await fetch("/admin/users");

        // Convert response into JSON
        const data = await res.json();

        // If users array doesn't exist, use an empty array
        const users = data.users || [];

        // Update dashboard total users counter
        document.getElementById("totalUsers").textContent = users.length;

        // Get table body where users will be displayed
        const tbody = document.getElementById("userTable");

        // Clear previous table data before adding new rows
        tbody.innerHTML = "";

        // Loop through every user received from database
        users.forEach(u => {

            /* ---------------------------------------------
               Database Column Mapping

               u[0] = User ID
               u[1] = Username
               u[2] = Email
               u[3] = Admin Status
            ---------------------------------------------- */

            const id = u[0];
            const username = u[1];
            const email = u[2];
            const isAdmin = u[3];

            // Create a new table row
            const row = document.createElement("tr");

            // Insert user information into table
            row.innerHTML = `
                <td>${id}</td>
                <td>${username}</td>
                <td>${email}</td>
                <td>${isAdmin === 1 ? "Admin" : "User"}</td>
                <td>
                    ${
                        // Admin accounts cannot be deleted
                        isAdmin === 1
                        ? `<span style="color:green;font-weight:bold;">Protected</span>`
                        : `<button class="delete-btn" onclick="deleteUser(${id})">
                            Delete
                           </button>`
                    }
                </td>
            `;

            // Add row into table
            tbody.appendChild(row);
        });

        /*
         NOTE:
         Orders are loaded separately by loadOrders().
         This value is initially set to zero until
         order data is fetched.
        */
        document.getElementById("totalOrders").textContent = "0";

    }

    catch (err) {

        // Display error inside browser console
        console.error("Dashboard load error:", err);

    }
}


/* ============================================================
                    FUNCTION : loadChatStats()
===============================================================

Purpose:
Loads chatbot statistics from backend and updates
dashboard counters.

Statistics:
- Total Chats
- Total Messages

API Endpoints:
GET /admin/chats/count
GET /admin/messages/count

=============================================================== */

async function loadChatStats() {

    try {

        // Fetch total chat sessions
        const chatRes = await fetch("/admin/chats/count");

        // Convert response into JSON
        const chatData = await chatRes.json();

        // Update dashboard chat counter
        document.getElementById("totalChats").textContent =
            chatData.chat_count;


        // Fetch total messages
        const msgRes = await fetch("/admin/messages/count");

        // Convert response into JSON
        const msgData = await msgRes.json();

        // Update dashboard message counter
        document.getElementById("totalMessages").textContent =
            msgData.message_count;

    }

    catch (err) {

        // Display error inside browser console
        console.error("Chat Stats Error:", err);

    }
}


/* ============================================================
                  PART 2 : PRODUCT MANAGEMENT
===============================================================

Purpose:
This section manages all product-related operations
inside the Admin Panel.

Functions Included:
1. loadProducts()
   - Loads all products from database.
   - Displays products inside the products table.

2. loadProductDropdown()
   - Loads product names into the Order form dropdown.

3. addProduct()
   - Sends new product information to the backend.
   - Saves product into the database.

4. deleteProduct()
   - Removes a product from the database.

=============================================================== */


/* ============================================================
                  FUNCTION : loadProducts()
===============================================================

Purpose:
Fetch all products from the backend and display them
inside the products table.

Workflow:
1. Request products from backend.
2. Convert response into JSON.
3. Clear old table data.
4. Create table rows dynamically.
5. Display products.

API Endpoint:
GET /admin/products

=============================================================== */

async function loadProducts() {

    try {

        // Request all products from backend
        const res = await fetch("/admin/products");

        // Check if request failed
        if (!res.ok) {
            throw new Error("Server error: " + res.status);
        }

        // Convert response into JSON
        const data = await res.json();

        // If products array doesn't exist, use an empty array
        const products = data.products || [];

        // Get product table body
        const tbody = document.getElementById("productTable");

        // Clear previous table data
        tbody.innerHTML = "";

        // Loop through every product
        products.forEach(p => {

            /* ---------------------------------------------
               Database Column Mapping

               p[0] = Product ID
               p[1] = Product Name
               p[2] = Category
               p[9] = Price
            ---------------------------------------------- */

            const id = p[0];
            const name = p[1];
            const category = p[2];
            const price = p[9];

            // Create new table row
            const row = document.createElement("tr");

            // Insert product information
            row.innerHTML = `
                <td>${id}</td>
                <td>${name}</td>
                <td>${category}</td>
                <td>${price}</td>
                <td>
                    <button class="delete-btn"
                        onclick="deleteProduct(${id})">
                        🗑 Delete
                    </button>
                </td>
            `;

            // Add row into table
            tbody.appendChild(row);

        });

    }

    catch (err) {

        // Display error inside browser console
        console.error("Products load error:", err);

    }
}


/* ============================================================
             FUNCTION : loadProductDropdown()
===============================================================

Purpose:
Loads all product names into the product dropdown
used while creating a new order.

API Endpoint:
GET /admin/products

=============================================================== */

async function loadProductDropdown() {

    // Request products
    const res = await fetch("/admin/products");

    // Convert response into JSON
    const data = await res.json();

    // Get dropdown element
    const select = document.getElementById("orderedProduct");

    // Default option
    select.innerHTML = '<option value="">Select Product</option>';

    // Add every product name into dropdown
    data.products.forEach(product => {

        select.innerHTML += `
            <option value="${product[1]}">
                ${product[1]}
            </option>
        `;

    });

}


/* ============================================================
                  FUNCTION : addProduct()
===============================================================

Purpose:
Collect product information from the form and
send it to the backend for database insertion.

Workflow:
1. Read input values.
2. Create product object.
3. Send POST request.
4. Show success or failure message.
5. Reload product table.
6. Clear input fields.

API Endpoint:
POST /admin/add-product

=============================================================== */

async function addProduct() {

    try {

        // Collect all product information
        const product = {

            name: document.getElementById("productName").value,
            category: document.getElementById("productCategory").value,
            brand: document.getElementById("productBrand").value,
            model: document.getElementById("productModel").value,
            ram: document.getElementById("productRam").value,
            storage: document.getElementById("productStorage").value,
            battery: document.getElementById("productBattery").value,
            camera: document.getElementById("productCamera")?.value || "",
            price: document.getElementById("productPrice").value,
            stock: document.getElementById("productStock").value,
            description: document.getElementById("productDescription").value

        };

        // Send product data to backend
        const res = await fetch("/admin/add-product", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(product)

        });

        // Convert response into JSON
        const data = await res.json();

        if (data.success) {

            // Success message
            alert("Product added ✔");

            // Reload products table
            loadProducts();

            // Clear all input fields
            document
                .querySelectorAll(".product-card input, .product-card textarea")
                .forEach(el => {
                    el.value = "";
                });

        }

        else {

            alert("Failed to add product ❌");
            console.error(data);

        }

    }

    catch (err) {

        console.error("Add product error:", err);

    }

}


/* ============================================================
                FUNCTION : deleteProduct()
===============================================================

Purpose:
Deletes a selected product from the database.

Workflow:
1. Send DELETE request.
2. Reload product table after successful deletion.

API Endpoint:
DELETE /admin/delete-product/<id>

=============================================================== */

async function deleteProduct(id) {

    // Send delete request
    const res = await fetch(`/admin/delete-product/${id}`, {

        method: "DELETE"

    });

    // Convert response into JSON
    const data = await res.json();

    if (data.success)

        // Reload products table
        loadProducts();

    else

        console.log("Product delete failed");

}

/* ============================================================
                  PART 3 : USER MANAGEMENT
===============================================================

Purpose:
This section manages user-related operations inside
the Admin Panel.

Functions Included:
1. deleteUser()
   - Deletes a normal user from the database.
   - Refreshes the dashboard after successful deletion.

Security Note:
Admin accounts are protected and cannot be deleted.
The frontend only displays the Delete button for
normal users.

=============================================================== */


/* ============================================================
                  FUNCTION : deleteUser()
===============================================================

Purpose:
Deletes a selected user from the database.

Workflow:
1. Receive the selected user's ID.
2. Send a DELETE request to the backend.
3. Receive the server response.
4. Reload the dashboard if deletion is successful.

API Endpoint:
DELETE /admin/delete-user/<id>

Parameter:
id -> Unique ID of the selected user.

=============================================================== */

async function deleteUser(id) {

    // Send delete request to backend
    const res = await fetch(`/admin/delete-user/${id}`, {

        method: "DELETE"

    });

    // Convert response into JSON
    const data = await res.json();

    // Reload dashboard if user is deleted successfully
    if (data.success)

        loadDashboard();

    else

        console.log("Delete failed");

}


/* ============================================================
                  PART 4 : ORDER MANAGEMENT
===============================================================

Purpose:
This section manages all order-related operations
inside the Admin Panel.

Functions Included:
1. loadOrders()
   - Loads all customer orders.
   - Displays orders inside the orders table.
   - Updates total orders count.

2. addOrder()
   - Collects order information from the form.
   - Sends order data to the backend.
   - Saves the order into the database.

3. deleteOrder()
   - Deletes a selected order.
   - Refreshes the orders table.

=============================================================== */


/* ============================================================
                  FUNCTION : loadOrders()
===============================================================

Purpose:
Fetches all customer orders from the backend and
displays them inside the orders table.

Workflow:
1. Request orders from backend.
2. Convert response into JSON.
3. Update total orders count.
4. Create table rows dynamically.
5. Display all orders.

API Endpoint:
GET /admin/orders

=============================================================== */

async function loadOrders() {

    try {

        // Request all orders from backend
        const res = await fetch("/admin/orders");

        // Check if request failed
        if (!res.ok)
            throw new Error("Server Error");

        // Convert response into JSON
        const data = await res.json();

        // If no orders exist, use an empty array
        const orders = data.orders || [];

        // Update dashboard order counter
        document.getElementById("totalOrders").textContent = orders.length;

        // Get orders table body
        const tbody = document.getElementById("ordersTable");

        // Clear previous table data
        tbody.innerHTML = "";

        // Loop through every order
        orders.forEach(order => {

            // Create a new table row
            const row = document.createElement("tr");

            /* ---------------------------------------------
               Database Column Mapping

               order[0] = Order ID
               order[1] = Customer Name
               order[5] = Product Name
               order[6] = Quantity
               order[7] = Total Price
               order[8] = Delivery Status
            ---------------------------------------------- */

            row.innerHTML = `
                <td>${order[0]}</td>
                <td>${order[1]}</td>
                <td>${order[5]}</td>
                <td>${order[6]}</td>
                <td>${order[7]}</td>
                <td>${order[8]}</td>
                <td>
                    <button class="delete-btn"
                        onclick="deleteOrder(${order[0]})">
                        🗑 Delete
                    </button>
                </td>
            `;

            // Add row into table
            tbody.appendChild(row);

        });

    }

    catch (err) {

        // Display error inside browser console
        console.error("Load Orders Error:", err);

    }

}


/* ============================================================
                  FUNCTION : addOrder()
===============================================================

Purpose:
Collects customer order information from the form
and sends it to the backend for database insertion.

Workflow:
1. Read form values.
2. Create order object.
3. Send POST request.
4. Show success message.
5. Reload orders table.

API Endpoint:
POST /admin/add-order

=============================================================== */

async function addOrder() {

    // Collect order information from form
    const order = {

        customer_name: document.getElementById("customerName").value,
        customer_email: document.getElementById("customerEmail").value,
        customer_phone: document.getElementById("customerPhone").value,
        product_name: document.getElementById("orderedProduct").value,
        quantity: document.getElementById("orderQuantity").value,
        total_price: document.getElementById("totalPrice").value,
        delivery_status: document.getElementById("deliveryStatus").value,
        notes: document.getElementById("orderNotes").value,
        customer_address: document.getElementById("customerAddress").value

    };

    // Send order data to backend
    const res = await fetch("/admin/add-order", {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify(order)

    });

    // Convert response into JSON
    const data = await res.json();

    // Reload orders after successful insertion
    if (data.success) {

        alert("Order Added ✔");

        loadOrders();

    }

}


/* ============================================================
                FUNCTION : deleteOrder()
===============================================================

Purpose:
Deletes a selected customer order from the database.

Workflow:
1. Receive order ID.
2. Send DELETE request.
3. Reload orders table after successful deletion.

API Endpoint:
DELETE /admin/delete-order/<id>

Parameter:
id -> Unique ID of the selected order.

=============================================================== */

async function deleteOrder(id) {

    // Send delete request
    const res = await fetch(`/admin/delete-order/${id}`, {

        method: "DELETE"

    });

    // Convert response into JSON
    const data = await res.json();

    // Reload orders table after successful deletion
    if (data.success) {

        loadOrders();

    }

}



/* ============================================================
                  PART 5 : UTILITY FUNCTIONS
===============================================================

Purpose:
This section contains helper functions that improve
the usability of the Admin Panel.

Functions Included:
1. toggleFields()
   - Reserved for future development.

2. scrollToSection()
   - Smoothly scrolls to a specific section
     of the Admin Panel.

=============================================================== */


/* ============================================================
                  FUNCTION : toggleFields()
===============================================================

Purpose:
This is currently a placeholder function.

Future Use:
Can be used to enable, disable, show, or hide
input fields dynamically based on user actions.

=============================================================== */

function toggleFields() {

    // Reserved for future implementation

}


/* ============================================================
               FUNCTION : scrollToSection()
===============================================================

Purpose:
Smoothly scrolls the page to the selected section.

Parameter:
sectionId -> ID of the HTML element to scroll to.

=============================================================== */

function scrollToSection(sectionId) {

    document.getElementById(sectionId).scrollIntoView({

        behavior: "smooth"

    });

}


/* ============================================================
                  PART 6 : AUTHENTICATION
===============================================================

Purpose:
Handles authentication-related operations.

Functions Included:
1. logout()
   - Logs out the current admin.
   - Redirects to the logout route.

=============================================================== */


/* ============================================================
                    FUNCTION : logout()
===============================================================

Purpose:
Ends the current admin session and redirects
the user to the logout route.

=============================================================== */

function logout() {

    // Redirect user to logout route
    window.location.href = "/logout";

}


/* ============================================================
            PART 7 : APPLICATION INITIALIZATION
===============================================================

Purpose:
Runs automatically when the Admin Panel loads.

Responsibilities:
• Load dashboard data
• Load products
• Load orders
• Load chat statistics
• Load product dropdown
• Start automatic data refresh

=============================================================== */

window.onload = function () {

    /* ---------- Initial Data Loading ---------- */

    loadDashboard();
    loadProducts();
    loadProductDropdown();
    loadOrders();
    loadChatStats();


    /* ---------- Auto Refresh Every 3 Seconds ---------- */

    setInterval(loadDashboard, 3000);
    setInterval(loadOrders, 3000);
    setInterval(loadChatStats, 3000);

};

