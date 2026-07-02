"use strict";

/* ============================================================
               AI CHATBOT FRONTEND (script.js)
===============================================================

Project:
AI-Based Customer Service Chatbot

Purpose:
This file manages all frontend chatbot operations,
including chat session management, message handling,
chat history, and user interactions.

Backend:
• Flask (Python)
• SQLite Database

=============================================================== */


/* ============================================================
              PART 1 : CHAT STATE MANAGEMENT
===============================================================

Purpose:
This section stores and manages the currently active
chat session.

Variable:
currentChatId
- Stores the ID of the currently opened chat.
- Initially set to null because no chat is selected
  when the page first loads.
- Updated whenever a new chat is created or an
  existing chat is opened.

=============================================================== */

// Stores the ID of the currently active chat
let currentChatId = null;




/* ============================================================
              PART 2 : CHAT SESSION MANAGEMENT
===============================================================

Purpose:
This section manages all chat session operations.

Functions Included:
1. loadChats()
   - Loads all chat sessions.
   - Displays chat history in the sidebar.

2. newChat()
   - Creates a new chat session.
   - Clears the chat window.

3. openChat()
   - Opens an existing chat.
   - Loads all previous messages.

4. deleteChat()
   - Deletes a selected chat.
   - Refreshes the sidebar.

=============================================================== */


/* ============================================================
                 FUNCTION : loadChats()
===============================================================

Purpose:
Loads all chat sessions of the logged-in user and
displays them inside the sidebar.

Workflow:
1. Fetch chat history.
2. Clear previous sidebar items.
3. Create chat cards dynamically.
4. Highlight active chat.
5. Attach Open & Delete events.

API Endpoint:
GET /chats

=============================================================== */

async function loadChats() {

    try {

        // Request all chats from backend
        const res = await fetch("/chats");

        // Convert response into JSON
        const data = await res.json();

        // Get chat history container
        const box = document.getElementById("historyBox");

        // Stop execution if container doesn't exist
        if (!box) return;

        // Clear previous chat history
        box.innerHTML = "";

        // Loop through every chat
        (data.chats || []).forEach(chat => {

            /* -----------------------------------------
               Database Column Mapping

               chat[0] = Chat ID
               chat[1] = Chat Title

            ------------------------------------------ */

            // Create chat item
            const div = document.createElement("div");
            div.classList.add("history-item");

            // Highlight currently active chat
            if (chat[0] === currentChatId) {

                div.classList.add("active");

            }

            // Create chat title
            const titleSpan = document.createElement("span");
            titleSpan.textContent = chat[1];

            // Create delete button
            const deleteBtn = document.createElement("button");
            deleteBtn.textContent = "🗑️";

            /*
               Prevent opening the chat
               when clicking Delete button.
            */
            deleteBtn.onclick = async (e) => {

                e.stopPropagation();

                await deleteChat(chat[0]);

            };

            // Add title & delete button
            div.appendChild(titleSpan);
            div.appendChild(deleteBtn);

            // Open chat when clicked
            div.onclick = () => openChat(chat[0]);

            // Add chat item into sidebar
            box.appendChild(div);

        });

    }

    catch (err) {

        console.error("Load chats error:", err);

    }

}


/* ============================================================
                  FUNCTION : newChat()
===============================================================

Purpose:
Creates a new chat session and clears the chat window.

Workflow:
1. Create new chat.
2. Store chat ID.
3. Clear previous messages.
4. Reload chat history.

API Endpoint:
POST /new-chat

=============================================================== */

async function newChat() {

    try {

        // Create a new chat session
        const res = await fetch("/new-chat", {

            method: "POST"

        });

        // Convert response into JSON
        const data = await res.json();

        // Save newly created chat ID
        currentChatId = data.chat_id;

        // Clear chat window
        document.getElementById("chat-box").innerHTML = "";

        // Refresh sidebar
        await loadChats();

    }

    catch (err) {

        console.error("New chat error:", err);

    }

}


