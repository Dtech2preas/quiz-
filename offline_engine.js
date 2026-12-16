var API_URL = 'https://billowing-hall-4748.nakiaklocko57.workers.dev';

window.getAuthHeaders = async function(extra = {}) {
    const headers = { ...extra };
    let token = localStorage.getItem('auth_token');
    if (!token && window.firebaseAuthHelpers && typeof window.firebaseAuthHelpers.getIdToken === 'function') {
        try {
            token = await window.firebaseAuthHelpers.getIdToken();
        } catch (_) {}
    }
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }
    return headers;
};
// Utility snippet to trigger dataset caching manually (e.g. from dashboard)
function _getOrCreateCachingBanner() {
    let banner = document.getElementById('caching-progress-banner');
    if (!banner) {
        const bannerHtml = `
            <div id="caching-progress-banner" style="position: fixed; top: 0; left: 0; width: 100%; background: #2d3748; color: #fff; padding: 10px; z-index: 10000; box-shadow: 0 2px 4px rgba(0,0,0,0.3); text-align: center; border-bottom: 1px solid #4a5568;">
                <div style="display: flex; flex-direction: column; align-items: center; justify-content: center; max-width: 600px; margin: 0 auto; width: 100%;">
                    <div id="caching-progress-text" style="font-size: 12px; font-weight: bold; color: #eab308; margin-bottom: 5px;">Downloading offline datasets...</div>
                </div>
            </div>
        `;
        document.body.insertAdjacentHTML('beforeend', bannerHtml);
        banner = document.getElementById('caching-progress-banner');
    }
    return banner;
}

function _setBannerDone(banner, message) {
    if (!banner) return;
    banner.innerHTML = `<div style="text-align:center; color: #10b981; font-weight: bold;">${message}</div>`;
    setTimeout(() => { if (banner.parentNode) banner.remove(); }, 3000);
}

function _setBannerPaused(banner, message) {
    if (!banner) return;
    banner.innerHTML = `<div style="text-align:center; color: #ef4444; font-weight: bold;">Download paused: ${message}</div>`;
    setTimeout(() => { if (banner.parentNode) banner.remove(); }, 5000);
}

window.startOfflineDownload = async function(grade, subjects = null) {
    if (!grade) grade = localStorage.getItem('user_grade') || 'grade12';
    if (OfflineAPI && OfflineAPI._syncPromise) {
        return OfflineAPI._syncPromise;
    }

    const banner = _getOrCreateCachingBanner();

    try {
        const result = await OfflineAPI.syncManifestAndDatasets(grade, (current, total) => {
            const progressText = document.getElementById('caching-progress-text');
            if (progressText) {
                progressText.innerText = total > 0
                    ? `Downloading offline datasets... (${current}/${total})`
                    : 'Preparing offline download...';
            }
        }, subjects);
        const curBanner = document.getElementById('caching-progress-banner') || banner;
        if (result.success) {
            _setBannerDone(curBanner, 'Download Complete! You can now use the selected subjects offline.');
        } else {
            _setBannerPaused(curBanner, result.message || 'Please try again.');
        }
        window.dispatchEvent(new CustomEvent('offlineDownloadFinished', { detail: result }));
        return result;
    } catch (e) {
        console.error(e);
        const curBanner = document.getElementById('caching-progress-banner');
        _setBannerPaused(curBanner, e.message || 'Network error');
        return { success: false, message: e.message };
    }
};

function _formatSubjectTitle(slug) {
    const map = {
        mathematics: 'Mathematics',
        physical_sciences: 'Physical Sciences',
        life_sciences: 'Life Sciences',
        mathematical_literacy: 'Mathematical Literacy',
        agricultural_sciences: 'Agricultural Sciences',
        accounting: 'Accounting',
        technical_mathematics: 'Technical Mathematics',
        technical_sciences: 'Technical Sciences',
        natural_sciences: 'Natural Sciences',
        natural_sciences_and_technology: 'Natural Sciences & Tech',
        weekly_quiz: 'Weekly Exams'
    };
    return map[slug] || String(slug || '').replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
}

