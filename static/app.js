/* ═══════════════════════════════════════════════════════════════════
   Gmail Smart Cleaner — Dashboard JavaScript
   ═══════════════════════════════════════════════════════════════════ */

// ── Boot ────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
    checkAuth();
    loadTasks();
    loadLastStats();
});


// ── Auth Check ──────────────────────────────────────────────────────

async function checkAuth() {
    const dot = document.querySelector("#authBadge .dot");
    const text = document.getElementById("authText");

    try {
        const res = await fetch("/api/auth");
        const data = await res.json();

        if (data.authenticated) {
            dot.className = "dot dot--ok";
            text.textContent = "Connected";
        } else {
            dot.className = "dot dot--fail";
            text.textContent = "Not authenticated";
        }
    } catch {
        dot.className = "dot dot--fail";
        text.textContent = "Server offline";
    }
}


// ── Run Cleaner ─────────────────────────────────────────────────────

async function runCleaner() {
    const btn = document.getElementById("runBtn");
    const overlay = document.getElementById("progressOverlay");
    const days = parseInt(document.getElementById("daysInput").value) || 15;

    btn.disabled = true;
    overlay.classList.add("active");

    try {
        const res = await fetch("/api/run", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ days }),
        });

        const stats = await res.json();
        renderStats(stats);
        renderSavedEmails(stats.important_emails || []);
        renderErrors(stats.errors || []);
        loadTasks();   // refresh tasks panel
    } catch (err) {
        renderErrors([`Request failed: ${err.message}`]);
    } finally {
        btn.disabled = false;
        overlay.classList.remove("active");
    }
}


// ── Load Last Stats ─────────────────────────────────────────────────

async function loadLastStats() {
    try {
        const res = await fetch("/api/stats");
        const data = await res.json();
        if (data.emails_scanned !== undefined) {
            renderStats(data);
            renderSavedEmails(data.important_emails || []);
            renderErrors(data.errors || []);
        }
    } catch {
        // No previous run — that's fine
    }
}


// ── Render Stat Cards ───────────────────────────────────────────────

function renderStats(stats) {
    const map = {
        statScanned: stats.emails_scanned,
        statDeleted: stats.emails_deleted,
        statSpam:    stats.spam_deleted,
        statEvents:  stats.events_added,
        statTasks:   stats.tasks_added,
    };

    for (const [id, value] of Object.entries(map)) {
        const el = document.getElementById(id);
        animateCount(el, value);
        // Trigger pop animation
        const card = el.closest(".stat-card");
        card.classList.remove("pop");
        void card.offsetWidth; // reflow
        card.classList.add("pop");
    }

    const ts = document.getElementById("timestamp");
    ts.textContent = stats.timestamp ? `Last run: ${stats.timestamp}` : "";
}


function animateCount(el, target) {
    const duration = 600;
    const start = parseInt(el.textContent) || 0;
    const diff = target - start;
    if (diff === 0) { el.textContent = target; return; }

    const startTime = performance.now();

    function tick(now) {
        const elapsed = now - startTime;
        const progress = Math.min(elapsed / duration, 1);
        // ease-out
        const eased = 1 - Math.pow(1 - progress, 3);
        el.textContent = Math.round(start + diff * eased);
        if (progress < 1) requestAnimationFrame(tick);
    }

    requestAnimationFrame(tick);
}


// ── Render Saved Emails ─────────────────────────────────────────────

function renderSavedEmails(emails) {
    const container = document.getElementById("savedList");
    const badge = document.getElementById("savedCount");
    badge.textContent = emails.length;

    if (emails.length === 0) {
        container.innerHTML = `<p class="empty-state">No important emails found this run.</p>`;
        return;
    }

    const catIcons = { meeting: "📞", event: "🎪", job: "💼" };

    container.innerHTML = emails.map(e => `
        <div class="saved-item">
            <div class="saved-item__cat saved-item__cat--${e.category}">
                ${catIcons[e.category] || "📧"}
            </div>
            <div class="saved-item__info">
                <div class="saved-item__subject" title="${escapeHtml(e.subject)}">${escapeHtml(e.subject)}</div>
                <div class="saved-item__meta">${escapeHtml(e.from)} · ${e.category}</div>
                <div class="saved-item__dest">→ ${e.saved_to}</div>
            </div>
        </div>
    `).join("");
}


// ── Load & Render Tasks ─────────────────────────────────────────────

async function loadTasks() {
    const container = document.getElementById("tasksList");

    try {
        const res = await fetch("/api/tasks");
        const data = await res.json();
        const tasks = data.tasks || [];

        if (tasks.length === 0) {
            container.innerHTML = `<p class="empty-state">No tasks found.</p>`;
            return;
        }

        container.innerHTML = tasks.map(t => {
            const done = t.status === "completed";
            return `
                <div class="task-item">
                    <div class="task-item__check ${done ? "done" : ""}">
                        ${done ? "✓" : ""}
                    </div>
                    <div class="task-item__title ${done ? "done" : ""}" title="${escapeHtml(t.title)}">
                        ${escapeHtml(t.title)}
                    </div>
                </div>
            `;
        }).join("");
    } catch {
        container.innerHTML = `<p class="empty-state">Could not load tasks.</p>`;
    }
}


// ── Render Errors ───────────────────────────────────────────────────

function renderErrors(errors) {
    const section = document.getElementById("errorsSection");
    const list = document.getElementById("errorsList");

    if (!errors || errors.length === 0) {
        section.style.display = "none";
        return;
    }

    section.style.display = "block";
    list.innerHTML = errors.map(e => `<li>${escapeHtml(e)}</li>`).join("");
}


// ── Utility ─────────────────────────────────────────────────────────

function escapeHtml(str) {
    if (!str) return "";
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
}
