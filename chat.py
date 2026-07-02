"""
=========================================
CHAT SYSTEM MODULE (FLASK BLUEPRINT)
=========================================

Purpose:
- Handles AI chat system routes
- Manages chat sessions
- Connects frontend with AI + database
"""

# ================= IMPORTS =================
from flask import Blueprint, request, session, jsonify, render_template, redirect
import sqlite3
import re 

# AI service (Gemini integration)
from ai_service import ask_gemini


# ================= BLUEPRINT INIT =================
chat_bp = Blueprint("chat", __name__)


"""
=========================================
CHAT SYSTEM HELPERS
=========================================

Purpose:
- Session validation
- Utility functions for chat system
"""

# ================= LOGIN CHECK =================
def login_required():
    """
    Checks if user is logged in or not.
    Returns True if session contains user_id.
    """
    return "user_id" in session


"""
=========================================
PRODUCT SEARCH ENGINE
=========================================

Purpose:
- Matches user message with product database
- Extracts relevant product details
- Returns structured product info to AI
"""
# ================= PRODUCT SEARCH =================
def search_product(user_message):

    import sqlite3
    import re

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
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
    """)

    products = cursor.fetchall()
    conn.close()

    message = user_message.lower()
    message = user_message.lower().strip()
    greetings = [
    "hi",
    "hello",
    "hey",
    "assalamualaikum",
    "asalamualaikum",
    "salam",
    "Kesy ho",
    "Hi",
    "hii",
    "how are you"

]

    if message in greetings:
      return None

    # ================= REMOVE PUNCTUATION =================
    words = re.findall(r"[a-zA-Z0-9]+", message)

    # ================= STOP WORDS =================

    stop_words = [

        # English
        "give","me","about","detail","details","show","tell",
        "what","which","is","are","the","a","an","of","for",
        "to","please","can","could","would","do","does","did",
        "i","you","my","your","want","need","know","find",
        "search","searching","looking","display","describe",
        "description","information","info","specification",
        "specifications","feature","features",

        # Roman Urdu
        "k","ka","ki","ke","ko","me","mein","main","par",
        "per","se","mujhe","mera","meri","mere","hum","ham",
        "ap","aap","ye","yeh","wo","woh","is","us",
        "hai","hain","tha","thi","thay",

        # Questions
        "batao","bataye","batain","batana",
        "dikhao","dikha","dikhaiye",
        "maloomat","bare","baare",
        "kon","kaun","konsa","konsi",
        "kis","kiski",
        "kitna","kitni","kitne",
        "acha","accha",
        "plz","pls",
        "zaroor","zara",
        "chahiye","chaiye","chahye",
        "chahta","chahti",
        "kar","karo","karna","kijiye",
        "de","dena","dijiye"
    ]

    words = [w for w in words if w not in stop_words]

    # ==================================================
    # SHOW ALL PRODUCTS
    # ==================================================

    if (
        ("all" in words and "products" in words)
        or ("sab" in words and "products" in words)
        or ("list" in words and "products" in words)
    ):

        return {
            "type": "all",
            "data": products
        }
# ==================================================
# SINGLE PRODUCT SEARCH (FIRST PRIORITY)
# ==================================================

    for product in products:

        searchable_text = " ".join([
            str(product[0]),   # Name
            str(product[1]),   # Category
            str(product[2]),   # Brand
            str(product[3]),   # Model
            str(product[10])   # Description
        ]).lower()

        # Convert searchable text into individual words
        searchable_words = set(
            re.findall(r"[a-zA-Z0-9]+", searchable_text)
        )

        # Match every user keyword
        if all(word in searchable_words for word in words):

            return {
                "type": "single",
                "data": product
            }
    # ==================================================
    # BRAND SEARCH
    # ==================================================

    brand_keywords = [
        "apple",
        "samsung",
        "xiaomi",
        "redmi",
        "realme",
        "oppo",
        "vivo",
        "hp",
        "dell",
        "lenovo",
        "asus",
        "acer"
    ]

    for brand in brand_keywords:

        if brand in words:

            matched_products = [
                p for p in products
                if p[2].lower() == brand
            ]

            if matched_products:

                return {
                    "type": "brand",
                    "brand": brand.title(),
                    "data": matched_products
                }

    # ==================================================
    # CATEGORY SEARCH
    # ==================================================

    category_keywords = [
        "mobile",
        "mobiles",
        "phone",
        "phones",
        "laptop",
        "laptops",
        "tablet",
        "tablets",
        "watch",
        "watches",
        "accessories"
    ]

    for category in category_keywords:

        if category in words:

            matched_products = []

            for product in products:

                product_category = product[1].lower()

                if (
                    category == product_category
                    or category.rstrip("s") == product_category.rstrip("s")
                ):
                    matched_products.append(product)

            if matched_products:

                return {
                    "type": "category",
                    "category": category.title(),
                    "data": matched_products
                }

    # ==================================================
    # NO MATCH FOUND
    # ==================================================

    return None
# ================= PRODUCT DATA FORMATTER =================
def format_product_data(product_result):

    if not product_result:
        return None

    result_type = product_result["type"]
    data = product_result["data"]

    # ================= SINGLE PRODUCT =================
    if result_type == "single":

        p = data

        return f"""
