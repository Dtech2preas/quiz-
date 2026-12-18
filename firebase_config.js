import { initializeApp } from "https://www.gstatic.com/firebasejs/10.9.0/firebase-app.js";
import { getDatabase, ref, get, set, update, onValue, runTransaction, onDisconnect } from "https://www.gstatic.com/firebasejs/10.9.0/firebase-database.js";
import { getAuth, signInAnonymously, createUserWithEmailAndPassword, signInWithEmailAndPassword, signOut, GoogleAuthProvider, signInWithPopup } from "https://www.gstatic.com/firebasejs/10.9.0/firebase-auth.js";

const firebaseConfig = {
  apiKey: "AIzaSyAS_CFWVclez3C-gCZdHcESDb6LAlLCESE",
  authDomain: "quiz-4bf2e.firebaseapp.com",
  databaseURL: "https://quiz-4bf2e-default-rtdb.firebaseio.com",
  projectId: "quiz-4bf2e",
  storageBucket: "quiz-4bf2e.firebasestorage.app",
  messagingSenderId: "1062114120607",
  appId: "1:1062114120607:web:bb5d7d97c09ff90611e3aa"
};

const app = initializeApp(firebaseConfig);
const database = getDatabase(app);
const auth = getAuth(app);

signInAnonymously(auth).catch((error) => {
    console.warn("Firebase Anonymous Auth skipped:", error.code, error.message);
});

window.firebaseAuthHelpers = {
    toSyntheticEmail(username) {
        const clean = String(username || "").trim().toLowerCase().replace(/[^a-z0-9._-]/g, "_") || "learner";
        return `${clean}@users.dtech-services.co.za`;
    },
    async signUpFirebase(username, password, realEmail = "") {
        try {
            const email = (realEmail && realEmail.includes("@")) ? realEmail.trim().toLowerCase() : this.toSyntheticEmail(username);
            await createUserWithEmailAndPassword(auth, email, password);
        } catch (err) {
            console.warn("Firebase Auth signup bridge skipped:", err.code || err.message);
        }
    },
    async signInFirebase(username, password, realEmail = "") {
        try {
            const email = (realEmail && realEmail.includes("@")) ? realEmail.trim().toLowerCase() : this.toSyntheticEmail(username);
            try {
                await signInWithEmailAndPassword(auth, email, password);
            } catch (err) {
                if (err && (err.code === "auth/user-not-found" || err.code === "auth/invalid-credential")) {
                    await createUserWithEmailAndPassword(auth, email, password);
                }
            }
        } catch (err) {
            console.warn("Firebase Auth login bridge skipped:", err.code || err.message);
        }
    },
    async getIdToken() {
        try {
            return auth.currentUser ? await auth.currentUser.getIdToken() : null;
        } catch (_) {
            return null;
        }
    },
    async signOutFirebase() {
        try {
            await signOut(auth);
        } catch (_) {}
    },
    async signInWithGoogle() {
        const provider = new GoogleAuthProvider();
        const result = await signInWithPopup(auth, provider);
        const idToken = await result.user.getIdToken();
        return {
            idToken,
            uid: result.user.uid,
            email: result.user.email || "",
            displayName: result.user.displayName || ""
        };
    }
};

window.firebaseDatabase = database;
window.firebaseRef = ref;
window.firebaseGet = get;
window.firebaseSet = set;
window.firebaseUpdate = update;
window.firebaseOnValue = onValue;
window.firebaseRunTransaction = runTransaction;
window.firebaseOnDisconnect = onDisconnect;

var API_URL = "https://billowing-hall-4748.nakiaklocko57.workers.dev";

// Lightweight durable queue for Firebase RTDB
async function processQueue() {
    if (!navigator.onLine) return;
    let queue = JSON.parse(localStorage.getItem("firebase_offline_queue") || "[]");
    if (queue.length === 0) return;

    let remaining = [];
    for (const item of queue) {
        try {
            const userRef = window.firebaseRef(window.firebaseDatabase, `user_commands/${item.userId}/${item.unique_id}`);
            await window.firebaseSet(userRef, item);
        } catch (e) {
            console.error("Queue process error", e);
            remaining.push(item);
        }
    }
    localStorage.setItem("firebase_offline_queue", JSON.stringify(remaining));
}

function generateUniqueId() {
    return 'cmd_' + Date.now().toString(36) + '_' + Math.random().toString(36).substr(2, 9);
}

window.queueFirebaseAction = function(item) {
    if (!item.userId || item.userId === "undefined" || item.userId === "null") {
        console.error("queueFirebaseAction aborted: Invalid userId", item);
        return;
    }

    // Attach unique ID and timestamp to every command if missing
    if (!item.unique_id) {
        item.unique_id = generateUniqueId();
    }
    if (!item.timestamp) {
        item.timestamp = Date.now();
    }

    let queue = JSON.parse(localStorage.getItem("firebase_offline_queue") || "[]");
    queue.push(item);
    localStorage.setItem("firebase_offline_queue", JSON.stringify(queue));
    processQueue();
};

window.addEventListener('online', processQueue);
document.addEventListener('DOMContentLoaded', processQueue);

window.triggerFinalSync = async function(closeApp = true, isExplicitExit = false) {
    await processQueue();
    if (closeApp && window.AndroidExit) {
        window.AndroidExit.closeApp();
    }
};

window.getCombinedUserData = async function(userId, queryParams = "", isPublic = false) {
    try {
        const endpoint = isPublic ? `/api/public-user/${userId}` : `/api/user/${userId}`;
        const headers = (!isPublic && window.getAuthHeaders) ? await window.getAuthHeaders() : {};
        const response = await fetch(`${API_URL}${endpoint}${queryParams}`, { headers });
        if (!response.ok) return null;
        return await response.json();
    } catch (e) {
        console.error("Error fetching user data:", e);
        return null;
    }
};