/* ============================================================
                 FUNCTION : openChat()
===============================================================

Purpose:
Loads all previous messages of a selected chat.

Workflow:
1. Save selected chat ID.
2. Request chat messages.
3. Clear chat window.
4. Display previous messages.

API Endpoint:
GET /chat/<chatId>

Parameter:
chatId -> Selected chat ID.

=============================================================== */
async function openChat(chatId) {

    // Store active chat ID
    currentChatId = chatId;

    try {

        // Request chat messages from backend
        const res = await fetch(`/chat/${chatId}`);

        // Check if server returned an error
        if (!res.ok) {

            throw new Error("Failed to load chat messages");

        }

        // Convert response into JSON
        const data = await res.json();

        // Get chat window
        const box = document.getElementById("chat-box");

        // Clear previous messages
        box.innerHTML = "";

        // Display all previous messages
        (data.messages || []).forEach(m => {

            /* -------------------------------
               Database Column Mapping

               m[0] = Sender (user / bot)
               m[1] = Message Text

            -------------------------------- */

            addMessage(m[1], m[0]);

        });

        // Wait until chat history is fully refreshed
        await loadChats();

    }

    catch (err) {

        console.error("Open chat error:", err);

    }

}


/* ============================================================
                FUNCTION : deleteChat()
===============================================================

Purpose:
Deletes a selected chat session.

Workflow:
1. Send DELETE request.
2. Remove current chat if deleted.
3. Clear chat window.
4. Reload chat history.

API Endpoint:
DELETE /delete-chat/<chatId>

Parameter:
chatId -> Selected chat ID.

=============================================================== */

async function deleteChat(chatId) {

    try {

        // Send delete request
        const res = await fetch(`/delete-chat/${chatId}`, {

            method: "DELETE"

        });

        // Convert response into JSON
        const data = await res.json();

        // Stop if deletion failed
        if (!res.ok || data.error) {

            console.error("Failed to delete chat");

            return;

        }

        // If active chat is deleted
        if (currentChatId === chatId) {

            currentChatId = null;

            // Clear chat window
            document.getElementById("chat-box").innerHTML = "";

        }

        // Reload sidebar
        await loadChats();

    }

    catch (err) {

        console.error("Delete chat error:", err);

    }

}




/* ============================================================
                PART 3 : MESSAGE MANAGEMENT
===============================================================

Purpose:
This section handles all message-related operations
between the user and the AI chatbot.

Functions Included:
1. sendMessage()
   - Sends the user's message to the backend.
   - Receives the AI response.
   - Displays both messages in the chat window.

2. addMessage()
   - Creates and displays a message bubble.
   - Automatically scrolls to the latest message.

=============================================================== */


/* ============================================================
                  FUNCTION : sendMessage()
===============================================================

Purpose:
Sends the user's message to the Flask backend and
displays the AI chatbot's response.

Workflow:
1. Read user input.
2. Validate input.
3. Create a new chat if none exists.
4. Display the user's message.
5. Send message to backend.
6. Receive AI response.
7. Display AI response.
8. Refresh chat history.

API Endpoint:
POST /chat

=============================================================== */
async function sendMessage() {

    // Get input field
    const input = document.getElementById("user-input");

    // Remove extra spaces
    const text = input.value.trim();

    // Stop if input is empty
    if (!text) return;

    // Automatically create a new chat if needed
    if (!currentChatId) {

        await newChat();

    }

    // Display user's message immediately
    addMessage(text, "user");

    // Clear input field
    input.value = "";

    try {

        // Send message to backend
        const res = await fetch("/chat", {

            method: "POST",

            headers: {

                "Content-Type": "application/json"

            },

            body: JSON.stringify({

                message: text,
                chat_id: currentChatId

            })

        });

        // Check if server returned an error
        if (!res.ok) {

            throw new Error("Server Error");

        }

        // Convert response into JSON
        const data = await res.json();

        // Display chatbot reply
        if (data.reply) {

            addMessage(data.reply, "bot");

        }

        // Wait until chat history is fully refreshed
        await loadChats();

    }

    catch (err) {

        console.error("Send message error:", err);

    }

}