window.openOfflineDownloadModal = async function(grade) {
    if (!grade) grade = localStorage.getItem('user_grade') || 'grade12';
    const existing = document.getElementById('dtech-offline-choice-modal');
    if (existing) existing.remove();

    let manifest;
    try {
        const res = await fetch('/manifest.json?t=' + Date.now(), { cache: 'no-store' });
        if (!res.ok) throw new Error('Could not load manifest');
        manifest = await res.json();
    } catch (e) {
        alert('Connect to the internet to browse and download offline subjects.');
        return;
    }

    const gradeDatasets = (manifest.datasets || []).filter(ds => ds.grade === grade);
    const bySubj = {};
    let totalBytes = 0;
    for (const ds of gradeDatasets) {
        const s = ds.subject || 'other';
        if (!bySubj[s]) bySubj[s] = { count: 0, bytes: 0 };
        bySubj[s].count += 1;
        bySubj[s].bytes += (ds.size || 0);
        totalBytes += (ds.size || 0);
    }

    const downloaded = new Set(await OfflineAPI.getDownloadedSubjects(grade));
    const totalMB = (totalBytes / (1024 * 1024)).toFixed(1);
    const subjectsList = Object.keys(bySubj).sort();

    const rowsHtml = subjectsList.map(s => {
        const mb = Math.max(0.1, bySubj[s].bytes / (1024 * 1024)).toFixed(1);
        const isDone = downloaded.has(s);
        return `
            <label style="display:flex; align-items:center; justify-content:space-between; padding:10px 12px; background:#0f172a; border:1px solid #334155; border-radius:8px; cursor:pointer; gap:10px;">
                <span style="display:flex; align-items:center; gap:10px; text-align:left;">
                    <input type="checkbox" class="dtech-subj-cb" value="${s}" ${isDone ? 'checked' : ''} style="width:auto; accent-color:#3b82f6;">
                    <span style="color:#f8fafc; font-weight:600; font-size:0.92rem;">${_formatSubjectTitle(s)}</span>
                </span>
                <span style="font-size:0.8rem; color:${isDone ? '#34d399' : '#94a3b8'}; white-space:nowrap;">
                    ${mb} MB ${isDone ? '✓' : ''}
                </span>
            </label>
        `;
    }).join('');

    const modalHtml = `
        <div id="dtech-offline-choice-modal" style="position:fixed; inset:0; background:rgba(0,0,0,0.75); z-index:10005; display:flex; align-items:center; justify-content:center; padding:16px; box-sizing:border-box;">
            <div style="background:#1e293b; color:#f8fafc; border:1px solid #334155; border-radius:14px; max-width:440px; width:100%; max-height:88vh; overflow-y:auto; padding:22px; box-shadow:0 16px 40px rgba(0,0,0,0.6);">
                <h2 style="margin:0 0 6px 0; font-size:1.25rem;">Offline Study Downloads</h2>
                <p style="margin:0 0 14px 0; font-size:0.88rem; color:#94a3b8;">Choose what to save for ${grade.toUpperCase()}. You can download everything, pick only the subjects you need, or skip and use online mode.</p>
                <button id="dtech-dl-full-btn" style="width:100%; padding:12px; background:#3b82f6; color:#fff; border:none; border-radius:8px; font-weight:700; cursor:pointer; margin-bottom:14px;">
                    Recommended: Download Full Grade (${totalMB} MB)
                </button>
                <div style="font-size:0.82rem; font-weight:700; color:#cbd5e1; margin-bottom:8px; text-transform:uppercase; letter-spacing:0.04em;">Or Download by Subject</div>
                <div style="display:flex; flex-direction:column; gap:8px; margin-bottom:14px;">
                    ${rowsHtml || '<p style="color:#94a3b8;">No subject datasets found for this grade.</p>'}
                </div>
                <div style="display:flex; gap:10px; flex-wrap:wrap;">
                    <button id="dtech-dl-selected-btn" style="flex:1; padding:10px; background:#10b981; color:#fff; border:none; border-radius:8px; font-weight:600; cursor:pointer;">Download Selected</button>
                    <button id="dtech-dl-skip-btn" style="flex:1; padding:10px; background:#334155; color:#e2e8f0; border:none; border-radius:8px; font-weight:600; cursor:pointer;">Skip (Use Online)</button>
                </div>
            </div>
        </div>
    `;
    document.body.insertAdjacentHTML('beforeend', modalHtml);

    const modal = document.getElementById('dtech-offline-choice-modal');
    document.getElementById('dtech-dl-full-btn').onclick = () => {
        localStorage.removeItem('offline_download_skipped');
        modal.remove();
        window.startOfflineDownload(grade, null);
    };
    document.getElementById('dtech-dl-selected-btn').onclick = () => {
        const picked = Array.from(modal.querySelectorAll('.dtech-subj-cb:checked')).map(el => el.value);
        if (picked.length === 0) {
            alert('Select at least one subject or tap Skip (Use Online).');
            return;
        }
        localStorage.removeItem('offline_download_skipped');
        modal.remove();
        window.startOfflineDownload(grade, picked);
    };
    document.getElementById('dtech-dl-skip-btn').onclick = () => {
        localStorage.setItem('offline_download_skipped', '1');
        modal.remove();
    };
};

// Re-attach to any ongoing native Android sync when returning to the app or navigating pages
function _attachToActiveNativeSync() {
    if (!window.AndroidOfflineBridge || typeof window.AndroidOfflineBridge.getSyncStatus !== 'function') return;
    try {
        const st = JSON.parse(window.AndroidOfflineBridge.getSyncStatus());
        if (st && st.state === 'downloading' && !OfflineAPI._syncPromise) {
            window.startOfflineDownload(st.grade || localStorage.getItem('user_grade') || 'grade12',
                st.subjects ? st.subjects.split(',').filter(Boolean) : null);
        }
    } catch (_) {}
}
document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') _attachToActiveNativeSync();
});
window.addEventListener('focus', _attachToActiveNativeSync);

