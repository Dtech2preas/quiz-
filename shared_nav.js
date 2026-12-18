(() => {
    function initSharedNav() {
        if (document.getElementById("dtech-nav-drawer")) return;

        if (!document.getElementById("dtech-shared-nav-style")) {
            const style = document.createElement("style");
            style.id = "dtech-shared-nav-style";
            style.textContent = `
                #hamburger-menu {
                    width: 40px !important;
                    height: 40px !important;
                    display: inline-flex !important;
                    flex-direction: column !important;
                    justify-content: center !important;
                    align-items: center !important;
                    gap: 5px !important;
                    border-radius: 10px !important;
                    cursor: pointer !important;
                    background: rgba(255, 255, 255, 0.06) !important;
                    border: 1px solid rgba(255, 255, 255, 0.12) !important;
                    padding: 0 !important;
                    flex-shrink: 0 !important;
                    transition: background 0.18s ease, border-color 0.18s ease !important;
                }
                #hamburger-menu:hover {
                    background: rgba(255, 255, 255, 0.12) !important;
                    border-color: rgba(56, 189, 248, 0.45) !important;
                }
                #hamburger-menu div {
                    width: 20px !important;
                    height: 2px !important;
                    background: #f8fafc !important;
                    border-radius: 2px !important;
                    margin: 0 !important;
                }
                #nav-menu {
                    display: none !important;
                }
                #dtech-nav-backdrop {
                    position: fixed;
                    inset: 0;
                    background: rgba(2, 6, 23, 0.65);
                    backdrop-filter: blur(4px);
                    -webkit-backdrop-filter: blur(4px);
                    z-index: 9998;
                    opacity: 0;
                    pointer-events: none;
                    transition: opacity 0.22s ease;
                }
                #dtech-nav-backdrop.open {
                    opacity: 1;
                    pointer-events: auto;
                }
                #dtech-nav-drawer {
                    position: fixed;
                    top: 0;
                    left: 0;
                    height: 100dvh;
                    width: min(300px, 85vw);
                    background: linear-gradient(180deg, #0f172a 0%, #090d16 100%);
                    border-right: 1px solid rgba(148, 163, 184, 0.18);
                    box-shadow: 12px 0 36px rgba(0, 0, 0, 0.55);
                    z-index: 9999;
                    display: flex;
                    flex-direction: column;
                    transform: translateX(-104%);
                    transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1);
                    font-family: 'Inter', system-ui, -apple-system, sans-serif;
                    color: #f8fafc;
                    box-sizing: border-box;
                }
                #dtech-nav-drawer.open {
                    transform: translateX(0);
                }
                .dtech-nav-header {
                    display: flex;
                    align-items: center;
                    justify-content: space-between;
                    gap: 0.75rem;
                    padding: 1rem 1rem 0.9rem;
                    border-bottom: 1px solid rgba(148, 163, 184, 0.14);
                }
                .dtech-nav-brand {
                    display: flex;
                    align-items: center;
                    gap: 0.7rem;
                    min-width: 0;
                }
                .dtech-nav-brand img {
                    width: 32px;
                    height: 32px;
                    object-fit: contain;
                    border-radius: 8px;
                    flex-shrink: 0;
                }
                .dtech-nav-title {
                    font-size: 0.95rem;
                    font-weight: 700;
                    color: #f8fafc;
                    line-height: 1.2;
                }
                .dtech-nav-user {
                    font-size: 0.74rem;
                    color: #94a3b8;
                    white-space: nowrap;
                    overflow: hidden;
                    text-overflow: ellipsis;
                    margin-top: 2px;
                }
                .dtech-nav-close {
                    width: 32px;
                    height: 32px;
                    border-radius: 8px;
                    border: 1px solid rgba(148, 163, 184, 0.2);
                    background: rgba(255, 255, 255, 0.04);
                    color: #cbd5e1;
                    font-size: 1rem;
                    line-height: 1;
                    cursor: pointer;
                    display: inline-flex;
                    align-items: center;
                    justify-content: center;
                    flex-shrink: 0;
                }
                .dtech-nav-close:hover {
                    background: rgba(255, 255, 255, 0.1);
                    color: #ffffff;
                }
                .dtech-nav-body {
                    flex: 1;
                    overflow-y: auto;
                    padding: 0.75rem 0.75rem 1rem;
                }
                .dtech-nav-section-label {
                    font-size: 0.68rem;
                    font-weight: 700;
                    text-transform: uppercase;
                    letter-spacing: 1.2px;
                    color: #64748b;
                    padding: 0.55rem 0.65rem 0.3rem;
                    margin-top: 0.25rem;
                }
                .dtech-nav-link {
                    display: flex;
                    align-items: center;
                    gap: 0.75rem;
                    padding: 0.62rem 0.85rem;
                    border-radius: 10px;
                    color: #cbd5e1;
                    text-decoration: none;
                    font-size: 0.9rem;
                    font-weight: 500;
                    border-left: 3px solid transparent;
                    transition: background 0.16s ease, color 0.16s ease;
                    margin-bottom: 2px;
                }
                .dtech-nav-link:hover {
                    background: rgba(255, 255, 255, 0.06);
                    color: #f8fafc;
                }
                .dtech-nav-link.active {
                    background: rgba(56, 189, 248, 0.14);
                    color: #38bdf8;
                    border-left: 3px solid #38bdf8;
                    font-weight: 600;
                }
                .dtech-nav-icon {
                    width: 20px;
                    text-align: center;
                    font-size: 1rem;
                    flex-shrink: 0;
                }
                .dtech-nav-footer {
                    padding: 0.75rem;
                    border-top: 1px solid rgba(148, 163, 184, 0.14);
                }
                .dtech-nav-logout {
                    width: 100%;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    gap: 0.55rem;
                    padding: 0.65rem 0.9rem;
                    border-radius: 10px;
                    border: 1px solid rgba(248, 113, 113, 0.35);
                    background: rgba(239, 68, 68, 0.12);
                    color: #fca5a5;
                    font-size: 0.88rem;
                    font-weight: 600;
                    cursor: pointer;
                    transition: background 0.16s ease, color 0.16s ease;
                }
                .dtech-nav-logout:hover {
                    background: rgba(239, 68, 68, 0.22);
                    color: #fecaca;
                }
            `;
            document.head.appendChild(style);
        }

        const username = localStorage.getItem("username") || "Learner";
        const rawGrade = localStorage.getItem("user_grade") || "";
        const gradeLabel = rawGrade ? rawGrade.replace(/grade/i, "Grade ") : "South Africa";
        const currentFile = (window.location.pathname.split("/").pop() || "dashboard.html").toLowerCase();
        const activeTarget =
            currentFile === "bullet_settings.html" ? "bullet.html" :
            currentFile === "quiz.html" ? "subjects.html" :
            currentFile;

        const sections = [
            {
                label: "Learn & Compete",
                items: [
                    { href: "dashboard.html", icon: "🏠", text: "Dashboard" },
                    { href: "subjects.html", icon: "📝", text: "Take a Quiz" },
                    { href: "bullet.html", icon: "⚡", text: "Bullet Arena" },
                    { href: "weekly_quiz.html", icon: "📅", text: "Weekly Exam" }
                ]
            },
            {
                label: "Rankings & Awards",
                items: [
                    { href: "hall_of_fame.html", icon: "🏆", text: "Hall of Fame" },
                    { href: "bullet_leaderboard.html", icon: "⚡", text: "Bullet Rankings" },
                    { href: "leaderboard.html", icon: "📊", text: "Grade Leaderboards" },
                    { href: "global_leaderboard.html", icon: "🌍", text: "Global Leaderboard" },
                    { href: "stats.html", icon: "📈", text: "Detailed Stats" }
                ]
            },
            {
                label: "Account & More",
                items: [
                    { href: "store.html", icon: "🛍️", text: "Store" },
                    { href: "profile.html", icon: "👤", text: "Profile & Settings" },
                    { href: "ecosystem.html", icon: "🌐", text: "D-TECH Ecosystem" }
                ]
            }
        ];

        const backdrop = document.createElement("div");
        backdrop.id = "dtech-nav-backdrop";

        const drawer = document.createElement("aside");
        drawer.id = "dtech-nav-drawer";
        drawer.setAttribute("aria-label", "Main navigation");

        const header = document.createElement("div");
        header.className = "dtech-nav-header";
        header.innerHTML = `
            <div class="dtech-nav-brand">
                <img src="logo.png" alt="D-TECH Logo">
                <div style="min-width:0;">
                    <div class="dtech-nav-title">D-TECH Quiz</div>
                    <div class="dtech-nav-user" id="dtechNavUserMeta"></div>
                </div>
            </div>
            <button type="button" class="dtech-nav-close" aria-label="Close menu">✕</button>
        `;
        header.querySelector("#dtechNavUserMeta").textContent = `@${username} · ${gradeLabel}`;

        const body = document.createElement("div");
        body.className = "dtech-nav-body";
        sections.forEach(sec => {
            const labelEl = document.createElement("div");
            labelEl.className = "dtech-nav-section-label";
            labelEl.textContent = sec.label;
            body.appendChild(labelEl);

            sec.items.forEach(item => {
                const a = document.createElement("a");
                a.className = "dtech-nav-link" + (activeTarget === item.href ? " active" : "");
                a.href = item.href;
                a.innerHTML = `<span class="dtech-nav-icon">${item.icon}</span><span>${item.text}</span>`;
                body.appendChild(a);
            });
        });

        const footer = document.createElement("div");
        footer.className = "dtech-nav-footer";
        const logoutBtn = document.createElement("button");
        logoutBtn.type = "button";
        logoutBtn.className = "dtech-nav-logout";
        logoutBtn.innerHTML = `<span>🚪</span><span>Logout</span>`;
        logoutBtn.addEventListener("click", () => {
            localStorage.clear();
            window.location.href = "login.html";
        });
        footer.appendChild(logoutBtn);

        drawer.appendChild(header);
        drawer.appendChild(body);
        drawer.appendChild(footer);

        document.body.appendChild(backdrop);
        document.body.appendChild(drawer);

        function openDrawer() {
            drawer.classList.add("open");
            backdrop.classList.add("open");
            document.body.style.overflow = "hidden";
        }

        function closeDrawer() {
            drawer.classList.remove("open");
            backdrop.classList.remove("open");
            document.body.style.overflow = "";
        }

        const oldHamburger = document.getElementById("hamburger-menu");
        if (oldHamburger && oldHamburger.parentNode) {
            const freshHamburger = oldHamburger.cloneNode(true);
            freshHamburger.setAttribute("role", "button");
            freshHamburger.setAttribute("tabindex", "0");
            freshHamburger.setAttribute("aria-label", "Open navigation menu");
            oldHamburger.parentNode.replaceChild(freshHamburger, oldHamburger);

            freshHamburger.addEventListener("click", (e) => {
                e.preventDefault();
                e.stopPropagation();
                openDrawer();
            });
            freshHamburger.addEventListener("keydown", (e) => {
                if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    openDrawer();
                }
            });
        }

        backdrop.addEventListener("click", closeDrawer);
        header.querySelector(".dtech-nav-close").addEventListener("click", closeDrawer);
        document.addEventListener("keydown", (e) => {
            if (e.key === "Escape" && drawer.classList.contains("open")) {
                closeDrawer();
            }
        });
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", initSharedNav);
    } else {
        initSharedNav();
    }
})();