Product Name: {p[0] if p[0] else "Not Available"}
Category: {p[1] if p[1] else "Not Available"}
Brand: {p[2] if p[2] else "Not Available"}
Model: {p[3] if p[3] else "Not Available"}
RAM: {p[4] if p[4] else "Not Available"}
Storage: {p[5] if p[5] else "Not Available"}
Battery: {p[6] if p[6] else "Not Available"}
Camera: {p[7] if p[7] else "Not Available"}
Price: {f"{int(p[8]):,} PKR" if p[8] is not None else "Not Available"}
Stock: {p[9] if p[9] is not None else "Not Available"}

Description:
{p[10] if p[10] else "Not Available"}
"""

    # ================= BRAND / CATEGORY / ALL =================
    text = ""

    # Separator line between products
    separator = "-" * 50

    if result_type == "brand":
        text += f"Brand: {product_result['brand']}\n\n"

    elif result_type == "category":
        text += f"Category: {product_result['category']}\n\n"

    elif result_type == "all":
        text += "All Products:\n\n"

    for p in data:

        text += f"""

{separator}
Product Name: {p[0] if p[0] else "Not Available"}
Category: {p[1] if p[1] else "Not Available"}
Brand: {p[2] if p[2] else "Not Available"}
Model: {p[3] if p[3] else "Not Available"}
RAM: {p[4] if p[4] else "Not Available"}
Storage: {p[5] if p[5] else "Not Available"}
Battery: {p[6] if p[6] else "Not Available"}
Camera: {p[7] if p[7] else "Not Available"}
Price: {f"{int(p[8]):,} PKR" if p[8] is not None else "Not Available"}
Stock: {p[9] if p[9] is not None else "Not Available"}

Description:
{p[10] if p[10] else "Not Available"}

{separator}

"""

    return text

# ================= ORDER SEARCH =================
def search_order(user_message):

    message = user_message.lower()

    # Check if user mentioned an order number
    order_match = re.search(r"#?(\d+)", message)

    if order_match:
        order_id = order_match.group(1)
    else:
        order_id = None

    # Keywords that indicate order-related query
    order_keywords = [
        "order", "orders", "status", "delivery", "deliver",
        "tracking", "track", "parcel", "package",
        "shipment", "courier", "dispatch", "shipped",
        "invoice",

        # Roman Urdu
        "mera", "meri", "mere",
        "mera order", "meri order",
        "order ka", "status batao",
        "kab ayega", "kab aaye ga",
        "track karo", "delivery status"
    ]

    # If not order related, skip search
    if not any(k in message for k in order_keywords):
        return None, False

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    # Fetch all orders
    cursor.execute("""
        SELECT id,
               customer_name,
               customer_email,
               customer_phone,
               customer_address,
               product_name,
               quantity,
               total_price,
               delivery_status,
               notes
        FROM orders
    """)

    orders = cursor.fetchall()
    conn.close()

    # Match order data with user query
    for order in orders:

        if (
            (order_id and str(order[0]) == order_id)
            or str(order[1]).lower() in message
            or str(order[2]).lower() in message
            or str(order[3]).lower() in message
            or str(order[5]).lower() in message
        ):

            return f"""
Order ID: {order[0]}
Customer Name: {order[1]}
Product: {order[5]}
Quantity: {order[6]}
Total Price: {order[7]} PKR
Delivery Status: {order[8]}
Notes: {order[9]}
""", True

    # User entered an order number but it doesn't exist
    if order_id:
        return (
            f"Sorry, Order #{order_id} ka koi record database me mojood nahi hai. "
            "Please order number dobara check karein."
        ), True

    # Order query thi, lekin matching order nahi mila
    return None, True

# ================= ORDER DATA FORMATTER =================
def format_order_data(order_info):

    if not order_info:
        return None

    # Agar record hi nahi mila
    if order_info.startswith("Sorry"):
        return order_info

    lines = []

    for line in order_info.strip().split("\n"):

        if ":" in line:

            key, value = line.split(":", 1)

            value = value.strip()

            if value == "":
                value = "Not Available"

            lines.append(f"{key.strip()}: {value}")

    return "\n".join(lines)

"""
=========================================
CHAT SYSTEM ROUTES
=========================================

Purpose:
- Handles frontend requests
- Manages chat sessions
- Sends/receives messages
- Connects AI + database logic
"""


def needs_ai_for_product(message):
    message = message.lower()

    ai_keywords = [
        "compare",
        "comparison",
        "better",
        "best",
        "recommend",
        "recommendation",
        "which",
        "difference",
        "vs",
        "versus",
        "compare karo",
        "kon sa",
        "kaunsa",
        "behtar",
        "suggest"
    ]

    return any(word in message for word in ai_keywords)

# ================= HOME PAGE =================
@chat_bp.route("/home")
def home():
    if not login_required():
        return redirect("/")
    return render_template("index.html", username=session["username"])


# ================= NEW CHAT =================
@chat_bp.route("/new-chat", methods=["POST"])
def new_chat():

    if not login_required():
        return jsonify({"error": "unauthorized"}), 401

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO chats (user_id, title)
        VALUES (?, ?)
    """, (session["user_id"], "New Chat"))

    chat_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return jsonify({"chat_id": chat_id})