// Keep UI banner in sync if Service Worker completes background sync across page navigations
if (typeof BroadcastChannel !== 'undefined') {
    const _syncChannel = new BroadcastChannel('dtech-offline-sync');
    _syncChannel.onmessage = (event) => {
        const msg = event.data;
        if (!msg || !msg.type) return;
        if (msg.type === 'progress') {
            _getOrCreateCachingBanner();
            const pt = document.getElementById('caching-progress-text');
            if (pt) pt.innerText = `Downloading offline datasets... (${msg.current}/${msg.total})`;
        } else if (msg.type === 'complete') {
            const b = document.getElementById('caching-progress-banner');
            _setBannerDone(b, 'Download Complete! You can now use the app offline.');
        }
    };
}

// On Android load: re-attach to active sync if running, or offer choice modal on first online visit
window.addEventListener('load', () => {
    setTimeout(async () => {
        if (window.IS_ANDROID_APP) {
            _attachToActiveNativeSync();
            const userGrade = localStorage.getItem('user_grade');
            const skipped = localStorage.getItem('offline_download_skipped') === '1';
            if (userGrade && !skipped && navigator.onLine && !OfflineAPI._syncPromise) {
                try {
                    const downloaded = await OfflineAPI.getDownloadedSubjects(userGrade);
                    if (downloaded.length === 0 && window.location.pathname.includes('dashboard.html')) {
                        window.openOfflineDownloadModal(userGrade);
                    }
                } catch (err) {
                    console.error("Error checking offline status", err);
                }
            }
        }
    }, 1200);
});
// OfflineEngine: A unified IndexedDB-backed data layer for the DTECH platform.

const DB_NAME = 'dtech_offline_db';
const DB_VERSION = 1;

class OfflineEngineClass {
    constructor() {
        this.db = null;
        this.dbPromise = this.initDB();
        this._syncPromise = null;
    }

    async initDB() {
        return new Promise((resolve, reject) => {
            const request = indexedDB.open(DB_NAME, DB_VERSION);

            request.onupgradeneeded = (event) => {
                const db = event.target.result;

                if (!db.objectStoreNames.contains('manifest')) {
                    db.createObjectStore('manifest', { keyPath: 'id' });
                }

                if (!db.objectStoreNames.contains('datasets')) {
                    const datasetStore = db.createObjectStore('datasets', { keyPath: 'path' });
                    datasetStore.createIndex('grade', 'grade', { unique: false });
                    datasetStore.createIndex('subject', 'subject', { unique: false });
                }

                if (!db.objectStoreNames.contains('user')) {
                    db.createObjectStore('user', { keyPath: 'id' });
                }

                if (!db.objectStoreNames.contains('sync_queue')) {
                    const syncQueue = db.createObjectStore('sync_queue', { keyPath: 'id', autoIncrement: true });
                    syncQueue.createIndex('status', 'status', { unique: false });
                }

                if (!db.objectStoreNames.contains('metadata')) {
                    db.createObjectStore('metadata', { keyPath: 'key' });
                }
            };

            request.onsuccess = (event) => {
                this.db = event.target.result;
                resolve(this.db);
            };

            request.onerror = (event) => {
                console.error("IndexedDB initialization error:", event.target.error);
                reject(event.target.error);
            };
        });
    }

    async getDB() {
        if (this.db) return this.db;
        return await this.dbPromise;
    }

    async get(storeName, key) {
        const db = await this.getDB();
        return new Promise((resolve, reject) => {
            const transaction = db.transaction([storeName], 'readonly');
            const store = transaction.objectStore(storeName);
            const request = store.get(key);

            request.onsuccess = () => resolve(request.result);
            request.onerror = () => reject(request.error);
        });
    }

    async put(storeName, data) {
        const db = await this.getDB();
        return new Promise((resolve, reject) => {
            const transaction = db.transaction([storeName], 'readwrite');
            const store = transaction.objectStore(storeName);
            const request = store.put(data);

            request.onsuccess = () => resolve(request.result);
            request.onerror = () => reject(request.error);
        });
    }

    async delete(storeName, key) {
        const db = await this.getDB();
        return new Promise((resolve, reject) => {
            const transaction = db.transaction([storeName], 'readwrite');
            const store = transaction.objectStore(storeName);
            const request = store.delete(key);

            request.onsuccess = () => resolve();
            request.onerror = () => reject(request.error);
        });
    }

    async getAll(storeName) {
        const db = await this.getDB();
        return new Promise((resolve, reject) => {
            const transaction = db.transaction([storeName], 'readonly');
            const store = transaction.objectStore(storeName);
            const request = store.getAll();

            request.onsuccess = () => resolve(request.result);
            request.onerror = () => reject(request.error);
        });
    }

    // Core OfflineAPI Implementation

