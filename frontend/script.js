const API_BASE = "";
const $ = (id) => document.getElementById(id);

const welcome = $("welcome");
const messages = $("messages");
const input = $("questionInput");
const sendBtn = $("sendBtn");
const syncBtn = $("syncBtn");
const syncBtnSecondary = $("syncBtnSecondary");

let conversationHistory = [];

function toast(message) {
    const el = $("toast");
    el.textContent = message;
    el.classList.add("show");
    setTimeout(() => el.classList.remove("show"), 3200);
}

async function checkHealth() {
    try {
        const response = await fetch(`${API_BASE}/health`);
        if (!response.ok) throw new Error("API unavailable");
        $("healthDot").classList.add("online");
        $("healthText").textContent = "Connected";
    } catch {
        $("healthDot").classList.remove("online");
        $("healthText").textContent = "API offline";
    }
}

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, char => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;",
        '"': "&quot;", "'": "&#39;"
    })[char]);
}

function addMessage(role, text, sources = []) {
    welcome.classList.add("hidden");

    const wrapper = document.createElement("div");
    wrapper.className = `message ${role}`;

    if (role === "assistant") {
        const sourceHTML = sources.length
            ? `<div class="sources"><div class="sources-title">◈ SOURCES · ${sources.length}</div>
                ${sources.map(source =>
                    `<span class="source-chip">▤ ${escapeHTML(source.file_name)} · chunk ${source.chunk_id}</span>`
                ).join("")}</div>`
            : "";

        wrapper.innerHTML = `
            <div class="message-avatar">H</div>
            <div class="message-content">
                <div class="message-label">HIGHWATCH AI</div>
                <div class="message-text">${escapeHTML(text)}</div>
                ${sourceHTML}
            </div>`;
    } else {
        wrapper.innerHTML = `
            <div class="message-content">
                <div class="message-text">${escapeHTML(text)}</div>
            </div>`;
    }

    messages.appendChild(wrapper);
    wrapper.scrollIntoView({ behavior: "smooth", block: "end" });
}

function showTyping() {
    const wrapper = document.createElement("div");
    wrapper.className = "message";
    wrapper.id = "typingIndicator";
    wrapper.innerHTML = `
        <div class="message-avatar">H</div>
        <div class="message-content">
            <div class="message-label">HIGHWATCH AI</div>
            <div class="typing">✳ Searching your knowledge...</div>
        </div>`;
    messages.appendChild(wrapper);
    wrapper.scrollIntoView({ behavior: "smooth", block: "end" });
}

async function askQuestion(question) {
    const cleaned = question.trim();
    if (cleaned.length < 2) return;

    input.value = "";
    input.style.height = "auto";
    addMessage("user", cleaned);
    conversationHistory.push(cleaned);
    renderHistory();
    sendBtn.disabled = true;
    showTyping();

    try {
        const response = await fetch(`${API_BASE}/ask`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question: cleaned, top_k: 5 })
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.detail || "Could not get an answer.");
        }

        $("typingIndicator")?.remove();
        addMessage("assistant", data.answer, data.sources || []);
    } catch (error) {
        $("typingIndicator")?.remove();
        addMessage("assistant", `I couldn't complete that request. ${error.message}`);
        toast("Unable to reach the AI service.");
    } finally {
        sendBtn.disabled = false;
        input.focus();
    }
}

function renderHistory() {
    const list = $("historyList");
    if (!conversationHistory.length) {
        list.innerHTML = '<div class="history-empty">Your conversations will appear here.</div>';
        return;
    }
    list.innerHTML = conversationHistory.slice(-8).reverse().map(item =>
        `<div class="history-item" title="${escapeHTML(item)}">${escapeHTML(item)}</div>`
    ).join("");
}

async function syncDrive() {
    const buttons = [syncBtn, syncBtnSecondary, $("emptySyncBtn")].filter(Boolean);
    buttons.forEach(button => {
        button.disabled = true;
        button.dataset.original = button.textContent;
        button.textContent = "↻ Syncing...";
    });

    toast("Connecting to Google Drive and indexing documents...");

    try {
        const response = await fetch(`${API_BASE}/sync-drive`, { method: "POST" });
        const data = await response.json();

        if (!response.ok) throw new Error(data.detail || "Drive sync failed.");

        $("fileCount").textContent = data.drive_files_downloaded ?? "—";
        $("indexedCount").textContent = data.documents_processed ?? "—";
        $("chunkCount").textContent = data.chunks_indexed ?? "—";

        toast(`Sync complete · ${data.documents_processed} documents indexed`);
    } catch (error) {
        toast(error.message);
    } finally {
        buttons.forEach(button => {
            button.disabled = false;
            button.textContent = button.dataset.original || "↻ Sync Drive";
        });
        checkHealth();
    }
}

function switchView(view) {
    const isDocs = view === "documents";
    $("chatView").classList.toggle("hidden", isDocs);
    $("documentsView").classList.toggle("hidden", !isDocs);
    $("pageName").textContent = isDocs ? "Document library" : "AI Assistant";
    document.querySelectorAll(".nav-item").forEach(button => {
        button.classList.toggle("active", button.dataset.view === view);
    });
    $("sidebar").classList.remove("open");
}

sendBtn.addEventListener("click", () => askQuestion(input.value));

input.addEventListener("keydown", event => {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        askQuestion(input.value);
    }
});

input.addEventListener("input", () => {
    input.style.height = "auto";
    input.style.height = `${Math.min(input.scrollHeight, 130)}px`;
});

document.querySelectorAll(".suggestion").forEach(button => {
    button.addEventListener("click", () => askQuestion(button.dataset.question));
});

document.querySelectorAll(".nav-item").forEach(button => {
    button.addEventListener("click", () => switchView(button.dataset.view));
});

$("newChatBtn").addEventListener("click", () => {
    messages.innerHTML = "";
    welcome.classList.remove("hidden");
    conversationHistory = [];
    renderHistory();
    input.focus();
    switchView("chat");
});

[syncBtn, syncBtnSecondary, $("emptySyncBtn")].filter(Boolean)
    .forEach(button => button.addEventListener("click", syncDrive));

$("menuBtn").addEventListener("click", () => $("sidebar").classList.toggle("open"));

checkHealth();