/* ============================================================
                  FUNCTION : addMessage()
===============================================================

Purpose:
Creates a message bubble and displays it inside
the chat window.

Workflow:
1. Create a new message element.
2. Apply message styling.
3. Insert message into chat box.
4. Automatically scroll to the latest message.

Parameters:
text -> Message content.
type -> Message sender ("user" or "bot").

=============================================================== */

function addMessage(text, type) {

    // Get chat container
    const box = document.getElementById("chat-box");

    // Create message element
    const div = document.createElement("div");

    // Apply CSS classes
    div.classList.add("message", type);

    // Set message text
    div.textContent = text;

    // Add message to chat window
    box.appendChild(div);

    // Automatically scroll to the latest message
    box.scrollTop = box.scrollHeight;

}






/* ============================================================
                 PART 4 : EVENT HANDLERS
===============================================================

Purpose:
This section handles events that occur automatically
when the page loads or when the user interacts with
the chatbot interface.

Functions Included:
1. window.onload
   - Loads chat history.
   - Opens the most recent chat.
   - Creates a new chat if none exist.

2. DOMContentLoaded
   - Enables Enter key support for sending messages.

=============================================================== */


/* ============================================================
                EVENT : window.onload
===============================================================

Purpose:
Runs automatically after the webpage has finished
loading.

Workflow:
1. Load all chat sessions.
2. Request chat list.
3. Open the latest chat if available.
4. Otherwise create a new chat session.

=============================================================== */

window.onload = async function () {

    try {

        // Load chat history
        await loadChats();

        // Request chat list from backend
        const res = await fetch("/chats");

        // Check if server returned an error
        if (!res.ok) {

            throw new Error("Failed to load chats");

        }

        // Convert response into JSON
        const data = await res.json();

        // Open latest chat if available
        if (data.chats && data.chats.length > 0) {

            currentChatId = data.chats[0][0];

            await openChat(currentChatId);

        }

        // Otherwise create a new chat
        else {

            await newChat();

        }

    }

    catch (err) {

        console.error("Initial load error:", err);

    }

};


/* ============================================================
            EVENT : DOMContentLoaded
===============================================================

Purpose:
Adds keyboard support for sending messages.

Workflow:
1. Wait until HTML is loaded.
2. Get the message input field.
3. Listen for keyboard events.
4. Pressing Enter sends the message.

=============================================================== */

document.addEventListener("DOMContentLoaded", function () {

    // Get message input field
    const input = document.getElementById("user-input");

    // Stop if input field doesn't exist
    if (!input) return;

    // Listen for keyboard events
    input.addEventListener("keydown", function (event) {

        // Send message when Enter is pressed
        if (event.key === "Enter") {

            event.preventDefault();

            sendMessage();

        }

    });

});




/* ============================================================
                 PART 5 : AUTHENTICATION
===============================================================

Purpose:
This section handles authentication-related operations.

Functions Included:
1. logout()
   - Ends the current user session.
   - Redirects the user to the login page.

=============================================================== */


/* ============================================================
                  FUNCTION : logout()
===============================================================

Purpose:
Logs out the currently logged-in user by redirecting
them to the backend logout route.

Workflow:
1. Redirect user to the logout endpoint.
2. Backend clears the current session.
3. User is redirected to the login page.

Route:
GET /logout

=============================================================== */

function logout() {

    // Redirect user to logout route
    window.location.href = "/logout";

}


/* ============================================================
                FUNCTION : toggleTheme()
=============================================================== */

function toggleTheme(){

    document.body.classList.toggle("dark-mode");

    const btn = document.getElementById("theme-btn");

    if(document.body.classList.contains("dark-mode")){

        btn.textContent = "🌤️ Light Mode";

    }

    else{

        btn.textContent = " 🌌 Dark Mode";

    }

}