    async getProfile(userId) {
        if (!userId) {
            userId = localStorage.getItem('user_id');
        }
        if (!userId) return null;

        let baseUser = await this.get('user', userId);

        if (navigator.onLine) { // Force online fetch if possible
            try {
                const queryParams = localStorage.getItem('last_query_params') || '';
                const headers = await window.getAuthHeaders();
                const response = await fetch(`${API_URL}/api/user/${userId}${queryParams}`, { headers });
                if (response.ok) {
                    const data = await response.json();
                    data.id = userId;
                    await this.put('user', data);
                    baseUser = data;
                }
            } catch (e) {
                console.warn("Failed to fetch profile online, returning cached version.", e);
            }
        }

        if (!baseUser) {
            baseUser = { id: userId, xp: 0, dtech_points: 0, offline: true };
        }

        // Apply pending local stats from sync_queue to provide a "live" offline experience
        try {
            const queue = await this.getAll('sync_queue');
            let pendingXp = 0;
            let pendingMathXp = 0;
            let pendingPhysicsXp = 0;
            let pendingPoints = 0;
            let pendingQuestions = 0;
            let pendingCorrect = 0;
            let pendingQuizzes = 0;
            let pendingExams = 0;

            for (const item of queue) {
                const payload = item.payload;
                if (!payload) continue;

                // Compare IDs loosely in case of integer vs string
                if (payload.user_id != userId && payload.userId != userId) continue;

                if (item.url.includes('/api/submit-quiz')) {
                    pendingXp += (payload.personalXp || 0);
                    pendingQuestions += (payload.total_questions || 0);
                    pendingCorrect += (payload.correct_answers || 0);
                    pendingQuizzes += 1;

                    if (payload.subject === 'math' || payload.subject === 'mathematics') {
                        pendingMathXp += (payload.personalXp || 0);
                    } else if (payload.subject === 'physics' || payload.subject === 'physical_sciences') {
                        pendingPhysicsXp += (payload.personalXp || 0);
                    }
                } else if (item.url.includes('/api/submit-weekly-exam')) {
                    pendingXp += (payload.totalXp || 0);
                    pendingPoints += (payload.points || 0);
                    pendingQuestions += (payload.total_questions || payload.totalQs || 0);
                    pendingCorrect += (payload.correct_answers || payload.score || 0);
                    pendingExams += 1;

                    if (payload.subject === 'math' || payload.subject === 'mathematics') {
                        pendingMathXp += (payload.totalXp || 0);
                    } else if (payload.subject === 'physics' || payload.subject === 'physical_sciences') {
                        pendingPhysicsXp += (payload.totalXp || 0);
                    }
                } else if (item.url.includes('/api/store/sync-points')) {
                    if (payload.push_claim) {
                        pendingPoints += 100;
                    } else {
                        pendingPoints += (payload.added_points || payload.points || 0);
                    }
                }
            }

            // Create a cloned user object to avoid mutating the IndexedDB cache directly
            const liveUser = JSON.parse(JSON.stringify(baseUser));
            liveUser.offline_pending = true;

            // Apply global values
            liveUser.personal_total_xp = (liveUser.personal_total_xp || liveUser.total_xp || 0) + pendingXp;
            liveUser.total_xp = liveUser.personal_total_xp; // some UI relies on total_xp
            liveUser.dtech_points = (liveUser.dtech_points || 0) + pendingPoints;
            liveUser.available_balance = (liveUser.available_balance || liveUser.dtech_points || 0) + pendingPoints;

            // Apply subjects XP
            liveUser.personal_math_xp = (liveUser.personal_math_xp || liveUser.math_xp || 0) + pendingMathXp;
            liveUser.math_xp = liveUser.personal_math_xp;
            liveUser.personal_physics_xp = (liveUser.personal_physics_xp || liveUser.physics_xp || 0) + pendingPhysicsXp;
            liveUser.physics_xp = liveUser.personal_physics_xp;

            // Apply stats safely nested inside `stats` object if it exists
            if (!liveUser.stats) liveUser.stats = {};
            liveUser.stats.total_questions_answered = (liveUser.stats.total_questions_answered || 0) + pendingQuestions;
            liveUser.stats.correct_answers = (liveUser.stats.correct_answers || 0) + pendingCorrect;
            liveUser.stats.quizzes_completed = (liveUser.stats.quizzes_completed || 0) + pendingQuizzes;
            liveUser.stats.exams_completed = (liveUser.stats.exams_completed || 0) + pendingExams;
            liveUser.stats.incorrect_answers = liveUser.stats.total_questions_answered - liveUser.stats.correct_answers;
            liveUser.weekly_xp = (liveUser.weekly_xp || 0) + pendingXp;

            return liveUser;

        } catch (e) {
            console.error("Error merging offline stats", e);
        }

        // Merge local profile overrides for anti-farming logic
        const localOverridesStr = localStorage.getItem(`local_profile_overrides_${userId}`);
        if (localOverridesStr) {
            const overrides = JSON.parse(localOverridesStr);
            if (overrides.last_quiz_date === new Date().toISOString().split('T')[0]) {
                baseUser.daily_xp = Math.max(baseUser.daily_xp || 0, overrides.daily_xp || 0);
                baseUser.last_quiz_date = overrides.last_quiz_date;
            }
            baseUser.rewarded_completions = { ...(baseUser.rewarded_completions || {}), ...(overrides.rewarded_completions || {}) };
        }

        return baseUser;
    }

