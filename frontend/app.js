// ==================== Global Variables ====================

const API_BASE_URL = "http://localhost:8001";
let sessionId = null;
let conversationHistory = [];

// ==================== Initialization ====================

document.addEventListener("DOMContentLoaded", () => {
    initializeSession();
    setupEventListeners();
    loadConversationHistory();
});

function initializeSession() {
    // Generate or retrieve session ID from localStorage
    sessionId = localStorage.getItem("sessionId");
    if (!sessionId) {
        sessionId = generateSessionId();
        localStorage.setItem("sessionId", sessionId);
    }
    document.getElementById("sessionId").textContent = sessionId.substring(0, 8) + "...";
}

function generateSessionId() {
    return `session_${Date.now()}_${Math.random().toString(36).substring(2, 9)}`;
}

function setupEventListeners() {
    const chatForm = document.getElementById("chatForm");
    const messageInput = document.getElementById("messageInput");
    const newChatBtn = document.getElementById("newChatBtn");

    chatForm.addEventListener("submit", handleSendMessage);
    messageInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            handleSendMessage(e);
        }
    });
    newChatBtn.addEventListener("click", startNewChat);
}

// ==================== Message Handling ====================

async function handleSendMessage(e) {
    e.preventDefault();

    const messageInput = document.getElementById("messageInput");
    const message = messageInput.value.trim();

    if (!message) return;

    // Display user message
    displayMessage(message, "user");

    // Clear input
    messageInput.value = "";
    messageInput.focus();

    // Show loading indicator
    const loadingIndicator = document.getElementById("loadingIndicator");
    loadingIndicator.style.display = "flex";

    try {
        // Send message to backend
        const response = await sendChatMessage(message);

        // Display assistant response
        displayMessage(response.reply, "assistant", {
            tokensUsed: response.tokens_used,
            retrievedChunks: response.retrieved_chunks,
            similarityScores: response.similarity_scores,
        });

        // Store in history
        conversationHistory.push({ role: "user", content: message });
        conversationHistory.push({ role: "assistant", content: response.reply });
        saveConversationHistory();
    } catch (error) {
        console.error("Error sending message:", error);
        displayMessage(
            `Error: ${error.message}`,
            "assistant",
            { error: true }
        );
    } finally {
        loadingIndicator.style.display = "none";
    }
}

async function sendChatMessage(message) {
    const response = await fetch(`${API_BASE_URL}/api/chat`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({
            session_id: sessionId,
            message: message,
        }),
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || "Failed to send message");
    }

    return await response.json();
}

function displayMessage(content, role, metadata = {}) {
    const chatMessages = document.getElementById("chatMessages");

    // Remove welcome message if this is the first message
    const welcomeMessage = chatMessages.querySelector(".welcome-message");
    if (welcomeMessage && conversationHistory.length === 0) {
        welcomeMessage.remove();
    }

    // Create message element
    const messageDiv = document.createElement("div");
    messageDiv.className = `message ${role}`;

    const contentDiv = document.createElement("div");
    contentDiv.className = "message-content";
    contentDiv.innerHTML = escapeHtml(content);

    messageDiv.appendChild(contentDiv);

    // Add metadata if available
    if (metadata && Object.keys(metadata).length > 0) {
        const metadataDiv = document.createElement("div");
        metadataDiv.className = "message-metadata";

        if (metadata.retrievedChunks !== undefined) {
            metadataDiv.innerHTML += `📚 Retrieved: ${metadata.retrievedChunks} chunks`;
            if (
                metadata.similarityScores &&
                metadata.similarityScores.length > 0
            ) {
                const avgScore = (
                    metadata.similarityScores.reduce((a, b) => a + b, 0) /
                    metadata.similarityScores.length
                ).toFixed(2);
                metadataDiv.innerHTML += ` | 📊 Avg. Similarity: ${avgScore}`;
            }
        }

        if (metadata.tokensUsed) {
            metadataDiv.innerHTML += ` | 🔤 Tokens: ${metadata.tokensUsed}`;
        }

        if (metadata.error) {
            metadataDiv.style.color = "var(--error-color)";
        }

        if (metadataDiv.innerHTML) {
            messageDiv.appendChild(metadataDiv);
        }
    }

    chatMessages.appendChild(messageDiv);

    // Auto-scroll to bottom
    setTimeout(() => {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }, 0);
}

// ==================== Session Management ====================

function startNewChat() {
    // Confirm before clearing
    if (
        conversationHistory.length > 0 &&
        !confirm("Clear chat history and start a new conversation?")
    ) {
        return;
    }

    // Clear conversation
    conversationHistory = [];
    localStorage.removeItem("conversationHistory_" + sessionId);

    // Create new session
    sessionId = generateSessionId();
    localStorage.setItem("sessionId", sessionId);
    document.getElementById("sessionId").textContent = sessionId.substring(0, 8) + "...";

    // Clear chat display
    const chatMessages = document.getElementById("chatMessages");
    chatMessages.innerHTML = `
        <div class="welcome-message">
            <h2>Welcome to TRUEAILAB Assistant</h2>
            <p>Ask me questions about the topics in our knowledge base. I'll search for relevant information and provide grounded answers.</p>
            <div class="tips">
                <h3>Tips:</h3>
                <ul>
                    <li>Ask specific questions for better results</li>
                    <li>Your conversation history is maintained during this session</li>
                    <li>Each answer is based on retrieved context from our knowledge base</li>
                </ul>
            </div>
        </div>
    `;

    // Focus on input
    document.getElementById("messageInput").focus();
}

// ==================== Conversation History ====================

function saveConversationHistory() {
    localStorage.setItem(
        "conversationHistory_" + sessionId,
        JSON.stringify(conversationHistory)
    );
}

function loadConversationHistory() {
    const saved = localStorage.getItem("conversationHistory_" + sessionId);
    if (saved) {
        conversationHistory = JSON.parse(saved);
        // Display previous messages
        const chatMessages = document.getElementById("chatMessages");
        if (conversationHistory.length > 0) {
            chatMessages.innerHTML = "";
            conversationHistory.forEach((msg) => {
                displayMessage(msg.content, msg.role);
            });
        }
    }
}

// ==================== Modal Functions ====================

function showInfo() {
    document.getElementById("infoModal").style.display = "flex";
}

function closeInfo() {
    document.getElementById("infoModal").style.display = "none";
}

// Close modal when clicking outside
window.addEventListener("click", (e) => {
    const modal = document.getElementById("infoModal");
    if (e.target === modal) {
        modal.style.display = "none";
    }
});

// ==================== Utility Functions ====================

function escapeHtml(text) {
    const map = {
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;",
    };
    return text.replace(/[&<>"']/g, (m) => map[m]);
}

// ==================== Error Handling ====================

window.addEventListener("error", (event) => {
    console.error("Global error:", event.error);
});

window.addEventListener("unhandledrejection", (event) => {
    console.error("Unhandled promise rejection:", event.reason);
});
