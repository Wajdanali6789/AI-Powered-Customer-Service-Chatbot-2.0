# ============================================================
#               PART 1 : SETUP & INITIALIZATION
# ============================================================

"""
Purpose:
This section handles basic setup of authentication module.

Includes:
- Importing libraries
- Creating Flask blueprint
"""

from flask import Blueprint, request, render_template, redirect, session 

import sqlite3


# ================= BLUEPRINT INIT =================
auth_bp = Blueprint("auth", __name__)


# ============================================================
#               PART 2 : AUTH PAGES
# ============================================================

"""
Purpose:
Renders authentication pages (frontend UI only)
"""


# ================= LOGIN PAGE =================
@auth_bp.route("/")
def login_page():
    """
    Displays login page
    """
    return render_template("login.html")


# ================= SIGNUP PAGE =================
@auth_bp.route("/signup-page")
def signup_page():
    """
    Displays signup page
    """
    return render_template("signup.html")

# ============================================================
#               PART 3 : USER REGISTRATION
# ============================================================

"""
Purpose:
Handles new user registration and stores data in database.
"""


@auth_bp.route("/signup", methods=["POST"])
def signup():

    username = request.form["username"]
    email = request.form["email"]
    password =request.form["password"]

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    # ================= CHECK EXISTING EMAIL =================
    cursor.execute("SELECT id FROM users WHERE email=?", (email,))
    existing = cursor.fetchone()

    if existing:
        conn.close()
        return render_template("signup.html", error="Email already exists ❌")

    # ================= INSERT NEW USER =================
    cursor.execute("""
        INSERT INTO users (username, email, password)
        VALUES (?, ?, ?)
    """, (username, email, password))

    conn.commit()
    conn.close()

    return redirect("/")


# ============================================================
#               PART 4 : USER LOGIN & LOGOUT
# ============================================================

"""
Purpose:
Handles user authentication (login),
session creation, and logout functionality.

Improvements:
- Fixed login logic structure
- Proper admin/user redirection
- Safe session handling
"""

# ================= USER LOGIN =================
@auth_bp.route("/login", methods=["POST"])
def login():

    email = request.form["email"]
    password = request.form["password"]

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, username, password, is_admin
        FROM users
        WHERE email=?
    """, (email,))

    user = cursor.fetchone()
    conn.close()

    # ================= LOGIN CHECK =================
    if user and user[2]==password:

        session["user_id"] = user[0]
        session["username"] = user[1]
        session["is_admin"] = user[3]

        if user[3] == 1:
            return redirect("/admin")

        return redirect("/home")

    # ================= LOGIN FAILED =================
    return render_template("login.html", error="Invalid email or password ❌")


# ================= USER LOGOUT =================
@auth_bp.route("/logout")
def logout():

    """
    Clears session and logs user out
    """

    session.clear()

    return redirect("/")