    async getPublicProfile(username) {
        let cached = await this.get('metadata', `public_profile_${username}`);

        if (navigator.onLine) {
            try {
                const response = await fetch(`${API_URL}/api/public-user/${username}`);
                if (response.ok) {
                    const data = await response.json();
                    await this.put('metadata', { key: `public_profile_${username}`, data: data });
                    return data;
                }
                if (response.status === 404) return null;
            } catch (e) {
                console.warn("Failed to fetch public profile online", e);
            }
        }

        if (cached) return cached.data;
        return { offline: true, error: "Public profiles are unavailable offline." };
    }

    async getLeaderboard(grade, queryParams = '') {
        let cacheKey = `leaderboard_${grade}${queryParams}`;
        let cached = await this.get('metadata', cacheKey);

        if (navigator.onLine) {
            try {
                const response = await fetch(`${API_URL}/api/leaderboard?grade=${grade}${queryParams}`);
                if (response.ok) {
                    const data = await response.json();
                    await this.put('metadata', { key: cacheKey, data: data });
                    return data;
                }
            } catch (e) {
                console.warn("Failed to fetch leaderboard online", e);
            }
        }

        if (cached) return cached.data;
        return { overall: [], offline: true, error: "Leaderboards are unavailable offline." };
    }

    async enqueueSync(url, payload) {
        const action = {
            url: url,
            payload: payload,
            created: Date.now(),
            status: 'pending'
        };
        await this.put('sync_queue', action);
        this.attemptSync(); // Fire and forget
    }

    async getDataset(path) {
        // We expect absolute paths here for uniformity like /dataset/grade12/math/paper1.json
        const cleanPath = path.startsWith('/') ? path : '/' + path;

        const cached = await this.get('datasets', cleanPath);
        if (cached && cached.data) {
            return cached.data;
        }

        // Fallback to Android native OfflineSyncService cache if available
        if (window.AndroidOfflineBridge && typeof window.AndroidOfflineBridge.getCachedDataset === 'function') {
            try {
                const rawJson = window.AndroidOfflineBridge.getCachedDataset(cleanPath);
                if (rawJson) {
                    const data = JSON.parse(rawJson);
                    await this.put('datasets', {
                        path: cleanPath,
                        grade: '',
                        subject: '',
                        hash: '',
                        data: data,
                        updatedAt: Date.now()
                    });
                    return data;
                }
            } catch (bridgeErr) {
                console.warn("AndroidOfflineBridge cache read failed", bridgeErr);
            }
        }

        if (navigator.onLine) {
            try {
                const response = await fetch(cleanPath, { cache: 'no-store' });
                if (response.ok) {
                    const data = await response.json();
                    await this.put('datasets', {
                        path: cleanPath,
                        grade: '',
                        subject: '',
                        hash: '',
                        data: data,
                        updatedAt: Date.now()
                    });
                    return data;
                }
            } catch (e) {
                console.error("Failed to fetch dataset online", e);
            }
        }

        throw new Error(`Dataset ${cleanPath} not found offline and network unavailable.`);
    }

    // Attempt to sync pending items
    async attemptSync() {
        if (!navigator.onLine) return; // Wait until online

        const queue = await this.getAll('sync_queue');
        if (queue.length === 0) return;

        let allSuccess = true;
        let itemsSynced = 0;

        for (const item of queue) {
            try {
                // Prepend API_URL to sync urls if they are relative to backend
                let syncUrl = item.url;
                if (syncUrl.startsWith('/api/')) {
                    syncUrl = API_URL + syncUrl;
                }

                const headers = await window.getAuthHeaders({ 'Content-Type': 'application/json' });
                const response = await fetch(syncUrl, {
                    method: 'POST',
                    headers: headers,
                    body: JSON.stringify(item.payload)
                });

                if (response.ok) {
                    await this.delete('sync_queue', item.id);
                    itemsSynced++;
                } else {
                    allSuccess = false;
                    console.error("Sync failed for item", item, response.status);
                }
            } catch (e) {
                allSuccess = false;
                console.error("Sync fetch failed for item", item, e);
                break; // Stop if network is down
            }
        }

        if (itemsSynced > 0) {
            window.dispatchEvent(new Event('offlineSyncComplete'));
        }
    }