# ================= GET ALL CHATS =================
@chat_bp.route("/chats")
def chats():

    if not login_required():
        return jsonify({"error": "unauthorized"}), 401

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, title
        FROM chats
        WHERE user_id=?
        ORDER BY id DESC
    """, (session["user_id"],))

    data = cursor.fetchall()
    conn.close()

    return jsonify({"chats": data})


# ================= GET CHAT MESSAGES =================
@chat_bp.route("/chat/<int:chat_id>")
def get_chat(chat_id):

    if not login_required():
        return jsonify({"error": "unauthorized"}), 401

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT sender, message
        FROM messages
        WHERE chat_id=?
        ORDER BY id ASC
    """, (chat_id,))

    messages = cursor.fetchall()
    conn.close()

    return jsonify({"messages": messages})


# ================= DELETE CHAT =================
@chat_bp.route("/delete-chat/<int:chat_id>", methods=["DELETE"])
def delete_chat(chat_id):

    if not login_required():
        return jsonify({"error": "unauthorized"}), 401

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM messages WHERE chat_id=?", (chat_id,))
    cursor.execute("DELETE FROM chats WHERE id=?", (chat_id,))

    conn.commit()
    conn.close()

    return jsonify({"success": True})
# ================= CHAT =================
@chat_bp.route("/chat", methods=["POST"])
def chat():

    if not login_required():
        return jsonify({"error": "unauthorized"}), 401

    data = request.json
    message = data.get("message")
    chat_id = data.get("chat_id")

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    # ================= STORE USER MESSAGE =================
    cursor.execute("""
        INSERT INTO messages (chat_id, sender, message)
        VALUES (?, ?, ?)
    """, (chat_id, "user", message))

    # ================= SEARCH PRODUCT =================
    product_result = search_product(message)
    product_info = format_product_data(product_result)
    print("Product Search Result:\n", product_info)

    # ================= SEARCH ORDER =================
    order_info, is_order_query = search_order(message)
    order_info = format_order_data(order_info)

    print("Order Search Result:\n", order_info)

    try:

        # ==================================================
        # CASE 1 : ORDER + PRODUCT
        # ==================================================
        if order_info and product_info:

            context = f"""
ORDER:
{order_info}

PRODUCT:
{product_info}
"""
            print(context) 
            reply = ask_gemini(
                user_message=message,
                database_context=context
            )

            print("✅ Gemini Reply:", repr(reply))

        # ==================================================
        # CASE 2 : ONLY ORDER
        # ==================================================
        elif order_info:

            # Order not found message
            if order_info.startswith("Sorry"):
                reply = order_info

            else:

                context = f"""
ORDER:
{order_info}
"""
                print(context)
                reply = ask_gemini(
                    user_message=message,
                    database_context=context
                )

            print("✅ Gemini Reply:", repr(reply))

                # ==================================================
        # CASE 3 : ONLY PRODUCT
        # ==================================================
        elif product_info:

            # AI sirf comparison/recommendation/explanation ke liye
            if needs_ai_for_product(message):

                context = f"""
PRODUCT:
{product_info}
"""

                print("📤 Sending Context to Gemini:")
                print(context)

                reply = ask_gemini(
                    user_message=message,
                    database_context=context
                )

                print("✅ Gemini Reply:", repr(reply))

            # Sirf product details chahiye → Direct database response
            else:

                print("📦 Returning Product Information from Database")

                reply = product_info

                print("✅ Database Reply:", repr(reply))

        # ==================================================
        # CASE 4 : NORMAL CHAT
        # ==================================================
        else:

            reply = ask_gemini(
                user_message=message
            )

            print("✅ Gemini Reply:", repr(reply))

    except Exception as e:

        print("❌ Gemini Error:", e)

        if product_info:

            print("🔄 Using Product Database Fallback")
            reply = product_info

        elif order_info:

            print("🔄 Using Order Database Fallback")
            reply = order_info

        else:

            print("🔄 No database data available")
            reply = "AI temporary issue. Please try again."

    # ================= FINAL DEBUG =================
    print("\n========== DEBUG ==========")
    print("Product Found:", product_info is not None)
    print("Order Found:", order_info is not None)
    print("Is Order Query:", is_order_query)
    print("Final Reply:\n", reply)
    print("===========================\n")

    # ================= STORE BOT RESPONSE =================
    cursor.execute("""
        INSERT INTO messages (chat_id, sender, message)
        VALUES (?, ?, ?)
    """, (chat_id, "bot", reply))

    conn.commit()
    conn.close()

    return jsonify({"reply": reply})