    async _fetchAndVerifyDataset(ds, maxAttempts = 3) {
        const shortHash = (ds.hash || '').slice(0, 10);
        const url = `${ds.path}${shortHash ? '?h=' + shortHash : ''}`;
        let lastErr = null;

        for (let attempt = 1; attempt <= maxAttempts; attempt++) {
            try {
                const res = await fetch(url, { cache: 'no-store' });
                if (!res.ok) throw new Error(`HTTP ${res.status} for ${ds.path}`);

                const buf = await res.arrayBuffer();
                if (typeof crypto !== 'undefined' && crypto.subtle && ds.hash) {
                    const hashBuffer = await crypto.subtle.digest('SHA-256', buf);
                    const hashHex = Array.from(new Uint8Array(hashBuffer))
                        .map(b => b.toString(16).padStart(2, '0'))
                        .join('');
                    if (hashHex !== ds.hash) {
                        throw new Error(`Hash mismatch for ${ds.path}. Expected ${ds.hash}, got ${hashHex}.`);
                    }
                }

                const text = new TextDecoder('utf-8').decode(buf);
                return JSON.parse(text);
            } catch (e) {
                lastErr = e;
                if (attempt < maxAttempts) {
                    await new Promise(r => setTimeout(r, 400 * attempt));
                }
            }
        }
        throw lastErr || new Error(`Failed to download ${ds.path}`);
    }

    // Dataset Downloader Logic (single source of truth: native Foreground Service on Android, IDB/SW on Web)
    async syncManifestAndDatasets(grade, progressCallback, subjects = null) {
        if (this._syncPromise) {
            return this._syncPromise;
        }
        if (!navigator.onLine) {
            return { success: false, message: "Offline. Cannot download datasets." };
        }

        const subjectsCsv = Array.isArray(subjects) ? subjects.filter(Boolean).join(',') : '';

        // On Android, delegate 100% to OfflineSyncService and poll its persisted status so notification & UI never desync
        if (window.AndroidOfflineBridge && typeof window.AndroidOfflineBridge.startBackgroundSync === 'function') {
            this._syncPromise = new Promise((resolve) => {
                try {
                    const existingSt = JSON.parse(window.AndroidOfflineBridge.getSyncStatus() || '{}');
                    if (existingSt.state !== 'downloading') {
                        window.AndroidOfflineBridge.startBackgroundSync(grade, subjectsCsv);
                    }
                } catch (e) {
                    console.warn("AndroidOfflineBridge.startBackgroundSync failed", e);
                }

                let timerId = null;
                const checkStatus = () => {
                    try {
                        const st = JSON.parse(window.AndroidOfflineBridge.getSyncStatus() || '{}');
                        if (progressCallback && st.total >= 0) {
                            progressCallback(st.current || 0, st.total || 0);
                        }
                        if (st.state === 'complete') {
                            cleanup();
                            resolve({ success: true, count: st.total || 0 });
                        } else if (st.state === 'error') {
                            cleanup();
                            resolve({ success: false, message: st.message || 'Sync paused' });
                        }
                    } catch (_) {}
                };
                const onVisible = () => checkStatus();
                const cleanup = () => {
                    if (timerId) clearInterval(timerId);
                    document.removeEventListener('visibilitychange', onVisible);
                    window.removeEventListener('focus', onVisible);
                    this._syncPromise = null;
                };

                document.addEventListener('visibilitychange', onVisible);
                window.addEventListener('focus', onVisible);
                timerId = setInterval(checkStatus, 600);
                checkStatus();
            });
            return this._syncPromise;
        }

        // Web / PWA: notify Service Worker for background persistence across page navigations
        if ('serviceWorker' in navigator && navigator.serviceWorker.controller) {
            try {
                navigator.serviceWorker.controller.postMessage({ type: 'START_OFFLINE_SYNC', grade: grade, subjects: subjectsCsv });
            } catch (_) {}
        }

        const subjectSet = subjects && subjects.length ? new Set(subjects) : null;

        this._syncPromise = (async () => {
            try {
                const res = await fetch('/manifest.json?t=' + Date.now(), { cache: 'no-store' });
                if (!res.ok) throw new Error("Failed to fetch manifest");
                const remoteManifest = await res.json();

                const datasetsToDownload = remoteManifest.datasets.filter(ds => {
                    if (ds.grade === "") return true;
                    if (ds.grade !== grade) return false;
                    return !subjectSet || subjectSet.has(ds.subject);
                });
                const totalDatasets = datasetsToDownload.length;
                let downloadedCount = 0;

                if (progressCallback) {
                    progressCallback(0, totalDatasets);
                }

                const existingAll = await this.getAll('datasets');
                const existingHashMap = new Map();
                for (const item of existingAll) {
                    if (item && item.path && item.hash && item.data) {
                        existingHashMap.set(item.path, item.hash);
                    }
                }

                for (const ds of datasetsToDownload) {
                    if (existingHashMap.get(ds.path) === ds.hash) {
                        downloadedCount++;
                        if (progressCallback) progressCallback(downloadedCount, totalDatasets);
                        continue;
                    }

                    const fileData = await this._fetchAndVerifyDataset(ds, 3);
                    await this.put('datasets', {
                        path: ds.path,
                        grade: ds.grade,
                        subject: ds.subject,
                        hash: ds.hash,
                        data: fileData,
                        updatedAt: Date.now()
                    });

                    downloadedCount++;
                    if (progressCallback) {
                        progressCallback(downloadedCount, totalDatasets);
                    }
                }

                await this.put('manifest', {
                    id: 'latest',
                    version: remoteManifest.version,
                    downloadedGrade: grade
                });

                return { success: true, count: downloadedCount };
            } catch (e) {
                console.error("Dataset sync failed:", e);
                return { success: false, message: e.message };
            } finally {
                this._syncPromise = null;
            }
        })();

        return this._syncPromise;
    }

    async getDownloadedSubjects(grade) {
        if (!grade) grade = localStorage.getItem('user_grade') || 'grade12';
        if (window.AndroidOfflineBridge && typeof window.AndroidOfflineBridge.getDownloadedSubjects === 'function') {
            try {
                return JSON.parse(window.AndroidOfflineBridge.getDownloadedSubjects(grade) || '[]');
            } catch (_) {}
        }
        try {
            const all = await this.getAll('datasets');
            const set = new Set();
            for (const item of all) {
                if (item && item.grade === grade && item.subject && item.data) {
                    set.add(item.subject);
                }
            }
            return Array.from(set).sort();
        } catch (_) {
            return [];
        }
    }

    async getOfflineStats() {
        const grade = localStorage.getItem('user_grade') || 'grade12';
        if (window.AndroidOfflineBridge && typeof window.AndroidOfflineBridge.getCachedStats === 'function') {
            try {
                const st = JSON.parse(window.AndroidOfflineBridge.getCachedStats(grade) || '{}');
                return {
                    count: st.count || 0,
                    grade: st.grade || grade,
                    version: st.version || '',
                    approxMB: st.approxMB || '0.0',
                    subjects: st.subjects || []
                };
            } catch (_) {}
        }
        try {
            const all = await this.getAll('datasets');
            const manifest = await this.get('manifest', 'latest');
            let totalBytes = 0;
            const subjs = new Set();
            for (const item of all) {
                if (item && item.data) {
                    totalBytes += JSON.stringify(item.data).length;
                    if (item.subject && item.grade) subjs.add(item.subject);
                }
            }
            return {
                count: all.length,
                grade: manifest ? manifest.downloadedGrade : grade,
                version: manifest ? manifest.version : '',
                approxMB: (totalBytes / (1024 * 1024)).toFixed(1),
                subjects: Array.from(subjs).sort()
            };
        } catch (e) {
            return { count: 0, grade: '', version: '', approxMB: '0.0', subjects: [] };
        }
    }

    async clearOfflineCache() {
        const db = await this.getDB();
        await new Promise((resolve, reject) => {
            const tx = db.transaction(['datasets', 'manifest'], 'readwrite');
            tx.objectStore('datasets').clear();
            tx.objectStore('manifest').clear();
            tx.oncomplete = () => resolve();
            tx.onerror = (e) => reject(e.target.error);
        });
        if (window.AndroidOfflineBridge && typeof window.AndroidOfflineBridge.clearCachedDatasets === 'function') {
            try {
                window.AndroidOfflineBridge.clearCachedDatasets();
            } catch (_) {}
        }
        return true;
    }
}



// Listen for online event to trigger sync
window.addEventListener('online', () => {
    OfflineAPI.attemptSync();
});

const OfflineAPI = new OfflineEngineClass();
window.OfflineAPI = OfflineAPI;


// ---------------------------------------------------
// Free Mode UI & Notifications (Offline Experience)
// ---------------------------------------------------
function initOfflineUI() {
    // Inject Toast Container
    if (!document.getElementById('dtech-offline-toast-container')) {
        const toastContainer = document.createElement('div');
        toastContainer.id = 'dtech-offline-toast-container';
        toastContainer.style.cssText = 'position: fixed; bottom: 20px; left: 50%; transform: translateX(-50%); z-index: 10001; display: flex; flex-direction: column; gap: 10px; pointer-events: none; width: max-content; max-width: 90%;';
        document.body.appendChild(toastContainer);
    }

    // Inject Free Mode Badge
    if (!document.getElementById('dtech-free-mode-badge')) {
        const badge = document.createElement('div');
        badge.id = 'dtech-free-mode-badge';
        badge.innerHTML = `
            <div style="display: flex; align-items: center; gap: 6px; background: #eab308; color: #1e293b; padding: 6px 12px; border-radius: 20px; font-weight: bold; font-size: 12px; cursor: pointer; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 1l22 22"/><path d="M16.72 11.06A10.94 10.94 0 0119 12.55"/><path d="M5 12.55a10.94 10.94 0 015.17-2.39"/><path d="M10.71 5.05A16 16 0 0122.58 9"/><path d="M1.42 9a15.91 15.91 0 018.7-4.16"/><path d="M8.53 16.11a6 6 0 016.95 0"/><line x1="12" y1="20" x2="12.01" y2="20"/></svg>
                Free Mode
            </div>
        `;
        badge.style.cssText = 'position: fixed; bottom: 80px; right: 20px; z-index: 9999; display: none;';
        badge.onclick = showFreeModeModal;
        document.body.appendChild(badge);
    }

    // Inject Modal
    if (!document.getElementById('dtech-free-mode-modal')) {
        const modal = document.createElement('div');
        modal.id = 'dtech-free-mode-modal';
        modal.innerHTML = `
            <div style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.6); z-index: 10002; display: flex; align-items: center; justify-content: center; opacity: 0; pointer-events: none; transition: opacity 0.3s ease; padding: 20px; box-sizing: border-box;">
                <div style="background: #1e293b; color: #f8fafc; border-radius: 12px; padding: 24px; max-width: 400px; width: 100%; box-shadow: 0 10px 15px -3px rgba(0,0,0,0.5); transform: translateY(20px); transition: transform 0.3s ease;">
                    <div style="display: flex; align-items: center; gap: 10px; margin-bottom: 16px; color: #eab308;">
                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M1 1l22 22"/><path d="M16.72 11.06A10.94 10.94 0 0119 12.55"/><path d="M5 12.55a10.94 10.94 0 015.17-2.39"/><path d="M10.71 5.05A16 16 0 0122.58 9"/><path d="M1.42 9a15.91 15.91 0 018.7-4.16"/><path d="M8.53 16.11a6 6 0 016.95 0"/><line x1="12" y1="20" x2="12.01" y2="20"/></svg>
                        <h2 style="margin: 0; font-size: 20px;">Free Mode</h2>
                    </div>
                    <p style="font-size: 14px; line-height: 1.6; margin-bottom: 12px; color: #cbd5e1;">Free Mode is automatically enabled when there is no internet connection.</p>
                    <ul style="font-size: 14px; line-height: 1.6; margin-bottom: 20px; color: #cbd5e1; padding-left: 20px;">
                        <li>All quizzes, exams, XP, streaks, and progress continue to work normally.</li>
                        <li>Progress is stored securely on your device.</li>
                        <li>Once internet is available again, everything is automatically synchronized with the server.</li>
                    </ul>
                    <p style="font-size: 14px; line-height: 1.6; margin-bottom: 24px; color: #94a3b8; font-style: italic;">No user action is required.</p>
                    <button onclick="hideFreeModeModal()" style="width: 100%; background: #3b82f6; color: white; border: none; padding: 10px; border-radius: 6px; font-weight: bold; cursor: pointer;">Got it</button>
                </div>
            </div>
        `;
        document.body.appendChild(modal);
    }

    updateBadgeVisibility();
}

function showFreeModeModal() {
    const modal = document.getElementById('dtech-free-mode-modal');
    if (modal) {
        modal.firstElementChild.style.opacity = '1';
        modal.firstElementChild.style.pointerEvents = 'auto';
        modal.firstElementChild.firstElementChild.style.transform = 'translateY(0)';
    }
}

window.hideFreeModeModal = function() {
    const modal = document.getElementById('dtech-free-mode-modal');
    if (modal) {
        modal.firstElementChild.style.opacity = '0';
        modal.firstElementChild.style.pointerEvents = 'none';
        modal.firstElementChild.firstElementChild.style.transform = 'translateY(20px)';
    }
}

function showOfflineToast(message, type = 'info', duration = 4000) {
    const container = document.getElementById('dtech-offline-toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    const bgColors = {
        'info': 'rgba(30, 41, 59, 0.95)',
        'success': 'rgba(16, 185, 129, 0.95)',
        'warning': 'rgba(234, 179, 8, 0.95)'
    };
    const textColors = {
        'info': '#f8fafc',
        'success': '#ffffff',
        'warning': '#1e293b'
    };

    toast.style.cssText = `
        background: ${bgColors[type] || bgColors['info']};
        color: ${textColors[type] || textColors['info']};
        padding: 12px 20px;
        border-radius: 8px;
        font-size: 14px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1), 0 2px 4px -1px rgba(0,0,0,0.06);
        opacity: 0;
        transform: translateY(20px);
        transition: all 0.3s ease;
        text-align: center;
        backdrop-filter: blur(4px);
    `;
    toast.innerText = message;

    container.appendChild(toast);

    // Animate in
    setTimeout(() => {
        toast.style.opacity = '1';
        toast.style.transform = 'translateY(0)';
    }, 10);

    // Animate out
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateY(20px)';
        setTimeout(() => toast.remove(), 300);
    }, duration);
}

function updateBadgeVisibility() {
    const badge = document.getElementById('dtech-free-mode-badge');
    if (badge) {
        badge.style.display = navigator.onLine ? 'none' : 'block';
    }
}

window.addEventListener('load', () => {
    initOfflineUI();
});

window.addEventListener('offline', () => {
    updateBadgeVisibility();
    showOfflineToast("You're offline. Free Mode has been enabled. Your progress will continue to be saved locally.", 'warning', 5000);
});

window.addEventListener('online', () => {
    updateBadgeVisibility();
    showOfflineToast("You're back online. We've found offline progress and are syncing it to your account.", 'info', 4000);
});

window.addEventListener('offlineSyncComplete', () => {
    showOfflineToast("Sync complete. Your progress has been safely uploaded.", 'success', 4000);
});
// ---------------------------------------------------
