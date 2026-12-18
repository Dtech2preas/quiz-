const ALLOWED_ORIGIN = "https://quiz.dtech-services.co.za";

const CORS_HEADERS = {
  "Access-Control-Allow-Origin": ALLOWED_ORIGIN,
  "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Authorization, X-Admin-Secret",
};

const FIREBASE_PROJECT_ID = "quiz-4bf2e";
const FIREBASE_DB_URL = "https://quiz-4bf2e-default-rtdb.firebaseio.com";
const FIREBASE_API_KEY = "AIzaSyAS_CFWVclez3C-gCZdHcESDb6LAlLCESE";
const FIREBASE_JWK_URL = "https://www.googleapis.com/service_accounts/v1/jwk/securetoken@system.gserviceaccount.com";
let _fbJwkCache = { keys: null, fetchedAt: 0 };

function _b64UrlEncodeBytes(bytes) {
  let bin = "";
  for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
  return btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/g, "");
}

function _b64UrlDecodeBytes(str) {
  const norm = str.replace(/-/g, "+").replace(/_/g, "/") + "===".slice((str.length + 3) % 4);
  const bin = atob(norm);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

function _timingSafeEqualStr(a, b) {
  if (typeof a !== "string" || typeof b !== "string" || a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

function _getSessionSecret(env) {
  return env.SESSION_SECRET || env.ADMIN_SECRET || env.FIREBASE_WORKER_PASSWORD || "dtech-quiz-fallback-secret-rotate";
}

async function issueSessionToken(userId, env, ttlSeconds = 30 * 86400) {
  const payloadObj = { uid: userId, exp: Math.floor(Date.now() / 1000) + ttlSeconds };
  const payloadB64 = _b64UrlEncodeBytes(new TextEncoder().encode(JSON.stringify(payloadObj)));
  const key = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(_getSessionSecret(env)),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"]
  );
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(payloadB64));
  return `dt1.${payloadB64}.${_b64UrlEncodeBytes(new Uint8Array(sig))}`;
}

async function verifySessionToken(token, env) {
  if (!token || !token.startsWith("dt1.")) return null;
  const parts = token.split(".");
  if (parts.length !== 3) return null;
  const [, payloadB64, sigB64] = parts;
  try {
    const key = await crypto.subtle.importKey(
      "raw",
      new TextEncoder().encode(_getSessionSecret(env)),
      { name: "HMAC", hash: "SHA-256" },
      false,
      ["verify"]
    );
    const sigBytes = _b64UrlDecodeBytes(sigB64);
    const valid = await crypto.subtle.verify("HMAC", key, sigBytes, new TextEncoder().encode(payloadB64));
    if (!valid) return null;
    const payload = JSON.parse(new TextDecoder().decode(_b64UrlDecodeBytes(payloadB64)));
    if (!payload || !payload.uid || !payload.exp || payload.exp < Math.floor(Date.now() / 1000)) {
      return null;
    }
    return payload.uid;
  } catch (_) {
    return null;
  }
}

async function _getFirebaseJwks() {
  const now = Date.now();
  if (_fbJwkCache.keys && now - _fbJwkCache.fetchedAt < 3600 * 1000) {
    return _fbJwkCache.keys;
  }
  const res = await fetch(FIREBASE_JWK_URL);
  if (!res.ok) throw new Error("Failed to fetch Firebase JWKs");
  const data = await res.json();
  _fbJwkCache = { keys: data.keys || [], fetchedAt: now };
  return _fbJwkCache.keys;
}

async function verifyFirebaseIdToken(idToken) {
  if (!idToken || idToken.split(".").length !== 3) return null;
  try {
    const [hdrB64, payB64, sigB64] = idToken.split(".");
    const hdr = JSON.parse(new TextDecoder().decode(_b64UrlDecodeBytes(hdrB64)));
    const payload = JSON.parse(new TextDecoder().decode(_b64UrlDecodeBytes(payB64)));
    const nowSec = Math.floor(Date.now() / 1000);
    if (hdr.alg !== "RS256" || !hdr.kid) return null;
    if (payload.aud !== FIREBASE_PROJECT_ID) return null;
    if (payload.iss !== `https://securetoken.google.com/${FIREBASE_PROJECT_ID}`) return null;
    if (!payload.sub || !payload.exp || payload.exp <= nowSec) return null;

    const keys = await _getFirebaseJwks();
    const jwk = keys.find(k => k.kid === hdr.kid);
    if (!jwk) return null;

    const pubKey = await crypto.subtle.importKey(
      "jwk",
      jwk,
      { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" },
      false,
      ["verify"]
    );
    const sigBytes = _b64UrlDecodeBytes(sigB64);
    const ok = await crypto.subtle.verify(
      "RSASSA-PKCS1-v1_5",
      pubKey,
      sigBytes,
      new TextEncoder().encode(`${hdrB64}.${payB64}`)
    );
    if (!ok) return null;
    return payload;
  } catch (_) {
    return null;
  }
}

async function resolveAuthenticatedUser(request, env) {
  const authHdr = request.headers.get("Authorization") || "";
  if (!authHdr.startsWith("Bearer ")) return null;
  const rawToken = authHdr.slice(7).trim();
  if (!rawToken) return null;

  const sessionUid = await verifySessionToken(rawToken, env);
  if (sessionUid) return { userId: sessionUid, firebaseUid: null };

  const fbPayload = await verifyFirebaseIdToken(rawToken);
  if (fbPayload && fbPayload.sub) {
    const mappedUid = await env.RANK_KV.get(`fb_uid:${fbPayload.sub}`);
    if (mappedUid) return { userId: mappedUid, firebaseUid: fbPayload.sub };
  }
  return null;
}

async function requireOwnerAuth(request, env, targetUserId) {
  const auth = await resolveAuthenticatedUser(request, env);
  if (!auth) {
    return { ok: false, response: jsonResponse({ error: "Authentication required" }, 401) };
  }
  if (targetUserId && auth.userId !== targetUserId) {
    return { ok: false, response: jsonResponse({ error: "Forbidden" }, 403) };
  }
  return { ok: true, auth };
}

async function getFirebaseAuthToken(env) {
    if (!env.FIREBASE_WORKER_EMAIL || !env.FIREBASE_WORKER_PASSWORD) return null;
    try {
        const response = await fetch(`https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=${FIREBASE_API_KEY}`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                email: env.FIREBASE_WORKER_EMAIL,
                password: env.FIREBASE_WORKER_PASSWORD,
                returnSecureToken: true
            })
        });
        if (response.ok) {
            const data = await response.json();
            return data.idToken;
        }
    } catch (e) {
        console.error("Auth Error:", e);
    }
    return null;
}

let _fcmTokenCache = { token: null, exp: 0 };

function _pemToArrayBuffer(pem) {
  const normalized = String(pem || "")
    .replace(/\\n/g, "\n")
    .replace(/-----BEGIN PRIVATE KEY-----/g, "")
    .replace(/-----END PRIVATE KEY-----/g, "")
    .replace(/\s+/g, "");
  const bin = atob(normalized);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return bytes.buffer;
}

async function getFcmAccessToken(env) {
  if (!env.FCM_CLIENT_EMAIL || !env.FCM_PRIVATE_KEY) return null;
  const now = Math.floor(Date.now() / 1000);
  if (_fcmTokenCache.token && _fcmTokenCache.exp - 120 > now) {
    return _fcmTokenCache.token;
  }

  const headerB64 = _b64UrlEncodeBytes(new TextEncoder().encode(JSON.stringify({ alg: "RS256", typ: "JWT" })));
  const claimB64 = _b64UrlEncodeBytes(new TextEncoder().encode(JSON.stringify({
    iss: env.FCM_CLIENT_EMAIL,
    scope: "https://www.googleapis.com/auth/firebase.messaging",
    aud: "https://oauth2.googleapis.com/token",
    iat: now,
    exp: now + 3600
  })));
  const signingInput = `${headerB64}.${claimB64}`;

  const key = await crypto.subtle.importKey(
    "pkcs8",
    _pemToArrayBuffer(env.FCM_PRIVATE_KEY),
    { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" },
    false,
    ["sign"]
  );
  const sig = await crypto.subtle.sign("RSASSA-PKCS1-v1_5", key, new TextEncoder().encode(signingInput));
  const jwt = `${signingInput}.${_b64UrlEncodeBytes(new Uint8Array(sig))}`;

  const tokenRes = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: `grant_type=urn%3Aietf%3Aparams%3Aoauth%3Agrant-type%3Ajwt-bearer&assertion=${encodeURIComponent(jwt)}`
  });
  if (!tokenRes.ok) {
    const errText = await tokenRes.text();
    throw new Error(`FCM OAuth error (${tokenRes.status}): ${errText}`);
  }
  const tokenData = await tokenRes.json();
  _fcmTokenCache = {
    token: tokenData.access_token,
    exp: now + (tokenData.expires_in || 3600)
  };
  return _fcmTokenCache.token;
}

async function sendFcmTopicPush(env, topic, dataPayload) {
  const accessToken = await getFcmAccessToken(env);
  if (!accessToken) {
    return { sent: false, reason: "FCM not configured" };
  }

  const stringData = {};
  for (const [k, v] of Object.entries(dataPayload || {})) {
    stringData[k] = v === undefined || v === null ? "" : String(v);
  }

  const res = await fetch(`https://fcm.googleapis.com/v1/projects/${FIREBASE_PROJECT_ID}/messages:send`, {
    method: "POST",
    headers: {
      "Authorization": `Bearer ${accessToken}`,
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      message: {
        topic,
        data: stringData,
        android: {
          priority: "HIGH",
          ttl: "180s"
        }
      }
    })
  });

  if (!res.ok) {
    const errText = await res.text();
    throw new Error(`FCM send failed (${res.status}): ${errText}`);
  }
  const resJson = await res.json();
  return { sent: true, message_id: resJson.name || "" };
}

async function handleGenerateToken(request, env) {
  const body = await request.json();
  const { user_id } = body;
  if (!user_id) {
    return jsonResponse({ error: "User ID is required" }, 400);
  }
  const authCheck = await requireOwnerAuth(request, env, user_id);
  if (!authCheck.ok) return authCheck.response;

  // Verify user exists
  const userStr = await env.RANK_KV.get(`user:${user_id}`);
  if (!userStr) {
    return jsonResponse({ error: "User not found" }, 404);
  }

  // Generate a random token
  const token = crypto.randomUUID();

  // Save to KV with expiration of 5 minutes (300 seconds)
  await env.RANK_KV.put(`login_token:${token}`, user_id, { expirationTtl: 300 });

  return jsonResponse({ token: token }, 200);
}

async function handleConsumeToken(request, env) {
  const body = await request.json();
  const { token } = body;
  if (!token) {
    return jsonResponse({ error: "Token is required" }, 400);
  }

  const userId = await env.RANK_KV.get(`login_token:${token}`);
  if (!userId) {
    return jsonResponse({ error: "Invalid or expired token" }, 401);
  }

  // Token is single use, so delete it immediately
  await env.RANK_KV.delete(`login_token:${token}`);

  const sessionToken = await issueSessionToken(userId, env);
  return jsonResponse({ user_id: userId, token: sessionToken }, 200);
}

export default {
  async scheduled(event, env, ctx) {
    ctx.waitUntil(handleScheduledSync(env));
    ctx.waitUntil(handleScheduledPushReminders(env));
  },

  async fetch(request, env, ctx) {
    const origin = request.headers.get("Origin");

    // Block if Origin is present and doesn't match ALLOWED_ORIGIN
    if (origin && origin !== ALLOWED_ORIGIN) {
      return new Response("Forbidden", { status: 403 });
    }

    if (request.method === "OPTIONS") {
      return new Response(null, { headers: CORS_HEADERS });
    }

    const url = new URL(request.url);
    const path = url.pathname;

    try {
      if (request.method === "POST" && path === "/api/generate-token") {
        return await handleGenerateToken(request, env);
      }
      if (request.method === "POST" && path === "/api/consume-token") {
        return await handleConsumeToken(request, env);
      }
      if (request.method === "POST" && path === "/api/signup") {
        return await handleSignup(request, env);
      }
      if (request.method === "POST" && path === "/api/login") {
        return await handleLogin(request, env);
      }
      if (request.method === "POST" && path === "/api/firebase-auth") {
        return await handleFirebaseAuth(request, env);
      }
      if (request.method === "POST" && path === "/api/complete-profile") {
        return await handleCompleteProfile(request, env);
      }
      if (request.method === "POST" && path === "/api/delete-account") {
        return await handleDeleteAccount(request, env);
      }
      if (request.method === "GET" && path.startsWith("/api/user/")) {
        return await handleGetUser(request, env, path);
      }
      if (request.method === "PUT" && path.match(/^\/api\/user\/([^/]+)\/avatar$/)) {
        return await handleUpdateAvatar(request, env, path);
      }
      if (request.method === "PUT" && path.match(/^\/api\/user\/([^/]+)\/profile$/)) {
        return await handleUpdateProfile(request, env, path);
      }
      if (request.method === "GET" && path.startsWith("/api/public-user/")) {
        return await handleGetPublicUser(request, env, path);
      }
      if (request.method === "POST" && path === "/api/submit-quiz") {
        return await handleSubmitQuiz(request, env, ctx);
      }
      if (request.method === "POST" && path === "/api/submit-weekly-exam") {
        return await handleSubmitWeeklyExam(request, env, ctx);
      }
      if (request.method === "GET" && path === "/api/schools") {
        return await handleGetSchools(request, env);
      }
      if (request.method === "POST" && path === "/api/store/click-ad") {
        return await handleAdClick(request, env);
      }
      if (request.method === "POST" && path === "/api/store/sync-points") {
        return await handleSyncPoints(request, env);
      }
      if (request.method === "POST" && path === "/api/store/purchase") {
        return await handleStorePurchase(request, env);
      }
      if (request.method === "POST" && path === "/api/store/equip") {
        return await handleStoreEquip(request, env);
      }
      if (request.method === "POST" && path === "/api/bullet/lobby") {
        return await handleBulletCreateLobby(request, env);
      }
      if (request.method === "GET" && path === "/api/bullet/lobby") {
        return await handleBulletGetLobby(request, env);
      }
      if (request.method === "POST" && path === "/api/bullet/match-state") {
        return await handleBulletMatchStatePost(request, env);
      }
      if (request.method === "GET" && path === "/api/bullet/match-state") {
        return await handleBulletMatchStateGet(request, env);
      }
      if (request.method === "POST" && path === "/api/bullet/notify") {
        return await handleBulletNotify(request, env);
      }
      if (request.method === "POST" && path === "/api/admin/push-new-quiz") {
        return await handleAdminPushNewQuiz(request, env);
      }
      if (request.method === "POST" && path === "/api/push/test") {
        return await handlePushTest(request, env, ctx);
      }
      if (request.method === "POST" && path === "/api/bullet/submit-match") {
        return await handleBulletSubmitMatch(request, env);
      }
      if (request.method === "GET" && path === "/api/bullet/leaderboard") {
        return await handleGetBulletLeaderboard(request, env);
      }
      if (request.method === "GET" && path === "/api/hall-of-fame") {
        return await handleGetHallOfFame(request, env);
      }
      if (request.method === "POST" && path === "/api/admin/snapshot-hof") {
        return await handleAdminSnapshotHof(request, env);
      }
      if (request.method === "POST" && path === "/api/batch-sync") {
        return await handleBatchSync(request, env, ctx);
      }
      if (request.method === "GET" && path === "/api/leaderboard") {
        return await handleGetLeaderboards(request, env);
      }
      if (request.method === "GET" && path === "/api/admin/data") {
        return await handleAdminData(request, env);
      }
      if (request.method === "DELETE" && path.startsWith("/api/admin/user/")) {
        return await handleAdminDeleteUser(request, env, path);
      }

      return jsonResponse({ error: "Not Found" }, 404);
    } catch (err) {
      return jsonResponse({ error: "Internal Server Error", message: err.message }, 500);
    }
  },
};

function jsonResponse(body, status = 200, extraHeaders = {}) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      "Content-Type": "application/json",
      ...CORS_HEADERS,
      ...extraHeaders,
    },
  });
}

async function legacySha256(password) {
  const encoder = new TextEncoder();
  const data = encoder.encode(password);
  const hash = await crypto.subtle.digest("SHA-256", data);
  return Array.from(new Uint8Array(hash)).map(b => b.toString(16).padStart(2, "0")).join("");
}

async function hashPassword(password) {
  const saltBytes = crypto.getRandomValues(new Uint8Array(16));
  const saltHex = Array.from(saltBytes).map(b => b.toString(16).padStart(2, "0")).join("");
  const keyMaterial = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(password),
    "PBKDF2",
    false,
    ["deriveBits"]
  );
  const derived = await crypto.subtle.deriveBits(
    { name: "PBKDF2", salt: saltBytes, iterations: 100000, hash: "SHA-256" },
    keyMaterial,
    256
  );
  const hashHex = Array.from(new Uint8Array(derived)).map(b => b.toString(16).padStart(2, "0")).join("");
  return `pbkdf2$${saltHex}$${hashHex}`;
}

async function verifyPassword(password, storedHash) {
  if (!storedHash || typeof storedHash !== "string") return { ok: false, needsUpgrade: false };
  if (storedHash.startsWith("pbkdf2$")) {
    const parts = storedHash.split("$");
    if (parts.length !== 3) return { ok: false, needsUpgrade: false };
    const [, saltHex, expectedHex] = parts;
    const saltBytes = new Uint8Array(saltHex.match(/.{1,2}/g).map(b => parseInt(b, 16)));
    const keyMaterial = await crypto.subtle.importKey(
      "raw",
      new TextEncoder().encode(password),
      "PBKDF2",
      false,
      ["deriveBits"]
    );
    const derived = await crypto.subtle.deriveBits(
      { name: "PBKDF2", salt: saltBytes, iterations: 100000, hash: "SHA-256" },
      keyMaterial,
      256
    );
    const actualHex = Array.from(new Uint8Array(derived)).map(b => b.toString(16).padStart(2, "0")).join("");
    return { ok: _timingSafeEqualStr(actualHex, expectedHex), needsUpgrade: false };
  }
  const legacy = await legacySha256(password);
  return { ok: _timingSafeEqualStr(legacy, storedHash), needsUpgrade: true };
}


// ⚡ Bolt Optimization: Helper function to fetch KV keys efficiently
// This allows us to use Promise.all to fetch multiple boards concurrently
async function getRankBoard(env, key1, key2 = null) {
  let val = await env.RANK_KV.get(key1);
  if (!val && key2) {
    val = await env.RANK_KV.get(key2);
  }
  return val || "[]";
}

function generateUserId() {
  return crypto.randomUUID();
}

function getCurrentWeek() {
  const date = new Date();
  const day = (date.getDay() + 6) % 7; // Monday = 0
  date.setDate(date.getDate() - day + 3); // Nearest Thursday
  const firstThursday = new Date(date.getFullYear(), 0, 4);
  const week = Math.round(((date.getTime() - firstThursday.getTime()) / 86400000 - 3 + (firstThursday.getDay() + 6) % 7) / 7) + 1;
  return `${date.getFullYear()}-W${week.toString().padStart(2, '0')}`;
}

async function handleSignup(request, env) {
  const body = await request.json();
  const { password, name, surname, grade, school } = body;
  const username = body.username ? body.username.trim() : "";
  const email = body.email ? body.email.trim().toLowerCase() : "";

  if (!username || !password) {
    return jsonResponse({ error: "Username and password are required" }, 400);
  }

  if (email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
    return jsonResponse({ error: "Please enter a valid email address" }, 400);
  }

  // Basic password rules: min 8 chars, 1 capital, 1 number
  if (password.length < 8 || !/[A-Z]/.test(password) || !/[0-9]/.test(password)) {
    return jsonResponse({ error: "Password must be at least 8 characters long, contain at least one capital letter and one number" }, 400);
  }

  // Check if username already exists
  const existingUser = await env.RANK_KV.get(`user_by_name:${username}`);
  if (existingUser) {
    return jsonResponse({ error: "Username already taken" }, 400);
  }

  if (email) {
    const existingEmail = await env.RANK_KV.get(`user_by_email:${email}`);
    if (existingEmail) {
      return jsonResponse({ error: "Email already registered" }, 400);
    }
  }

  const userId = generateUserId();
  const passwordHash = await hashPassword(password);

  const newUser = {
    user_id: userId,
    username,
    email,
    password_hash: passwordHash,
    name: name || "",
    surname: surname || "",
    grade: grade || "grade12",
    school: school || "",
    avatar_url: "",
    math_xp: 0,
    physics_xp: 0,
    subjects_xp: {}, // new dynamic tracking
    total_xp: 0,
    personal_math_xp: 0,
    personal_physics_xp: 0,
    personal_subjects_xp: {},
    personal_total_xp: 0,
    weekly_xp: 0,
    questions_answered: 0,
    correct_answers: 0,
    accuracy_percentage: 0,
    study_streak_days: 0,
    quizzes_completed: 0,
    last_quiz_date: null,
    topic_accuracy: {},
    completed_weekly_exams: {}
  };

  await env.RANK_KV.put(`user:${userId}`, JSON.stringify(newUser));
  await env.RANK_KV.put(`user_by_name:${username}`, userId); // Map username to user_id
  if (email) {
    await env.RANK_KV.put(`user_by_email:${email}`, userId);
  }

  // Instantly place user on the leaderboards with 0 XP
  // Note: For handleSignup, we don't need ctx.waitUntil since this block is awaited or we can just await updateLeaderboards
  const currentWeek = getCurrentWeek();
  await updateLeaderboards(env, newUser, currentWeek, 0, "batch");
  await updateLeaderboardUser(env, userId, newUser);

  const token = await issueSessionToken(userId, env);
  return jsonResponse({ message: "Signup successful", user_id: userId, token });
}

async function handleLogin(request, env) {
  const body = await request.json();
  const { password } = body;
  const identifier = (body.username || body.email || body.identifier || "").trim();

  if (!identifier || !password) {
    return jsonResponse({ error: "Username/Email and password are required" }, 400);
  }

  const clientIp = request.headers.get("CF-Connecting-IP") || "unknown";
  const rateKey = `login_fail:${clientIp}:${identifier.toLowerCase()}`;
  const failCount = parseInt((await env.RANK_KV.get(rateKey)) || "0", 10);
  if (failCount >= 8) {
    return jsonResponse({ error: "Too many failed login attempts. Please try again in 5 minutes." }, 429);
  }

  let userId = await env.RANK_KV.get(`user_by_name:${identifier}`);
  if (!userId && identifier.includes("@")) {
    userId = await env.RANK_KV.get(`user_by_email:${identifier.toLowerCase()}`);
  }
  if (!userId) {
    await env.RANK_KV.put(rateKey, String(failCount + 1), { expirationTtl: 300 });
    return jsonResponse({ error: "Invalid username/email or password" }, 401);
  }

  const userDataString = await env.RANK_KV.get(`user:${userId}`);
  if (!userDataString) {
    return jsonResponse({ error: "User data not found" }, 500);
  }

  const userData = JSON.parse(userDataString);
  const pwCheck = await verifyPassword(password, userData.password_hash);

  if (!pwCheck.ok) {
    await env.RANK_KV.put(rateKey, String(failCount + 1), { expirationTtl: 300 });
    return jsonResponse({ error: "Invalid username/email or password" }, 401);
  }

  if (failCount > 0) {
    await env.RANK_KV.delete(rateKey);
  }

  let changed = false;
  if (pwCheck.needsUpgrade) {
    userData.password_hash = await hashPassword(password);
    changed = true;
  }

  const today = new Date().toISOString().split('T')[0];
  if (userData.last_active_date !== today) {
    userData.last_active_date = today;
    changed = true;
  }
  if (changed) {
    await env.RANK_KV.put(`user:${userId}`, JSON.stringify(userData));
  }

  const token = await issueSessionToken(userId, env);
  return jsonResponse({
    message: "Login successful",
    user_id: userId,
    token,
    username: userData.username,
    email: userData.email || ""
  });
}

async function handleFirebaseAuth(request, env) {
  const authHdr = request.headers.get("Authorization") || "";
  if (!authHdr.startsWith("Bearer ")) {
    return jsonResponse({ error: "Missing authentication token" }, 401);
  }
  const fbPayload = await verifyFirebaseIdToken(authHdr.slice(7).trim());
  if (!fbPayload || !fbPayload.sub) {
    return jsonResponse({ error: "Invalid authentication token" }, 401);
  }

  const fbUid = fbPayload.sub;
  const userId = await env.RANK_KV.get(`fb_uid:${fbUid}`);
  if (!userId) {
    return jsonResponse({
      needs_profile: true,
      firebase_uid: fbUid,
      email: fbPayload.email || "",
      name: fbPayload.name || ""
    });
  }

  const userDataString = await env.RANK_KV.get(`user:${userId}`);
  if (!userDataString) {
    return jsonResponse({ needs_profile: true, firebase_uid: fbUid, email: fbPayload.email || "", name: fbPayload.name || "" });
  }

  const token = await issueSessionToken(userId, env);
  return jsonResponse({ needs_profile: false, user_id: userId, token });
}

async function handleCompleteProfile(request, env) {
  const authHdr = request.headers.get("Authorization") || "";
  if (!authHdr.startsWith("Bearer ")) {
    return jsonResponse({ error: "Missing authentication token" }, 401);
  }
  const fbPayload = await verifyFirebaseIdToken(authHdr.slice(7).trim());
  if (!fbPayload || !fbPayload.sub) {
    return jsonResponse({ error: "Invalid authentication token" }, 401);
  }

  const fbUid = fbPayload.sub;
  const alreadyLinked = await env.RANK_KV.get(`fb_uid:${fbUid}`);
  if (alreadyLinked) {
    const token = await issueSessionToken(alreadyLinked, env);
    return jsonResponse({ user_id: alreadyLinked, token });
  }

  const body = await request.json();
  const username = body.username ? body.username.trim() : "";
  const grade = body.grade || "grade12";
  const school = body.school ? body.school.trim() : "";
  const name = body.name ? body.name.trim() : "";
  const surname = body.surname ? body.surname.trim() : "";

  if (!username || username.length < 3) {
    return jsonResponse({ error: "Username must be at least 3 characters" }, 400);
  }

  const existingUser = await env.RANK_KV.get(`user_by_name:${username}`);
  if (existingUser) {
    return jsonResponse({ error: "Username already taken" }, 400);
  }

  const userId = generateUserId();
  const newUser = {
    user_id: userId,
    firebase_uid: fbUid,
    email: fbPayload.email || "",
    username,
    password_hash: "",
    name,
    surname,
    grade,
    school,
    avatar_url: fbPayload.picture || "",
    math_xp: 0,
    physics_xp: 0,
    subjects_xp: {},
    total_xp: 0,
    personal_math_xp: 0,
    personal_physics_xp: 0,
    personal_subjects_xp: {},
    personal_total_xp: 0,
    weekly_xp: 0,
    questions_answered: 0,
    correct_answers: 0,
    accuracy_percentage: 0,
    study_streak_days: 0,
    quizzes_completed: 0,
    last_quiz_date: null,
    topic_accuracy: {},
    completed_weekly_exams: {}
  };

  await env.RANK_KV.put(`user:${userId}`, JSON.stringify(newUser));
  await env.RANK_KV.put(`user_by_name:${username}`, userId);
  await env.RANK_KV.put(`fb_uid:${fbUid}`, userId);
  if (fbPayload.email) {
    await env.RANK_KV.put(`user_by_email:${fbPayload.email.toLowerCase()}`, userId);
  }

  const currentWeek = getCurrentWeek();
  await updateLeaderboards(env, newUser, currentWeek, 0, "batch");
  await updateLeaderboardUser(env, userId, newUser);

  const token = await issueSessionToken(userId, env);
  return jsonResponse({ message: "Profile completed", user_id: userId, token });
}

async function handleDeleteAccount(request, env) {
  let body;
  try {
    body = await request.json();
  } catch (e) {
    return jsonResponse({ error: "Invalid JSON body" }, 400);
  }

  const password = body.password || "";
  let userId = body.user_id ? String(body.user_id).trim() : "";
  const username = body.username ? String(body.username).trim() : "";

  if (!userId && username) {
    userId = await env.RANK_KV.get(`user_by_name:${username}`);
  }
  if (!userId) {
    return jsonResponse({ error: "Invalid username or password" }, 401);
  }

  const userDataString = await env.RANK_KV.get(`user:${userId}`);
  if (!userDataString) {
    return jsonResponse({ error: "Account not found" }, 404);
  }

  const userData = JSON.parse(userDataString);
  const ownerCheck = await requireOwnerAuth(request, env, userId);
  let authorized = ownerCheck.ok;
  if (!authorized && password && userData.password_hash) {
    const pwRes = await verifyPassword(password, userData.password_hash);
    authorized = pwRes.ok;
  }
  if (!authorized) {
    return jsonResponse({ error: "Invalid credentials" }, 401);
  }

  await env.RANK_KV.delete(`user:${userId}`);
  if (userData.username) {
    await env.RANK_KV.delete(`user_by_name:${userData.username}`);
  }
  if (userData.email) {
    await env.RANK_KV.delete(`user_by_email:${userData.email.toLowerCase()}`);
  }
  if (userData.firebase_uid) {
    await env.RANK_KV.delete(`fb_uid:${userData.firebase_uid}`);
  }

  // Best-effort cleanup of pending Firebase RTDB command queue for this user
  try {
    const token = await getFirebaseAuthToken(env);
    const fbAuth = token ? `?auth=${encodeURIComponent(token)}` : "";
    await fetch(`${FIREBASE_DB_URL}/user_commands/${encodeURIComponent(userId)}.json${fbAuth}`, {
      method: "DELETE"
    });
  } catch (e) {
    console.warn("Firebase RTDB cleanup skipped:", e);
  }

  return jsonResponse({ success: true, message: "Account and associated data permanently deleted." });
}

async function handleGetUser(request, env, path) {
  const url = new URL(request.url);
  const userId = path.split("/").pop();
  if (!userId) return jsonResponse({ error: "User ID required" }, 400);
  const authCheck = await requireOwnerAuth(request, env, userId);
  if (!authCheck.ok) return authCheck.response;

  const requestedSubjectsStr = url.searchParams.get("subjects");
  const requestedSubjects = requestedSubjectsStr ? requestedSubjectsStr.split(",") : ["math", "physics"];

  const userDataString = await env.RANK_KV.get(`user:${userId}`);
  if (!userDataString) return jsonResponse({ error: "User not found" }, 404);

  const userData = JSON.parse(userDataString);

  // Exclude password hash from response
  delete userData.password_hash;

  if (!userData.grade) userData.grade = "grade12";
  const grade = userData.grade;
  if (!userData.school) userData.school = "";

  // Initialize new cosmetic fields if missing
  if (userData.dtech_points === undefined) userData.dtech_points = 0;

  // Calculate True Available Balance without mutating userData
  let pending_points = 0;
  try {
    let authQuery = "";
    if (env.FIREBASE_WORKER_EMAIL && env.FIREBASE_WORKER_PASSWORD) {
        const token = await getFirebaseAuthToken(env);
        if (token) authQuery = `?auth=${token}`;
    } else if (env.FIREBASE_SECRET) {
        authQuery = `?auth=${env.FIREBASE_SECRET}`;
    }
    const fbResponse = await fetch(`${FIREBASE_DB_URL}/user_commands/${userId}.json${authQuery}`);
    if (fbResponse.ok) {
      const commands = await fbResponse.json();
      if (commands) {
        for (const key in commands) {
          const cmd = commands[key];
          if (cmd && cmd.action === "points" && typeof cmd.points === "number") {
            pending_points += cmd.points;
          }
        }
      }
    }
  } catch (err) {
    console.error("Error fetching pending commands:", err);
  }
  userData.available_balance = userData.dtech_points + pending_points;

  if (userData.ad_clicks_today === undefined) userData.ad_clicks_today = 0;
  if (!userData.last_ad_click_date) userData.last_ad_click_date = "";
  if (!userData.last_push_claim_date) userData.last_push_claim_date = "";
  if (!userData.unlocked_cosmetics) userData.unlocked_cosmetics = [];
  if (!userData.equipped_cosmetics) userData.equipped_cosmetics = {};

  // Calculate ranks
  let rankKeys = [
    { key: "overall", args: [`leaderboard:${grade}:overall`, "leaderboard:overall"] },
    { key: "all_grades_overall", args: ["leaderboard:allgrades:overall"] }
  ];
  for (const sub of requestedSubjects) {
    rankKeys.push({ key: sub, args: [`leaderboard:${grade}:${sub}`, grade === "grade12" ? `leaderboard:${sub}` : null] });
  }
  if (!requestedSubjects.includes("math")) {
    rankKeys.push({ key: "math", args: [`leaderboard:${grade}:math`, "leaderboard:math"] });
  }
  if (!requestedSubjects.includes("physics")) {
    rankKeys.push({ key: "physics", args: [`leaderboard:${grade}:physics`, "leaderboard:physics"] });
  }

  const rankResults = await Promise.all(rankKeys.map(k => getRankBoard(env, k.args[0], k.args[1])));

  const findRank = (board) => {
    const index = board.findIndex(u => u.user_id === userId);
    return index !== -1 ? index + 1 : "-";
  };

  userData.ranks = {};
  rankKeys.forEach((k, index) => {
    userData.ranks[k.key] = findRank(JSON.parse(rankResults[index]));
  });

  delete userData.password_hash;
  return jsonResponse(userData);
}

async function handleUpdateAvatar(request, env, path) {
  const match = path.match(/^\/api\/user\/([^/]+)\/avatar$/);
  if (!match) return jsonResponse({ error: "Invalid path" }, 400);
  const userId = match[1];
  const authCheck = await requireOwnerAuth(request, env, userId);
  if (!authCheck.ok) return authCheck.response;

  const body = await request.json();
  const { avatar_url } = body;

  if (!avatar_url) {
    return jsonResponse({ error: "Avatar URL is required" }, 400);
  }

  const userDataString = await env.RANK_KV.get(`user:${userId}`);
  if (!userDataString) return jsonResponse({ error: "User not found" }, 404);

  const userData = JSON.parse(userDataString);
  userData.avatar_url = avatar_url;

  await env.RANK_KV.put(`user:${userId}`, JSON.stringify(userData));

  // Update avatar in leaderboards
  await updateLeaderboardUser(env, userId, userData);

  return jsonResponse({ message: "Avatar updated successfully", avatar_url });
}

async function handleUpdateProfile(request, env, path) {
  const match = path.match(/^\/api\/user\/([^/]+)\/profile$/);
  if (!match) return jsonResponse({ error: "Invalid path" }, 400);
  const userId = match[1];
  const authCheck = await requireOwnerAuth(request, env, userId);
  if (!authCheck.ok) return authCheck.response;

  const body = await request.json();
  const { name, surname, password, current_password, grade, school } = body;
  const username = body.username ? body.username.trim() : undefined;

  const userDataString = await env.RANK_KV.get(`user:${userId}`);
  if (!userDataString) return jsonResponse({ error: "User not found" }, 404);

  const userData = JSON.parse(userDataString);
  const oldGrade = userData.grade || "grade12";


  // If username changes, check availability and update mapping
  if (username && username !== userData.username) {
    const existingUser = await env.RANK_KV.get(`user_by_name:${username}`);
    if (existingUser) {
      return jsonResponse({ error: "Username already taken" }, 400);
    }
    await env.RANK_KV.delete(`user_by_name:${userData.username}`);
    await env.RANK_KV.put(`user_by_name:${username}`, userId);
    userData.username = username;
  }

  if (name !== undefined) userData.name = name;
  if (surname !== undefined) userData.surname = surname;
  if (grade !== undefined) userData.grade = grade;
  if (!userData.grade) userData.grade = "grade12";
  if (school !== undefined) userData.school = school;

  if (password) {
    if (userData.password_hash) {
      if (!current_password) {
        return jsonResponse({ error: "Current password is required to set a new password" }, 400);
      }
      const curCheck = await verifyPassword(current_password, userData.password_hash);
      if (!curCheck.ok) {
        return jsonResponse({ error: "Current password is incorrect" }, 401);
      }
    }
    if (password.length < 8 || !/[A-Z]/.test(password) || !/[0-9]/.test(password)) {
      return jsonResponse({ error: "Password must be at least 8 characters long, contain at least one capital letter and one number" }, 400);
    }
    userData.password_hash = await hashPassword(password);
  }

  await env.RANK_KV.put(`user:${userId}`, JSON.stringify(userData));

  // Update profile details in leaderboards
  await updateLeaderboardUser(env, userId, userData);

  return jsonResponse({ message: "Profile updated successfully" });
}

async function updateLeaderboardUser(env, userId, userData) {
  const currentWeek = getCurrentWeek();
  const grade = userData.grade || "grade12";

  // Update overall and weekly dynamically, plus any subject leaderboards the user might be in.
  // Instead of hardcoding keys, we scan standard keys + subject keys found in userData.subjects_xp
  const baseKeys = [
    `leaderboard:${grade}:overall`, `leaderboard:${grade}:weekly:${currentWeek}`,
    "leaderboard:allgrades:overall", `leaderboard:allgrades:weekly:${currentWeek}`,
    "leaderboard:overall", `leaderboard:weekly:${currentWeek}`
  ];

  const subjects = Object.keys(userData.subjects_xp || {});
  // Legacy subjects
  if (!subjects.includes("math")) subjects.push("math");
  if (!subjects.includes("physics")) subjects.push("physics");

  for (const sub of subjects) {
    baseKeys.push(`leaderboard:${grade}:${sub}`);
    baseKeys.push(`leaderboard:allgrades:${sub}`);
    baseKeys.push(`leaderboard:${sub}`);
  }

  for (const key of baseKeys) {
    let boardStr = await env.RANK_KV.get(key);
    if (!boardStr) continue;

    let board = JSON.parse(boardStr);

    let updated = false;
    for (let i = 0; i < board.length; i++) {
      if (board[i].user_id === userId) {
        // Only update if there's an actual change in the profile fields
        if (
          board[i].username !== userData.username ||
          board[i].name !== userData.name ||
          board[i].surname !== userData.surname ||
          board[i].avatar_url !== userData.avatar_url ||
          JSON.stringify(board[i].equipped_cosmetics || {}) !== JSON.stringify(userData.equipped_cosmetics || {})
        ) {
          board[i].username = userData.username;
          board[i].name = userData.name;
          board[i].surname = userData.surname;
          board[i].avatar_url = userData.avatar_url;
          board[i].equipped_cosmetics = userData.equipped_cosmetics || {};
          updated = true;
        }
        break;
      }
    }

    if (updated) {
      await env.RANK_KV.put(key, JSON.stringify(board));
    }
  }
}

async function handleGetPublicUser(request, env, path) {
  const url = new URL(request.url);
  const username = decodeURIComponent(path.split("/").pop()).trim();
  if (!username) return jsonResponse({ error: "Username required" }, 400);

  const requestedSubjectsStr = url.searchParams.get("subjects");
  const requestedSubjects = requestedSubjectsStr ? requestedSubjectsStr.split(",") : ["math", "physics"];

  const userId = await env.RANK_KV.get(`user_by_name:${username}`);
  if (!userId) return jsonResponse({ error: "User not found" }, 404);

  const userDataString = await env.RANK_KV.get(`user:${userId}`);
  if (!userDataString) return jsonResponse({ error: "User data not found" }, 500);

  const userData = JSON.parse(userDataString);

  // Exclude sensitive info
  const publicData = {
    user_id: userId,
    username: userData.username,
    name: userData.name,
    surname: userData.surname,
    grade: userData.grade || "grade12",
    school: userData.school || "",
    avatar_url: userData.avatar_url || "",
    total_xp: userData.total_xp || 0,
    personal_total_xp: userData.personal_total_xp || 0,
    questions_answered: userData.questions_answered || 0,
    correct_answers: userData.correct_answers || 0,
    accuracy_percentage: userData.accuracy_percentage || 0,
    study_streak_days: userData.study_streak_days || 0,
    bullet_elo: userData.bullet_elo || 1000,
    bullet_wins: userData.bullet_wins || 0,
    bullet_matches: userData.bullet_matches || 0,
    bullet_streak: userData.bullet_streak || 0,
    bullet_best_streak: userData.bullet_best_streak || 0,
    topic_accuracy: userData.topic_accuracy || {},
    completed_weekly_exams: userData.completed_weekly_exams || {},
    equipped_cosmetics: userData.equipped_cosmetics || {}
  };

  if (!userData.grade) userData.grade = "grade12";
  const grade = userData.grade;

  // Calculate ranks
  let rankKeys = [
    { key: "overall", args: [`leaderboard:${grade}:overall`, "leaderboard:overall"] },
    { key: "all_grades_overall", args: ["leaderboard:allgrades:overall"] }
  ];
  for (const sub of requestedSubjects) {
    rankKeys.push({ key: sub, args: [`leaderboard:${grade}:${sub}`, grade === "grade12" ? `leaderboard:${sub}` : null] });
  }
  if (!requestedSubjects.includes("math")) {
    rankKeys.push({ key: "math", args: [`leaderboard:${grade}:math`, "leaderboard:math"] });
  }
  if (!requestedSubjects.includes("physics")) {
    rankKeys.push({ key: "physics", args: [`leaderboard:${grade}:physics`, "leaderboard:physics"] });
  }

  const rankResults = await Promise.all(rankKeys.map(k => getRankBoard(env, k.args[0], k.args[1])));

  const findRank = (board) => {
    const index = board.findIndex(u => u.user_id === userId);
    return index !== -1 ? index + 1 : "-";
  };

  publicData.ranks = {};
  rankKeys.forEach((k, index) => {
    publicData.ranks[k.key] = findRank(JSON.parse(rankResults[index]));
  });

  return jsonResponse(publicData, 200, {
    "Cache-Control": "public, max-age=60"
  });
}

async function handleSubmitQuiz(request, env, ctx) {
  const body = await request.json();
  const { user_id, subject, topic } = body;
  const total_questions = Math.max(1, Math.min(100, parseInt(body.total_questions, 10) || 0));
  const correct_answers = Math.max(0, Math.min(total_questions, parseInt(body.correct_answers, 10) || 0));

  if (!user_id || !subject || !topic || body.total_questions === undefined || body.correct_answers === undefined) {
    return jsonResponse({ error: "Missing required fields" }, 400);
  }
  const authCheck = await requireOwnerAuth(request, env, user_id);
  if (!authCheck.ok) return authCheck.response;

  const userDataString = await env.RANK_KV.get(`user:${user_id}`);
  if (!userDataString) return jsonResponse({ error: "User not found" }, 404);

  let userData = JSON.parse(userDataString);

  // Initialize new personal XP fields if they don't exist
  if (userData.personal_total_xp === undefined) userData.personal_total_xp = userData.total_xp || 0;
  if (userData.personal_math_xp === undefined) userData.personal_math_xp = userData.math_xp || 0;
  if (userData.personal_physics_xp === undefined) userData.personal_physics_xp = userData.physics_xp || 0;
  if (userData.subjects_xp === undefined) userData.subjects_xp = {};
  if (userData.personal_subjects_xp === undefined) userData.personal_subjects_xp = {};

  // Map legacy mathematics to math
  const normalizedSubject = subject === "mathematics" ? "math" : subject;

  // Personal XP: +5 per correct answer (clamped anti-farming cap)
  const rawPersonalXp = body.personalXp !== undefined ? Number(body.personalXp) : correct_answers * 5;
  const personalXpEarned = Math.max(0, Math.min(total_questions * 25, Number.isFinite(rawPersonalXp) ? rawPersonalXp : 0));
  userData.personal_total_xp += personalXpEarned;
  if (normalizedSubject === "math") {
    userData.personal_math_xp += personalXpEarned;
  } else if (normalizedSubject === "physics") {
    userData.personal_physics_xp += personalXpEarned;
  }

  if (!userData.personal_subjects_xp[normalizedSubject]) userData.personal_subjects_xp[normalizedSubject] = 0;
  userData.personal_subjects_xp[normalizedSubject] += personalXpEarned;

  // Public/Ranked XP and Streak Logic
  const scorePercentage = total_questions > 0 ? (correct_answers / total_questions) * 100 : 0;
  const passedThreshold = scorePercentage >= 50; // New minimum threshold requirement

  let publicXpEarned = 0;
  const currentWeek = getCurrentWeek();
  const today = new Date().toISOString().split('T')[0];

  if (passedThreshold) {
    const rawPublicXpEarned = body.publicXp !== undefined ? body.publicXp : correct_answers * 5;

    // Daily cap logic is now handled strictly by the frontend before sending payload,
    // but we still update the streak and last_active_date here.
    if (userData.last_quiz_date !== today) {
      userData.daily_xp = 0;
      userData.last_quiz_date = today;

      // Manage streak only if they pass
      const yesterday = new Date();
      yesterday.setDate(yesterday.getDate() - 1);
      const yesterdayStr = yesterday.toISOString().split('T')[0];
      if (userData.last_active_date === yesterdayStr) {
        userData.study_streak_days += 1;
      } else if (userData.last_active_date !== today) {
        userData.study_streak_days = 1;
      }
    }

    userData.last_active_date = today;

    // We trust the frontend's calculation for publicXpEarned (with a hard sanity cap just in case)
    publicXpEarned = Math.min(rawPublicXpEarned, correct_answers * 5); // Sanity max per quiz to prevent injection, but allows full legit XP

    userData.daily_xp = (userData.daily_xp || 0) + publicXpEarned;

    if (normalizedSubject === "math") {
      userData.math_xp += publicXpEarned;
    } else if (normalizedSubject === "physics") {
      userData.physics_xp += publicXpEarned;
    }

    if (!userData.subjects_xp[normalizedSubject]) userData.subjects_xp[normalizedSubject] = 0;
    userData.subjects_xp[normalizedSubject] += publicXpEarned;

    userData.total_xp += publicXpEarned;

    // Update weekly XP (reset if new week)
    if (userData.last_week !== currentWeek) {
      userData.weekly_xp = 0;
      userData.last_week = currentWeek;
    }
    userData.weekly_xp += publicXpEarned;
  } else {
    // Did not pass the threshold. Still reset weekly xp logic if it's a new week so old data isn't kept.
    if (userData.last_week !== currentWeek) {
      userData.weekly_xp = 0;
      userData.last_week = currentWeek;
    }
  }

  // Always update global stats regardless of score
  userData.questions_answered += total_questions;
  userData.correct_answers += correct_answers;
  if (body.rewarded_completions !== undefined) {
      userData.rewarded_completions = { ...(userData.rewarded_completions || {}), ...body.rewarded_completions };
  } else if (publicXpEarned > 0) {
      if (!userData.rewarded_completions) userData.rewarded_completions = {};
      const historyKey = `${normalizedSubject}_${topic}`;
      userData.rewarded_completions[historyKey] = (userData.rewarded_completions[historyKey] || 0) + 1;
  }
  userData.accuracy_percentage = userData.questions_answered > 0 ? Math.round((userData.correct_answers / userData.questions_answered) * 100) : 0;
  userData.quizzes_completed += 1;

  // Topic accuracy
  if (!userData.topic_accuracy[topic]) {
    userData.topic_accuracy[topic] = { correct: 0, total: 0 };
  }
  userData.topic_accuracy[topic].correct += correct_answers;
  userData.topic_accuracy[topic].total += total_questions;

  const currentMonth = getCurrentMonthSAST();
  ensureMonthlyBucket(userData, currentMonth);
  userData.monthly_questions_answered = (userData.monthly_questions_answered || 0) + total_questions;
  userData.monthly_correct_answers = (userData.monthly_correct_answers || 0) + correct_answers;
  userData.monthly_quizzes_completed = (userData.monthly_quizzes_completed || 0) + 1;
  userData.monthly_accuracy = userData.monthly_questions_answered > 0
    ? Math.round((userData.monthly_correct_answers / userData.monthly_questions_answered) * 100)
    : 0;
  if (publicXpEarned > 0) {
    userData.monthly_xp = (userData.monthly_xp || 0) + publicXpEarned;
    if (!userData.monthly_subjects_xp) userData.monthly_subjects_xp = {};
    if (normalizedSubject && normalizedSubject !== "batch") {
      userData.monthly_subjects_xp[normalizedSubject] = (userData.monthly_subjects_xp[normalizedSubject] || 0) + publicXpEarned;
    }
  }

  await env.RANK_KV.put(`user:${user_id}`, JSON.stringify(userData));

  // Update leaderboards sequentially to prevent race conditions during high load
  if (publicXpEarned > 0) {
    await updateLeaderboards(env, userData, currentWeek, publicXpEarned, normalizedSubject);
    await updateMonthlyLeaderboard(env, userData, currentMonth, normalizedSubject);
  }

  return jsonResponse({
    message: "Quiz submitted successfully",
    xp_earned: publicXpEarned,
    personal_xp_earned: personalXpEarned,
    passed_threshold: passedThreshold,
    score_percentage: scorePercentage
  });
}

async function handleSubmitWeeklyExam(request, env, ctx) {
  const body = await request.json();
  const { user_id, subject, exam_week } = body;
  const total_questions = Math.max(1, Math.min(100, parseInt(body.total_questions, 10) || 0));
  const correct_answers = Math.max(0, Math.min(total_questions, parseInt(body.correct_answers, 10) || 0));

  if (!user_id || !subject || !exam_week || body.total_questions === undefined || body.correct_answers === undefined) {
    return jsonResponse({ error: "Missing required fields" }, 400);
  }
  const authCheck = await requireOwnerAuth(request, env, user_id);
  if (!authCheck.ok) return authCheck.response;

  const userDataString = await env.RANK_KV.get(`user:${user_id}`);
  if (!userDataString) return jsonResponse({ error: "User not found" }, 404);

  let userData = JSON.parse(userDataString);

  if (userData.completed_weekly_exams === undefined) userData.completed_weekly_exams = {};

  const examKey = `${exam_week}_${subject}`;
  if (userData.completed_weekly_exams[examKey]) {
    return jsonResponse({ error: "Weekly exam already completed for this subject" }, 403);
  }

  // Mark as completed
  userData.completed_weekly_exams[examKey] = {
    date: new Date().toISOString(),
    score: correct_answers,
    total: total_questions
  };

  if (userData.personal_total_xp === undefined) userData.personal_total_xp = userData.total_xp || 0;
  if (userData.subjects_xp === undefined) userData.subjects_xp = {};
  if (userData.personal_subjects_xp === undefined) userData.personal_subjects_xp = {};

  const normalizedSubject = subject === "mathematics" ? "math" : subject;

  const scorePercentage = total_questions > 0 ? (correct_answers / total_questions) * 100 : 0;

  let bonusXp = 0;
  let examXpEarned = body.totalXp !== undefined ? Math.max(0, Math.min(total_questions * 30, Number(body.totalXp) || 0)) : 0;
  let pointsEarned = body.points !== undefined ? Math.max(0, Math.min(500, Number(body.points) || 0)) : 0;

  if (body.totalXp === undefined && scorePercentage >= 40) {
    let base_xp = correct_answers * 8;

    if (scorePercentage > 80) {
        if (scorePercentage >= 95) bonusXp = 150;
        else if (scorePercentage >= 90) bonusXp = 100;
        else bonusXp = 50;
    }
    examXpEarned = base_xp + bonusXp;
    pointsEarned = examXpEarned * 2;
  }

  const currentWeek = getCurrentWeek();

  // Note: Weekly exam points bypass the daily cap!

  if (examXpEarned > 0) {
      // Update Personal XP
      userData.personal_total_xp += examXpEarned;
      if (!userData.personal_subjects_xp[normalizedSubject]) userData.personal_subjects_xp[normalizedSubject] = 0;
      userData.personal_subjects_xp[normalizedSubject] += examXpEarned;

      // Update Public XP
      userData.total_xp += examXpEarned;
      if (!userData.subjects_xp[normalizedSubject]) userData.subjects_xp[normalizedSubject] = 0;
      userData.subjects_xp[normalizedSubject] += examXpEarned;

      // Legacy fields mapping
      if (normalizedSubject === "math") {
        userData.math_xp += examXpEarned;
        if (userData.personal_math_xp === undefined) userData.personal_math_xp = userData.math_xp || 0;
        userData.personal_math_xp += examXpEarned;
      } else if (normalizedSubject === "physics") {
        userData.physics_xp += examXpEarned;
        if (userData.personal_physics_xp === undefined) userData.personal_physics_xp = userData.physics_xp || 0;
        userData.personal_physics_xp += examXpEarned;
      }

      if (userData.dtech_points === undefined) userData.dtech_points = 0;
      userData.dtech_points += pointsEarned;
  }

  // Update weekly XP
  if (userData.last_week !== currentWeek) {
    userData.weekly_xp = 0;
    userData.last_week = currentWeek;
  }
  userData.weekly_xp += examXpEarned;

  // Global stats
  userData.questions_answered += total_questions;
  userData.correct_answers += correct_answers;
  if (body.rewarded_completions !== undefined) {
      userData.rewarded_completions = { ...(userData.rewarded_completions || {}), ...body.rewarded_completions };
  } else if (examXpEarned > 0) {
      if (!userData.rewarded_completions) userData.rewarded_completions = {};
      const historyKey = `${normalizedSubject}_${typeof topic !== 'undefined' ? topic : 'weekly_exam'}`;
      userData.rewarded_completions[historyKey] = (userData.rewarded_completions[historyKey] || 0) + 1;
  }
  userData.accuracy_percentage = userData.questions_answered > 0 ? Math.round((userData.correct_answers / userData.questions_answered) * 100) : 0;
  userData.quizzes_completed += 1;

  const today = new Date().toISOString().split('T')[0];
  userData.last_active_date = today;

  const currentMonth = getCurrentMonthSAST();
  ensureMonthlyBucket(userData, currentMonth);
  userData.monthly_questions_answered = (userData.monthly_questions_answered || 0) + total_questions;
  userData.monthly_correct_answers = (userData.monthly_correct_answers || 0) + correct_answers;
  userData.monthly_quizzes_completed = (userData.monthly_quizzes_completed || 0) + 1;
  userData.monthly_accuracy = userData.monthly_questions_answered > 0
    ? Math.round((userData.monthly_correct_answers / userData.monthly_questions_answered) * 100)
    : 0;
  if (examXpEarned > 0) {
    userData.monthly_xp = (userData.monthly_xp || 0) + examXpEarned;
    if (!userData.monthly_subjects_xp) userData.monthly_subjects_xp = {};
    if (normalizedSubject && normalizedSubject !== "batch") {
      userData.monthly_subjects_xp[normalizedSubject] = (userData.monthly_subjects_xp[normalizedSubject] || 0) + examXpEarned;
    }
  }

  await env.RANK_KV.put(`user:${user_id}`, JSON.stringify(userData));

  if (examXpEarned > 0) {
    await updateLeaderboards(env, userData, currentWeek, examXpEarned, normalizedSubject);
    await updateMonthlyLeaderboard(env, userData, currentMonth, normalizedSubject);
  }

  return jsonResponse({
    message: "Weekly exam submitted successfully",
    xp_earned: examXpEarned,
    bonus_xp: bonusXp,
    score_percentage: scorePercentage
  });
}

async function updateLeaderboards(env, user, currentWeek, publicXpEarned, subject) {
  const updateBoard = async (key, sortByField, isDynamicSubject = false) => {
    if (isDynamicSubject && (subject === "batch" || !subject)) return;
    let boardStr = await env.RANK_KV.get(key) || "[]";
    let board = JSON.parse(boardStr);

    let xpVal = isDynamicSubject ? user.subjects_xp[subject] : user[sortByField];
    if (xpVal === undefined) xpVal = 0;

    const existingIndex = board.findIndex(u => u.user_id === user.user_id);
    const wasInBoard = existingIndex !== -1;
    const existingEntry = wasInBoard ? board[existingIndex] : null;

    // Fast return if the user isn't in the top 1000 and their new XP wouldn't put them there
    if (!wasInBoard && board.length >= 1000 && xpVal <= board[board.length - 1].xp) {
      return;
    }

    // Fast return if the user is in the board but nothing changed (no XP gained, no cosmetic changes relevant here)
    if (wasInBoard && existingEntry.xp === xpVal) {
      // updateLeaderboards is mainly for XP sorting. If XP hasn't changed, updateLeaderboardUser handles profile updates.
      return;
    }

    // Remove existing entry
    board = board.filter(u => u.user_id !== user.user_id);

    // Add new entry
    board.push({
      user_id: user.user_id,
      username: user.username,
      name: user.name,
      surname: user.surname,
      avatar_url: user.avatar_url,
      equipped_cosmetics: user.equipped_cosmetics || {},
      xp: xpVal
    });

    // Sort and keep top (e.g., top 1000)
    board.sort((a, b) => b.xp - a.xp);
    if (board.length > 1000) board = board.slice(0, 1000);

    await env.RANK_KV.put(key, JSON.stringify(board));
  };

  const grade = user.grade || "grade12";

  // Update school leaderboard if user has a school and earned public XP
  let schoolPromise = Promise.resolve();
  if (user.school && publicXpEarned && publicXpEarned > 0) {
    schoolPromise = (async () => {
      const schoolKey = "leaderboard:schools:overall";
      let schoolBoardStr = await env.RANK_KV.get(schoolKey) || "[]";
      let schoolBoard = JSON.parse(schoolBoardStr);

      let schoolEntry = schoolBoard.find(s => s.school_name === user.school);
      if (schoolEntry) {
        schoolEntry.xp += publicXpEarned;
      } else {
        schoolBoard.push({
          school_name: user.school,
          xp: publicXpEarned
        });
      }

      schoolBoard.sort((a, b) => b.xp - a.xp);
      await env.RANK_KV.put(schoolKey, JSON.stringify(schoolBoard));
    })();
  }

  const promises = [
    schoolPromise,
    updateBoard(`leaderboard:${grade}:overall`, "total_xp"),
    updateBoard(`leaderboard:${grade}:weekly:${currentWeek}`, "weekly_xp"),
    updateBoard("leaderboard:allgrades:overall", "total_xp"),
    updateBoard(`leaderboard:allgrades:weekly:${currentWeek}`, "weekly_xp"),
    updateBoard(`leaderboard:${grade}:${subject}`, subject, true),
    updateBoard(`leaderboard:allgrades:${subject}`, subject, true)
  ];

  // For backwards compatibility, update old math/physics paths if needed
  if (subject === "math" || subject === "physics") {
      promises.push(updateBoard(`leaderboard:${grade}:${subject}`, `${subject}_xp`));
      promises.push(updateBoard(`leaderboard:allgrades:${subject}`, `${subject}_xp`));
  }

  await Promise.all(promises);
}

async function handleScheduledSync(env) {
  try {
    let authQuery = "";
    if (env.FIREBASE_WORKER_EMAIL && env.FIREBASE_WORKER_PASSWORD) {
        const token = await getFirebaseAuthToken(env);
        if (token) authQuery = `?auth=${token}`;
    } else if (env.FIREBASE_SECRET) {
        authQuery = `?auth=${env.FIREBASE_SECRET}`;
    }
    const fbResponse = await fetch(`${FIREBASE_DB_URL}/user_commands.json${authQuery}`);
    if (!fbResponse.ok) return;

    const allUsersCommands = await fbResponse.json();
    if (!allUsersCommands) return;

    const today = new Date().toISOString().split("T")[0];
    const currentWeek = getCurrentWeek();

    for (const userId in allUsersCommands) {
      const commandsObj = allUsersCommands[userId];
      if (!commandsObj) continue;

      const userDataString = await env.RANK_KV.get(`user:${userId}`);
      if (!userDataString) continue;

      let userData = JSON.parse(userDataString);
      let xpGained = false;
      let totalXpEarned = 0;
      let subjectsToUpdate = new Set();

      // Convert object to array and sort by timestamp
      const commands = Object.values(commandsObj);
      commands.sort((a, b) => a.timestamp - b.timestamp);

      // Track processed IDs to avoid duplicates
      if (!userData.processed_commands) userData.processed_commands = [];
      const MAX_PROCESSED_HISTORY = 100;

      for (const cmd of commands) {
          if (userData.processed_commands.includes(cmd.unique_id)) continue;

          if (cmd.action === "quiz") {
              userData.personal_total_xp = (userData.personal_total_xp || 0) + (cmd.personalXp || 0);

              const mappedSubject = cmd.subject === "mathematics" ? "math" : cmd.subject;

              if (mappedSubject === "math") userData.personal_math_xp = (userData.personal_math_xp || 0) + (cmd.personalXp || 0);
              else if (mappedSubject === "physics") userData.personal_physics_xp = (userData.personal_physics_xp || 0) + (cmd.personalXp || 0);

              if (!userData.personal_subjects_xp) userData.personal_subjects_xp = {};
              userData.personal_subjects_xp[mappedSubject] = (userData.personal_subjects_xp[mappedSubject] || 0) + (cmd.personalXp || 0);

              if (cmd.passed) {
                  userData.last_quiz_date = cmd.date;
                  userData.last_active_date = cmd.date;

                  userData.daily_xp = (userData.daily_xp || 0) + (cmd.publicXp || 0);
                  if (mappedSubject === "math") userData.math_xp = (userData.math_xp || 0) + (cmd.publicXp || 0);
                  else if (mappedSubject === "physics") userData.physics_xp = (userData.physics_xp || 0) + (cmd.publicXp || 0);

                  if (!userData.subjects_xp) userData.subjects_xp = {};
                  userData.subjects_xp[mappedSubject] = (userData.subjects_xp[mappedSubject] || 0) + (cmd.publicXp || 0);
                  userData.total_xp = (userData.total_xp || 0) + (cmd.publicXp || 0);

                  xpGained = true;
                  totalXpEarned += (cmd.publicXp || 0);
                  subjectsToUpdate.add(mappedSubject);
              }

              userData.questions_answered = (userData.questions_answered || 0) + (cmd.totalQs || 0);
              userData.correct_answers = (userData.correct_answers || 0) + (cmd.correct || 0);
              userData.quizzes_completed = (userData.quizzes_completed || 0) + 1;

              if (cmd.topic && cmd.totalQs) {
                  if (!userData.topic_accuracy) userData.topic_accuracy = {};
                  if (!userData.topic_accuracy[cmd.topic]) {
                      userData.topic_accuracy[cmd.topic] = { correct: 0, total: 0 };
                  }
                  userData.topic_accuracy[cmd.topic].correct += cmd.correct;
                  userData.topic_accuracy[cmd.topic].total += cmd.totalQs;
              }

              if (!userData.quiz_history) userData.quiz_history = {};
              const historyKey = `${mappedSubject}_${cmd.topic}`;
              userData.quiz_history[historyKey] = (userData.quiz_history[historyKey] || 0) + 1;

          } else if (cmd.action === "weekly") {
              if (!userData.completed_weekly_exams) userData.completed_weekly_exams = {};
              if (!userData.completed_weekly_exams[cmd.examKey]) {
                  userData.completed_weekly_exams[cmd.examKey] = {
                      date: new Date().toISOString(),
                      score: cmd.score,
                      total: cmd.totalQs
                  };
                  userData.personal_total_xp = (userData.personal_total_xp || 0) + (cmd.totalXp || 0);
                  if (!userData.personal_subjects_xp) userData.personal_subjects_xp = {};
                  userData.personal_subjects_xp[cmd.subject] = (userData.personal_subjects_xp[cmd.subject] || 0) + (cmd.totalXp || 0);

                  userData.total_xp = (userData.total_xp || 0) + (cmd.totalXp || 0);
                  if (!userData.subjects_xp) userData.subjects_xp = {};
                  userData.subjects_xp[cmd.subject] = (userData.subjects_xp[cmd.subject] || 0) + (cmd.totalXp || 0);

                  xpGained = true;
                  totalXpEarned += (cmd.totalXp || 0);
                  subjectsToUpdate.add(cmd.subject);
              }
              userData.questions_answered = (userData.questions_answered || 0) + (cmd.totalQs || 0);
              userData.correct_answers = (userData.correct_answers || 0) + (cmd.score || 0);
              userData.quizzes_completed = (userData.quizzes_completed || 0) + 1;

          } else if (cmd.action === "points") {
              userData.dtech_points = (userData.dtech_points || 0) + (cmd.points || 0);
          }

          userData.processed_commands.push(cmd.unique_id);
          // Keep processed commands list manageable
          if (userData.processed_commands.length > MAX_PROCESSED_HISTORY) {
              userData.processed_commands.shift();
          }
      }

      if (userData.questions_answered > 0) {
          userData.accuracy_percentage = Math.round((userData.correct_answers / userData.questions_answered) * 100);
      } else {
          userData.accuracy_percentage = 0;
      }

      const oldLevel = userData.level || 1;
      userData.level = Math.floor((userData.personal_total_xp || userData.total_xp || 0) / 100) + 1;

      // Save back to KV
      await env.RANK_KV.put(`user:${userId}`, JSON.stringify(userData));

      // Process sequentially to prevent leaderboard race conditions
      if (xpGained || totalXpEarned > 0) {
          await updateLeaderboards(env, userData, currentWeek, totalXpEarned, "batch");
          for (const subj of subjectsToUpdate) {
              await updateLeaderboards(env, userData, currentWeek, 0, subj);
          }
      }
      await updateLeaderboardUser(env, userId, userData);

      // Safe Delete from Firebase
      // Delete only the successfully processed commands to avoid race condition with new incoming commands
      const patchObj = {};
      for (const cmd of commands) {
          patchObj[cmd.unique_id] = null;
      }
      await fetch(`${FIREBASE_DB_URL}/user_commands/${userId}.json${authQuery}`, {
          method: 'PATCH',
          body: JSON.stringify(patchObj)
      });
    }
  } catch (e) {
    console.error("Scheduled Sync Failed:", e);
  }
}

async function handleBatchSync(request, env, ctx) {
  const body = await request.json();
  const { user_id, queue } = body;

  if (!user_id || !Array.isArray(queue)) {
    return jsonResponse({ error: "Missing user_id or invalid queue" }, 400);
  }

  const userDataString = await env.RANK_KV.get(`user:${user_id}`);
  if (!userDataString) return jsonResponse({ error: "User not found" }, 404);

  let userData = JSON.parse(userDataString);
  let totalXpEarned = 0;
  let totalPointsEarned = 0;
  let xpGained = false; // To know if we should update leaderboard asynchronously
  let today = new Date().toISOString().split("T")[0];
  let subjectsToUpdate = new Set();

  for (const item of queue) {
    if (item.url.includes('/api/submit-quiz')) {
      const { subject, topic, total_questions, correct_answers } = item.data;
      if (!subject || !topic || total_questions === undefined || correct_answers === undefined) continue;

      // Initialize fields
      if (userData.personal_total_xp === undefined) userData.personal_total_xp = userData.total_xp || 0;
      if (userData.personal_math_xp === undefined) userData.personal_math_xp = userData.math_xp || 0;
      if (userData.personal_physics_xp === undefined) userData.personal_physics_xp = userData.physics_xp || 0;
      if (userData.subjects_xp === undefined) userData.subjects_xp = {};
      if (userData.personal_subjects_xp === undefined) userData.personal_subjects_xp = {};

      const mappedSubject = subject === "mathematics" ? "math" : subject;
      const historyKey = `${mappedSubject}_${topic}`;
      const percentage = (correct_answers / total_questions) * 100;
      const passed = percentage >= 50;

      if (userData.quiz_history === undefined) userData.quiz_history = {};
      const attempts = userData.quiz_history[historyKey] || 0;


      let xpEarned = item.data.publicXp !== undefined ? item.data.publicXp : 0;
      let personalXpEarned = item.data.personalXp !== undefined ? item.data.personalXp : (passed ? 50 : 0); // rough fallback
      let pointsEarned = xpEarned > 0 ? Math.floor(xpEarned / 5) : 0; // Fallback heuristic if not provided
      if (item.data.points !== undefined) pointsEarned = item.data.points;

      // Fallback to legacy logic if frontend didn't send publicXp
      if (item.data.publicXp === undefined && passed && attempts < 3) {
        if (attempts === 0) {
          xpEarned = 50;
          pointsEarned = 10;
        } else if (attempts === 1) {
          xpEarned = 25;
          pointsEarned = 5;
        } else if (attempts === 2) {
          xpEarned = 10;
          pointsEarned = 2;
        }
        personalXpEarned = xpEarned;
      }

      if (item.data.publicXp !== undefined || (passed && attempts < 3)) {

        userData.personal_total_xp += personalXpEarned;
        userData.total_xp += xpEarned; // Decouple total_xp from personal_total_xp

        if (mappedSubject === "math") {
          userData.personal_math_xp += personalXpEarned;
          userData.math_xp += xpEarned;
        } else if (mappedSubject === "physics") {
          userData.personal_physics_xp += personalXpEarned;
          userData.physics_xp += xpEarned;
        } else {
          userData.personal_subjects_xp[mappedSubject] = (userData.personal_subjects_xp[mappedSubject] || 0) + personalXpEarned;
          userData.subjects_xp[mappedSubject] = (userData.subjects_xp[mappedSubject] || 0) + xpEarned;
        }


        if (userData.dtech_points === undefined) userData.dtech_points = 0;
        userData.dtech_points += pointsEarned;

        totalXpEarned += xpEarned;
        totalPointsEarned += pointsEarned;
        xpGained = true;
        subjectsToUpdate.add(mappedSubject);
      }

      userData.quiz_history[historyKey] = attempts + 1;
      if (item.data.rewarded_completions !== undefined) {
          userData.rewarded_completions = { ...(userData.rewarded_completions || {}), ...item.data.rewarded_completions };
      } else if (item.data.publicXp > 0) {
          if (!userData.rewarded_completions) userData.rewarded_completions = {};
          userData.rewarded_completions[historyKey] = (userData.rewarded_completions[historyKey] || 0) + 1;
      }

    } else if (item.url.includes('/api/submit-weekly-exam')) {
      const { subject, exam_week, total_questions, correct_answers } = item.data;
      if (!subject || !exam_week || total_questions === undefined || correct_answers === undefined) continue;

      if (userData.completed_weekly_exams === undefined) userData.completed_weekly_exams = {};
      const examKey = `${exam_week}_${subject}`;

      if (userData.completed_weekly_exams[examKey]) continue;

      userData.completed_weekly_exams[examKey] = {
        score: correct_answers,
        total: total_questions,
        date: today
      };

      const percentage = (correct_answers / total_questions) * 100;
      const passed = percentage >= 40;


      let bonusXp = 0;
      let xpEarned = item.data.totalXp !== undefined ? item.data.totalXp : 0;
      let personalXpEarned = item.data.totalXp !== undefined ? item.data.totalXp : 0; // Same for weekly
      let pointsEarned = item.data.points !== undefined ? item.data.points : 0;

      if (item.data.totalXp === undefined && passed) {
        let base_xp = correct_answers * 8;
        if (percentage > 80) {
            if (percentage >= 95) bonusXp = 150;
            else if (percentage >= 90) bonusXp = 100;
            else bonusXp = 50;
        }
        xpEarned = base_xp + bonusXp;
        personalXpEarned = xpEarned;
        pointsEarned = xpEarned * 2;
      }
      if (xpEarned > 0 || pointsEarned > 0 || (item.data.totalXp === undefined && passed)) {

        // Ensure fields
        if (userData.personal_total_xp === undefined) userData.personal_total_xp = userData.total_xp || 0;
        if (userData.personal_math_xp === undefined) userData.personal_math_xp = userData.math_xp || 0;
        if (userData.personal_physics_xp === undefined) userData.personal_physics_xp = userData.physics_xp || 0;
        if (userData.subjects_xp === undefined) userData.subjects_xp = {};
        if (userData.personal_subjects_xp === undefined) userData.personal_subjects_xp = {};

        userData.personal_total_xp += personalXpEarned;
        userData.total_xp += xpEarned;

        const mappedSubject = subject === "mathematics" ? "math" : subject;

        if (mappedSubject === "math") {
          userData.personal_math_xp += personalXpEarned;
          userData.math_xp += xpEarned;
        } else if (mappedSubject === "physics") {
          userData.personal_physics_xp += personalXpEarned;
          userData.physics_xp += xpEarned;
        } else {
          userData.personal_subjects_xp[mappedSubject] = (userData.personal_subjects_xp[mappedSubject] || 0) + personalXpEarned;
          userData.subjects_xp[mappedSubject] = (userData.subjects_xp[mappedSubject] || 0) + xpEarned;
        }


        if (userData.dtech_points === undefined) userData.dtech_points = 0;
        userData.dtech_points += pointsEarned;

        totalXpEarned += xpEarned;
        totalPointsEarned += pointsEarned;
        xpGained = true;
        subjectsToUpdate.add(mappedSubject);
      }
    } else if (item.url.includes('/api/store/sync-points')) {
      const { added_points, ads_clicked, push_claim } = item.data;

      if (userData.last_ad_click_date !== today) {
        userData.last_ad_click_date = today;
        userData.ad_clicks_today = 0;
      }

      if (userData.dtech_points === undefined) userData.dtech_points = 0;

      if (ads_clicked && added_points) {
        let maxAllowedClicks = 30; // Max 30 ad points per day
        let currentClicks = userData.ad_clicks_today || 0;

        let actuallyAddClicks = Math.min(ads_clicked, maxAllowedClicks - currentClicks);

        if (actuallyAddClicks > 0) {
           userData.ad_clicks_today = currentClicks + actuallyAddClicks;
           let pointsFromClicks = actuallyAddClicks * 1;

           let extraBonusPoints = added_points - pointsFromClicks;
           let validExtraBonus = Math.max(0, extraBonusPoints);

           let totalToAdd = pointsFromClicks + validExtraBonus;

           userData.dtech_points += totalToAdd;
           totalPointsEarned += totalToAdd;
        }
      } else if (added_points && !ads_clicked) {
          // just bonus points
          userData.dtech_points += added_points;
          totalPointsEarned += added_points;
      }

      if (push_claim) {
        if (userData.last_push_claim_date !== today) {
           userData.last_push_claim_date = today;
           userData.dtech_points += 100;
           totalPointsEarned += 100;
        }
      }
    }
  }

  // Update level
  const oldLevel = userData.level || 1;
  const newLevel = Math.floor((userData.personal_total_xp || userData.total_xp || 0) / 100) + 1;
  userData.level = newLevel;

  if (userData.last_active_date !== today) {
    userData.last_active_date = today;
  }

  await env.RANK_KV.put(`user:${user_id}`, JSON.stringify(userData));

  const currentWeek = getCurrentWeek();
  // Only update leaderboards if XP was actually gained, to reduce KV writes
  if (xpGained) {
    await updateLeaderboards(env, userData, currentWeek, totalXpEarned || 0, "batch");
    for (const subj of subjectsToUpdate) {
        await updateLeaderboards(env, userData, currentWeek, 0, subj);
    }
  }
  await updateLeaderboardUser(env, user_id, userData);

  return jsonResponse({
    success: true,
    message: "Batch sync successful",
    xpEarned: totalXpEarned,
    pointsEarned: totalPointsEarned,
    newLevel: newLevel,
    leveledUp: newLevel > oldLevel
  }, 200);
}

async function handleGetLeaderboards(request, env) {
  const url = new URL(request.url);
  const grade = url.searchParams.get("grade") || "grade12";
  const subjectsStr = url.searchParams.get("subjects");
  const subjects = subjectsStr ? subjectsStr.split(",") : ["math", "physics"];
  const currentWeek = getCurrentWeek();

  let keys = [
    { key: "overall", args: [`leaderboard:${grade}:overall`, grade === "grade12" ? "leaderboard:overall" : null] },
    { key: "weekly", args: [`leaderboard:${grade}:weekly:${currentWeek}`, grade === "grade12" ? `leaderboard:weekly:${currentWeek}` : null] },
    { key: "all_overall", args: ["leaderboard:allgrades:overall"] },
    { key: "all_weekly", args: [`leaderboard:allgrades:weekly:${currentWeek}`] },
    { key: "schools_overall", args: ["leaderboard:schools:overall"] }
  ];

  for (const sub of subjects) {
    keys.push({ key: sub, args: [`leaderboard:${grade}:${sub}`, grade === "grade12" ? `leaderboard:${sub}` : null] });
    keys.push({ key: `all_${sub}`, args: [`leaderboard:allgrades:${sub}`] });
  }

  if (!subjects.includes("math")) {
    keys.push({ key: "math", args: [`leaderboard:${grade}:math`, grade === "grade12" ? "leaderboard:math" : null] });
    keys.push({ key: "all_math", args: ["leaderboard:allgrades:math"] });
  }
  if (!subjects.includes("physics")) {
    keys.push({ key: "physics", args: [`leaderboard:${grade}:physics`, grade === "grade12" ? "leaderboard:physics" : null] });
    keys.push({ key: "all_physics", args: ["leaderboard:allgrades:physics"] });
  }

  // ⚡ Bolt Optimization: Fetch all leaderboards concurrently to eliminate N+1 sequential KV lookups
  // This significantly reduces overall latency for this endpoint
  const results = await Promise.all(keys.map(k => getRankBoard(env, k.args[0], k.args[1])));

  const response = {};
  keys.forEach((k, index) => {
    response[k.key] = JSON.parse(results[index]);
  });

  return jsonResponse(response, 200, {
    "Cache-Control": "public, max-age=300"
  });
}

async function handleGetSchools(request, env) {
  // Read from the schools leaderboard to get all active schools
  const schoolsOverallStr = await env.RANK_KV.get("leaderboard:schools:overall") || "[]";
  const schoolsBoard = JSON.parse(schoolsOverallStr);
  const schoolsList = schoolsBoard.map(s => s.school_name);

  return jsonResponse({
    schools: schoolsList
  }, 200, {
    "Cache-Control": "public, max-age=86400"
  });
}

async function handleAdminData(request, env) {
  const url = new URL(request.url);
  const secret = request.headers.get("X-Admin-Secret") || url.searchParams.get("secret") || "";
  if (!env.ADMIN_SECRET || !_timingSafeEqualStr(secret, env.ADMIN_SECRET)) {
    return jsonResponse({ error: "Unauthorized" }, 401);
  }

  // Iterate over all keys starting with "user:"
  let users = [];
  let cursor = "";
  let listComplete = false;

  while (!listComplete) {
    const listResult = await env.RANK_KV.list({ prefix: "user:", cursor: cursor });

    // Process this batch of keys
    const promises = listResult.keys.map(key => env.RANK_KV.get(key.name));
    const userStrings = await Promise.all(promises);

    for (const userStr of userStrings) {
      if (userStr) {
        users.push(JSON.parse(userStr));
      }
    }

    listComplete = listResult.list_complete;
    cursor = listResult.cursor;
  }

  const today = new Date();
  const todayStr = today.toISOString().split('T')[0];

  // Calculate active thresholds
  const oneWeekAgo = new Date(today);
  oneWeekAgo.setDate(today.getDate() - 7);
  const oneWeekAgoStr = oneWeekAgo.toISOString().split('T')[0];

  const oneMonthAgo = new Date(today);
  oneMonthAgo.setMonth(today.getMonth() - 1);
  const oneMonthAgoStr = oneMonthAgo.toISOString().split('T')[0];

  const oneYearAgo = new Date(today);
  oneYearAgo.setFullYear(today.getFullYear() - 1);
  const oneYearAgoStr = oneYearAgo.toISOString().split('T')[0];

  let activeToday = 0;
  let activeWeek = 0;
  let activeMonth = 0;
  let activeYear = 0;
  let activeAllTime = users.length; // Same as total users

  let totalQuizzes = 0;
  let totalQuestions = 0;
  let totalCorrect = 0;

  let mostActiveUserToday = null;
  let maxQuestionsToday = -1;

  // Prepare user list for the admin panel, omit sensitive fields like password
  const adminUserList = [];

  for (const user of users) {
    const lastActive = user.last_active_date;
    if (lastActive) {
      if (lastActive === todayStr) activeToday++;
      if (lastActive >= oneWeekAgoStr) activeWeek++;
      if (lastActive >= oneMonthAgoStr) activeMonth++;
      if (lastActive >= oneYearAgoStr) activeYear++;
    }

    totalQuizzes += (user.quizzes_completed || 0);
    totalQuestions += (user.questions_answered || 0);
    totalCorrect += (user.correct_answers || 0);

    // Naive "most active today" - could use daily_xp or last_active_date combined with questions answered
    // If they were active today and answered more questions overall (simplification since daily questions aren't strictly tracked in isolation here, but daily_xp is tracked per quiz submission)
    if (lastActive === todayStr) {
        const activityScore = user.daily_xp || 0;
        if (activityScore > maxQuestionsToday) {
            maxQuestionsToday = activityScore;
            mostActiveUserToday = {
                username: user.username,
                xp_today: activityScore
            };
        }
    }

    adminUserList.push({
      user_id: user.user_id,
      username: user.username,
      name: user.name,
      surname: user.surname,
      grade: user.grade || "grade12",
      total_xp: user.total_xp || 0,
      quizzes_completed: user.quizzes_completed || 0,
      questions_answered: user.questions_answered || 0,
      accuracy_percentage: user.accuracy_percentage || 0,
      last_active_date: user.last_active_date || "Never"
    });
  }

  const averageScore = totalQuestions > 0 ? Math.round((totalCorrect / totalQuestions) * 100) : 0;

  // Sort for top 5 users
  const topUsers = [...adminUserList].sort((a, b) => b.total_xp - a.total_xp).slice(0, 5);

  return jsonResponse({
    stats: {
      total_users: users.length,
      active_today: activeToday,
      active_week: activeWeek,
      active_month: activeMonth,
      active_year: activeYear,
      active_all_time: activeAllTime,
      total_quizzes: totalQuizzes,
      total_questions: totalQuestions,
      average_score: averageScore,
      most_active_user_today: mostActiveUserToday,
      last_updated: new Date().toISOString()
    },
    top_users: topUsers,
    users: adminUserList
  });
}

async function handleAdminDeleteUser(request, env, path) {
  const url = new URL(request.url);
  const secret = request.headers.get("X-Admin-Secret") || url.searchParams.get("secret") || "";
  if (!env.ADMIN_SECRET || !_timingSafeEqualStr(secret, env.ADMIN_SECRET)) {
    return jsonResponse({ error: "Unauthorized" }, 401);
  }

  const userId = path.split("/").pop();
  if (!userId) {
    return jsonResponse({ error: "User ID required" }, 400);
  }

  const userStr = await env.RANK_KV.get(`user:${userId}`);
  if (!userStr) {
    return jsonResponse({ error: "User not found" }, 404);
  }

  const user = JSON.parse(userStr);
  const username = user.username;
  const grade = user.grade || "grade12";
  const school = user.school;

  // 1. Delete user record and username mapping
  await env.RANK_KV.delete(`user:${userId}`);
  if (username) {
    await env.RANK_KV.delete(`user_by_name:${username}`);
  }

  // 2. Remove user from all relevant leaderboards immediately
  const currentWeek = getCurrentWeek();
  const keysToUpdate = [
    `leaderboard:${grade}:overall`,
    `leaderboard:${grade}:weekly:${currentWeek}`,
    `leaderboard:allgrades:overall`,
    `leaderboard:allgrades:weekly:${currentWeek}`,
    `leaderboard:overall`, // legacy
    `leaderboard:weekly:${currentWeek}` // legacy
  ];

  const subjects = Object.keys(user.subjects_xp || {});
  if (!subjects.includes("math")) subjects.push("math");
  if (!subjects.includes("physics")) subjects.push("physics");

  for (const sub of subjects) {
    keysToUpdate.push(`leaderboard:${grade}:${sub}`);
    keysToUpdate.push(`leaderboard:allgrades:${sub}`);
    keysToUpdate.push(`leaderboard:${sub}`); // legacy
  }

  for (const key of keysToUpdate) {
    let boardStr = await env.RANK_KV.get(key);
    if (boardStr) {
      let board = JSON.parse(boardStr);
      const originalLength = board.length;
      board = board.filter(u => u.user_id !== userId);

      // Only write back if we actually removed someone
      if (board.length !== originalLength) {
        await env.RANK_KV.put(key, JSON.stringify(board));
      }
    }
  }

  return jsonResponse({ message: "User completely deleted" });
}

async function handleAdClick(request, env) {
  const { user_id } = await request.json();
  if (!user_id) return jsonResponse({ error: "user_id required" }, 400);

  const userDataString = await env.RANK_KV.get(`user:${user_id}`);
  if (!userDataString) return jsonResponse({ error: "User not found" }, 404);

  const userData = JSON.parse(userDataString);
  const today = new Date().toISOString().split("T")[0];

  if (userData.last_ad_click_date !== today) {
    userData.last_ad_click_date = today;
    userData.ad_clicks_today = 0;
  }

  if (userData.ad_clicks_today >= 30) {
    return jsonResponse({ error: "Daily ad click limit reached" }, 400);
  }

  const pointsEarned = Math.floor(Math.random() * 50) + 1; // 1 to 50

  if (userData.dtech_points === undefined) userData.dtech_points = 0;
  userData.dtech_points += pointsEarned;
  userData.ad_clicks_today += 1;

  await env.RANK_KV.put(`user:${user_id}`, JSON.stringify(userData));

  return jsonResponse({
    success: true,
    points_earned: pointsEarned,
    new_balance: userData.dtech_points,
    clicks_today: userData.ad_clicks_today
  });
}

async function handleSyncPoints(request, env) {
  const { user_id, added_points, ads_clicked, push_claim } = await request.json();
  if (!user_id) return jsonResponse({ error: "user_id required" }, 400);
  const authCheck = await requireOwnerAuth(request, env, user_id);
  if (!authCheck.ok) return authCheck.response;

  const userDataString = await env.RANK_KV.get(`user:${user_id}`);
  if (!userDataString) return jsonResponse({ error: "User not found" }, 404);

  const userData = JSON.parse(userDataString);
  const today = new Date().toISOString().split("T")[0];

  if (userData.last_ad_click_date !== today) {
    userData.last_ad_click_date = today;
    userData.ad_clicks_today = 0;
  }

  if (userData.dtech_points === undefined) userData.dtech_points = 0;

  let actualPointsAdded = 0;
  let actualAdsClickedAdded = 0;

  if (ads_clicked && added_points) {
    // Determine how many clicks we can actually add
    const clicksAllowed = Math.max(0, 30 - userData.ad_clicks_today);
    const validClicksToAdd = Math.min(ads_clicked, clicksAllowed);

    if (validClicksToAdd > 0) {
       // Estimate how much of the added points correspond to the valid clicks
       // To be safe, if they clicked more than allowed offline, we cap points
       // proportional to valid clicks. E.g., max 50 pts per click.
       const maxPointsPossible = validClicksToAdd * 50;
       const validPointsToAdd = Math.min(added_points, maxPointsPossible);

       userData.ad_clicks_today += validClicksToAdd;
       userData.dtech_points += validPointsToAdd;
       actualPointsAdded += validPointsToAdd;
       actualAdsClickedAdded += validClicksToAdd;
    }
  }

  if (push_claim) {
      if (userData.last_push_claim_date !== today) {
          userData.last_push_claim_date = today;
          userData.dtech_points += 100;
          actualPointsAdded += 100;
      }
  }

  await env.RANK_KV.put(`user:${user_id}`, JSON.stringify(userData));

  return jsonResponse({
    success: true,
    new_balance: userData.dtech_points,
    clicks_today: userData.ad_clicks_today,
    actual_points_added: actualPointsAdded
  });
}

const STORE_CATALOG = {
  // Fonts (Starts at 100)
  font_serif: { price: 100, type: 'font' },
  font_retro: { price: 200, type: 'font' },
  font_handwriting: { price: 300, type: 'font' },

  // Themes (Starts at 100)
  theme_gold: { price: 100, type: 'theme' },
  theme_dark: { price: 150, type: 'theme' },
  theme_diamond: { price: 250, type: 'theme' },
  theme_forest: { price: 300, type: 'theme' },
  theme_ocean: { price: 400, type: 'theme' },
  theme_neon: { price: 500, type: 'theme' },
  theme_sunset: { price: 600, type: 'theme' },

  // Avatar Borders (Starts at 500)
  border_gold: { price: 500, type: 'avatar_border' },
  border_diamond: { price: 1000, type: 'avatar_border' },
  border_fire: { price: 1500, type: 'avatar_border' },
  border_neon: { price: 2000, type: 'avatar_border' },
  border_cosmic: { price: 2500, type: 'avatar_border' },
  border_rainbow: { price: 3500, type: 'avatar_border' },
  border_glitch: { price: 5000, type: 'avatar_border' },

  // Name Colors (Starts at 800)
  name_red: { price: 800, type: 'name_color' },
  name_blue: { price: 800, type: 'name_color' },
  name_green: { price: 800, type: 'name_color' },
  name_gold: { price: 2000, type: 'name_color' },

  // Quiz Celebrations (Starts at 1000)
  effect_matrix: { price: 1000, type: 'quiz_celebration' },
  effect_emoji: { price: 1500, type: 'quiz_celebration' },
  effect_fireworks: { price: 2500, type: 'quiz_celebration' },

  // Certificate Templates (Starts at 1000)
  cert_dark: { price: 1000, type: 'certificate_template' },
  cert_gold: { price: 2000, type: 'certificate_template' },
  cert_cyber: { price: 3000, type: 'certificate_template' },

  // Profile Banners (Starts at 2000)
  banner_cyber: { price: 2000, type: 'profile_banner' },
  banner_space: { price: 2000, type: 'profile_banner' },
  banner_sunset: { price: 2000, type: 'profile_banner' },

  // Ultimate Bundles (Starts at 10000)
  ultimate_god: { price: 10000, type: 'ultimate_bundle' },
  ultimate_hacker: { price: 10000, type: 'ultimate_bundle' },
  ultimate_rpg: { price: 10000, type: 'ultimate_bundle' },
  ultimate_cyberpunk: { price: 10000, type: 'ultimate_bundle' }
};

async function handleStorePurchase(request, env) {
  const { user_id, item_id } = await request.json();
  if (!user_id || !item_id) return jsonResponse({ error: "Missing parameters" }, 400);
  const authCheck = await requireOwnerAuth(request, env, user_id);
  if (!authCheck.ok) return authCheck.response;

  if (!STORE_CATALOG[item_id]) {
    return jsonResponse({ error: "Invalid item" }, 400);
  }
  const price = STORE_CATALOG[item_id].price;

  const userDataString = await env.RANK_KV.get(`user:${user_id}`);
  if (!userDataString) return jsonResponse({ error: "User not found" }, 404);

  const userData = JSON.parse(userDataString);
  if (userData.dtech_points === undefined) userData.dtech_points = 0;
  if (!userData.unlocked_cosmetics) userData.unlocked_cosmetics = [];

  // 1. Fetch pending commands from Firebase
  let pending_points = 0;
  let commandsToDelete = [];
  try {
    let authQuery = "";
    if (env.FIREBASE_WORKER_EMAIL && env.FIREBASE_WORKER_PASSWORD) {
        const token = await getFirebaseAuthToken(env);
        if (token) authQuery = `?auth=${token}`;
    } else if (env.FIREBASE_SECRET) {
        authQuery = `?auth=${env.FIREBASE_SECRET}`;
    }
    const fbResponse = await fetch(`${FIREBASE_DB_URL}/user_commands/${user_id}.json${authQuery}`);
    if (fbResponse.ok) {
      const commands = await fbResponse.json();
      if (commands) {
        for (const key in commands) {
          const cmd = commands[key];
          if (cmd && cmd.action === "points" && typeof cmd.points === "number") {
            pending_points += cmd.points;
            commandsToDelete.push(key);
          }
        }
      }
    }
  } catch (err) {
    console.error("Error fetching pending commands:", err);
  }

  // Mini-Sync: Apply pending points to Master KV balance
  userData.dtech_points += pending_points;

  // 2. Calculate Available Balance
  const available_balance = userData.dtech_points;

  if (available_balance < price) {
    return jsonResponse({ error: "Not enough D-TECH POINTS" }, 400);
  }

  if (userData.unlocked_cosmetics.includes(item_id)) {
    return jsonResponse({ error: "Item already unlocked" }, 400);
  }

  // 3. Proceed with purchase logic, deduct from master KV
  userData.dtech_points -= price;
  userData.unlocked_cosmetics.push(item_id);

  await env.RANK_KV.put(`user:${user_id}`, JSON.stringify(userData));

  // 4. Clear pending commands from Firebase since they are now synced
  try {
    let authQuery = "";
    if (env.FIREBASE_WORKER_EMAIL && env.FIREBASE_WORKER_PASSWORD) {
        const token = await getFirebaseAuthToken(env);
        if (token) authQuery = `?auth=${token}`;
    } else if (env.FIREBASE_SECRET) {
        authQuery = `?auth=${env.FIREBASE_SECRET}`;
    }
    for (const key of commandsToDelete) {
      await fetch(`${FIREBASE_DB_URL}/user_commands/${user_id}/${key}.json${authQuery}`, {
        method: 'DELETE'
      });
    }
  } catch (err) {
    console.error("Error deleting pending commands:", err);
  }

  return jsonResponse({
    success: true,
    new_balance: userData.dtech_points,
    available_balance: userData.dtech_points, // since it was just synced, available_balance is the same
    unlocked_cosmetics: userData.unlocked_cosmetics
  });
}

async function handleStoreEquip(request, env) {
  const { user_id, type, item_id } = await request.json();
  if (!user_id || !type || item_id === undefined) return jsonResponse({ error: "Missing parameters" }, 400);
  const authCheck = await requireOwnerAuth(request, env, user_id);
  if (!authCheck.ok) return authCheck.response;

  if (item_id !== null && !STORE_CATALOG[item_id]) {
    return jsonResponse({ error: "Invalid item" }, 400);
  }

  if (item_id !== null) {
    const catalogType = STORE_CATALOG[item_id].type;
    if (catalogType === 'ultimate_bundle') {
        if (type !== 'ultimate_profile' && type !== 'ultimate_global') {
            return jsonResponse({ error: "Type mismatch for ultimate bundle" }, 400);
        }
    } else if (catalogType !== type) {
        return jsonResponse({ error: "Type mismatch" }, 400);
    }
  }

  const userDataString = await env.RANK_KV.get(`user:${user_id}`);
  if (!userDataString) return jsonResponse({ error: "User not found" }, 404);

  const userData = JSON.parse(userDataString);
  if (!userData.unlocked_cosmetics) userData.unlocked_cosmetics = [];
  if (!userData.equipped_cosmetics) userData.equipped_cosmetics = {};

  if (item_id !== null && !userData.unlocked_cosmetics.includes(item_id)) {
    return jsonResponse({ error: "Item not unlocked" }, 400);
  }

  if (item_id === null) {
    delete userData.equipped_cosmetics[type];
  } else {
    userData.equipped_cosmetics[type] = item_id;
    // For ultimate bundles, equipping one mode should clear the other
    if (type === 'ultimate_profile') {
        delete userData.equipped_cosmetics['ultimate_global'];
    } else if (type === 'ultimate_global') {
        delete userData.equipped_cosmetics['ultimate_profile'];
    }
  }

  await env.RANK_KV.put(`user:${user_id}`, JSON.stringify(userData));

  return jsonResponse({
    success: true,
    equipped_cosmetics: userData.equipped_cosmetics
  });
}

function _sanitizeTopicPart(raw) {
  return String(raw || "")
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9_]/g, "_")
    .replace(/_+/g, "_")
    .replace(/^_+|_+$/g, "");
}

async function handleBulletMatchStateGet(request, env) {
  const url = new URL(request.url);
  const matchId = url.searchParams.get("match_id") || "";
  if (!matchId) return jsonResponse({ error: "match_id required" }, 400);
  const token = await getFirebaseAuthToken(env);
  const fbAuth = token
    ? `?auth=${encodeURIComponent(token)}`
    : (env.FIREBASE_SECRET ? `?auth=${env.FIREBASE_SECRET}` : "");
  const res = await fetch(`${FIREBASE_DB_URL}/bullet_matches/${encodeURIComponent(matchId)}/players.json${fbAuth}`);
  if (!res.ok) return jsonResponse({ error: "Lookup failed" }, 502);
  const data = await res.json();
  return jsonResponse({ players: data || {} });
}

async function handleBulletMatchStatePost(request, env) {
  let body = {};
  try { body = await request.json(); } catch (_) {}
  const { match_id, user_id, state } = body || {};
  if (!match_id || !user_id || !state) {
    return jsonResponse({ error: "Missing match_id, user_id, or state" }, 400);
  }
  const token = await getFirebaseAuthToken(env);
  const fbAuth = token
    ? `?auth=${encodeURIComponent(token)}`
    : (env.FIREBASE_SECRET ? `?auth=${env.FIREBASE_SECRET}` : "");
  const res = await fetch(
    `${FIREBASE_DB_URL}/bullet_matches/${encodeURIComponent(match_id)}/players/${encodeURIComponent(user_id)}.json${fbAuth}`,
    {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(state)
    }
  );
  return res.ok ? jsonResponse({ success: true }) : jsonResponse({ error: "Match sync failed" }, 502);
}

async function handleBulletGetLobby(request, env) {
  const url = new URL(request.url);
  const grade = url.searchParams.get("grade") || "";
  const lobbyId = url.searchParams.get("lobby_id") || "";
  if (!grade || !lobbyId) return jsonResponse({ error: "grade and lobby_id required" }, 400);
  const token = await getFirebaseAuthToken(env);
  const fbAuth = token
    ? `?auth=${encodeURIComponent(token)}`
    : (env.FIREBASE_SECRET ? `?auth=${env.FIREBASE_SECRET}` : "");
  const res = await fetch(`${FIREBASE_DB_URL}/bullet_lobbies/${encodeURIComponent(grade)}/${encodeURIComponent(lobbyId)}.json${fbAuth}`);
  if (!res.ok) return jsonResponse({ error: "Lookup failed" }, 502);
  return jsonResponse({ lobby: await res.json() });
}

async function handleBulletCreateLobby(request, env) {
  let body = {};
  try { body = await request.json(); } catch (_) {}
  const { grade, lobby_id, lobby_data, action } = body || {};
  if (action === "heartbeat" || action === "delete") {
    if (!grade || !lobby_id) return jsonResponse({ error: "Missing grade or lobby_id" }, 400);
    const t = await getFirebaseAuthToken(env);
    const q = t ? `?auth=${encodeURIComponent(t)}` : (env.FIREBASE_SECRET ? `?auth=${env.FIREBASE_SECRET}` : "");
    const u = `${FIREBASE_DB_URL}/bullet_lobbies/${encodeURIComponent(grade)}/${encodeURIComponent(lobby_id)}.json${q}`;
    const r = action === "delete"
      ? await fetch(u, { method: "DELETE" })
      : await fetch(u, { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ heartbeat: Date.now() }) });
    return r.ok ? jsonResponse({ success: true }) : jsonResponse({ error: "Lobby update failed" }, 502);
  }
  if (!grade || !lobby_id || !lobby_data) {
    return jsonResponse({ error: "Missing grade, lobby_id, or lobby_data" }, 400);
  }
  const token = await getFirebaseAuthToken(env);
  const fbAuth = token
    ? `?auth=${encodeURIComponent(token)}`
    : (env.FIREBASE_SECRET ? `?auth=${env.FIREBASE_SECRET}` : "");
  const res = await fetch(
    `${FIREBASE_DB_URL}/bullet_lobbies/${encodeURIComponent(grade)}/${encodeURIComponent(lobby_id)}.json${fbAuth}`,
    {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(lobby_data)
    }
  );
  if (!res.ok) {
    return jsonResponse({ error: "Failed to create lobby" }, 502);
  }
  return jsonResponse({ success: true });
}

async function handleBulletNotify(request, env) {
  let body;
  try {
    body = await request.json();
  } catch (_) {
    return jsonResponse({ error: "Invalid JSON" }, 400);
  }
  const user_id = body.user_id ? String(body.user_id).trim() : "";
  const authCheck = await requireOwnerAuth(request, env, user_id);
  if (!authCheck.ok) return authCheck.response;

  const cleanGrade = _sanitizeTopicPart(body.grade);
  const cleanSubject = _sanitizeTopicPart(body.subject);
  const lobbyId = body.lobby_id ? String(body.lobby_id).trim() : "";
  if (!cleanGrade || !cleanSubject || !lobbyId) {
    return jsonResponse({ error: "grade, subject, and lobby_id are required" }, 400);
  }

  const challenger = (body.username ? String(body.username).trim() : "A learner") || "A learner";
  const niceSubject = cleanSubject.replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase());
  const topicLabel = body.topic_label ? ` (${String(body.topic_label).trim()})` : "";
  const topic = `bullet_${cleanGrade}_${cleanSubject}`;

  try {
    const pushRes = await sendFcmTopicPush(env, topic, {
      type: "BULLET_CHALLENGE",
      title: "⚡ 1v1 Bullet Challenge!",
      body: `${challenger} challenged ${cleanGrade.replace("grade", "Grade ")} in ${niceSubject}${topicLabel}. Tap to accept!`,
      target_url: `https://quiz.dtech-services.co.za/bullet.html?accept_lobby=${encodeURIComponent(lobbyId)}&subject=${encodeURIComponent(cleanSubject)}`,
      sender_id: user_id,
      lobby_id: lobbyId,
      grade: cleanGrade,
      subject: cleanSubject
    });
    return jsonResponse({ success: true, topic, ...pushRes });
  } catch (err) {
    return jsonResponse({ success: false, topic, error: err.message }, 502);
  }
}

async function handleAdminPushNewQuiz(request, env) {
  if (!isValidAdminSecret(request, null, env)) {
    return jsonResponse({ error: "Unauthorized" }, 401);
  }
  let body;
  try {
    body = await request.json();
  } catch (_) {
    return jsonResponse({ error: "Invalid JSON" }, 400);
  }
  const cleanGrade = _sanitizeTopicPart(body.grade);
  if (!cleanGrade) {
    return jsonResponse({ error: "grade is required" }, 400);
  }
  const title = body.title ? String(body.title).trim() : "📝 New Quizzes Available!";
  const message = body.body ? String(body.body).trim() : `New practice quizzes have been published for ${cleanGrade.replace("grade", "Grade ")}.`;
  const targetUrl = body.target_url ? String(body.target_url).trim() : "https://quiz.dtech-services.co.za/subjects.html";
  const topic = `new_quizzes_${cleanGrade}`;

  try {
    const pushRes = await sendFcmTopicPush(env, topic, {
      type: "NEW_QUIZ",
      title,
      body: message,
      target_url: targetUrl,
      grade: cleanGrade
    });
    return jsonResponse({ success: true, topic, ...pushRes });
  } catch (err) {
    return jsonResponse({ success: false, topic, error: err.message }, 502);
  }
}

async function handleScheduledPushReminders(env) {
  try {
    if (!env.FCM_CLIENT_EMAIL || !env.FCM_PRIVATE_KEY) return;
    const sast = new Date(Date.now() + 2 * 3600 * 1000);
    const sastHour = sast.getUTCHours();
    const sastMin = sast.getUTCMinutes();
    const sastDay = sast.getUTCDay();
    if (sastMin >= 5) return;

    const hourStr = String(sastHour).padStart(2, "0");
    const messages = [
      "📚 Time to sharpen your knowledge!",
      "🎯 Your next CAPS quiz is waiting!",
      "🔥 Keep your learning streak alive!",
      "📖 Complete today's quiz and climb the leaderboard!",
      "🧠 Every quiz makes you stronger."
    ];
    const bodyText = messages[(sast.getUTCDate() + sastHour) % messages.length];

    await sendFcmTopicPush(env, `daily_reminder_${hourStr}`, {
      type: "DAILY_REMINDER",
      title: "D-TECH Quizzes",
      body: bodyText,
      target_url: "https://quiz.dtech-services.co.za/subjects.html"
    });

    if (sastDay === 6 && sastHour === 10) {
      await sendFcmTopicPush(env, "weekly_exams_all", {
        type: "WEEKLY_EXAM",
        title: "📝 New Weekly Exam Available!",
        body: "Test your knowledge before its rewards begin decreasing.",
        target_url: "https://quiz.dtech-services.co.za/weekly_quiz.html"
      });
    }

    if (sast.getUTCDate() === 1 && sastHour === 0) {
      await snapshotMonthHallOfFame(env, getPreviousMonthSAST());
    }
  } catch (err) {
    console.error("Scheduled FCM reminder error:", err);
  }
}

async function handlePushTest(request, env, ctx) {
  let body;
  try {
    body = await request.json();
  } catch (_) {
    return jsonResponse({ error: "Invalid JSON" }, 400);
  }
  const user_id = body.user_id ? String(body.user_id).trim() : "";
  const authCheck = await requireOwnerAuth(request, env, user_id);
  if (!authCheck.ok) return authCheck.response;

  const cleanId = _sanitizeTopicPart(user_id);
  if (!cleanId) {
    return jsonResponse({ error: "Invalid user_id" }, 400);
  }
  const topic = `user_test_${cleanId}`;
  const delaySec = Math.min(Math.max(parseInt(body.delay_seconds || 0, 10) || 0, 0), 12);
  const payload = {
    type: "TEST_PUSH",
    title: "D-TECH Quizzes (FCM Push)",
    body: "Success! Server FCM push woke your phone even with the app closed.",
    target_url: "https://quiz.dtech-services.co.za/profile.html"
  };

  if (delaySec > 0) {
    ctx.waitUntil((async () => {
      try {
        await new Promise(r => setTimeout(r, delaySec * 1000));
        await sendFcmTopicPush(env, topic, payload);
      } catch (err) {
        console.error("Delayed test FCM error:", err);
      }
    })());
    return jsonResponse({ success: true, scheduled_in_seconds: delaySec, topic });
  }

  try {
    const pushRes = await sendFcmTopicPush(env, topic, payload);
    return jsonResponse({ success: true, topic, ...pushRes });
  } catch (err) {
    return jsonResponse({ success: false, topic, error: err.message }, 502);
  }
}

function getCurrentMonthSAST() {
  const sast = new Date(Date.now() + 2 * 3600 * 1000);
  const y = sast.getUTCFullYear();
  const m = String(sast.getUTCMonth() + 1).padStart(2, "0");
  return `${y}-${m}`;
}

function getPreviousMonthSAST() {
  const sast = new Date(Date.now() + 2 * 3600 * 1000);
  let y = sast.getUTCFullYear();
  let m = sast.getUTCMonth(); // 0-indexed -> previous month in 1-indexed
  if (m === 0) {
    y -= 1;
    m = 12;
  }
  return `${y}-${String(m).padStart(2, "0")}`;
}

function ensureMonthlyBucket(userData, currentMonth) {
  if (userData.monthly_xp_month !== currentMonth) {
    userData.monthly_xp_month = currentMonth;
    userData.monthly_xp = 0;
    userData.monthly_subjects_xp = {};
    userData.monthly_questions_answered = 0;
    userData.monthly_correct_answers = 0;
    userData.monthly_quizzes_completed = 0;
    userData.monthly_accuracy = 0;
    userData.monthly_bullet_wins = 0;
    userData.monthly_bullet_matches = 0;
  }
}

async function updateMonthlyLeaderboard(env, user, monthKey, subject) {
  if (!user || !user.grade || !monthKey) return;
  const key = `leaderboard_monthly_${user.grade}_${monthKey}`;
  let board = [];
  try {
    const raw = await env.RANK_KV.get(key);
    if (raw) board = JSON.parse(raw);
  } catch (_) { board = []; }

  const entry = {
    user_id: user.user_id,
    username: user.username,
    name: user.name || "",
    surname: user.surname || "",
    school: user.school || "",
    grade: user.grade,
    monthly_xp: user.monthly_xp || 0,
    accuracy: user.accuracy_percentage || 0,
    monthly_accuracy: user.monthly_accuracy || 0,
    quizzes_completed: user.quizzes_completed || 0,
    monthly_quizzes_completed: user.monthly_quizzes_completed || 0,
    monthly_subjects_xp: user.monthly_subjects_xp || {},
    bullet_elo: user.bullet_elo || 1000,
    bullet_wins: user.bullet_wins || 0,
    monthly_bullet_wins: user.monthly_bullet_wins || 0,
    monthly_bullet_matches: user.monthly_bullet_matches || 0,
    study_streak_days: user.study_streak_days || 0
  };

  const idx = board.findIndex(x => x.user_id === user.user_id);
  if (idx !== -1) board[idx] = entry;
  else board.push(entry);

  board.sort((a, b) => (b.monthly_xp || 0) - (a.monthly_xp || 0));
  if (board.length > 50) board = board.slice(0, 50);
  await env.RANK_KV.put(key, JSON.stringify(board));
}

async function updateBulletLeaderboard(env, user) {
  if (!user || !user.user_id) return;
  const makeEntry = () => ({
    user_id: user.user_id,
    username: user.username,
    name: user.name || "",
    surname: user.surname || "",
    school: user.school || "",
    grade: user.grade || "grade12",
    bullet_elo: user.bullet_elo || 1000,
    bullet_wins: user.bullet_wins || 0,
    bullet_matches: user.bullet_matches || 0,
    bullet_best_streak: user.bullet_best_streak || 0
  });

  const updateOne = async (key) => {
    let board = [];
    try {
      const raw = await env.RANK_KV.get(key);
      if (raw) board = JSON.parse(raw);
    } catch (_) { board = []; }

    const idx = board.findIndex(x => x.user_id === user.user_id);
    if (idx !== -1) board[idx] = makeEntry();
    else board.push(makeEntry());

    board.sort((a, b) => (b.bullet_elo || 1000) - (a.bullet_elo || 1000) || (b.bullet_wins || 0) - (a.bullet_wins || 0));
    if (board.length > 50) board = board.slice(0, 50);
    await env.RANK_KV.put(key, JSON.stringify(board));
  };

  if (user.grade) await updateOne(`leaderboard_bullet_${user.grade}`);
  await updateOne("leaderboard_bullet_global");
}

async function handleBulletSubmitMatch(request, env) {
  let body;
  try {
    body = await request.json();
  } catch (_) {
    return jsonResponse({ error: "Invalid JSON" }, 400);
  }

  const user_id = body.user_id ? String(body.user_id).trim() : "";
  const match_id = body.match_id ? String(body.match_id).trim() : "";
  const subject = _sanitizeTopicPart(body.subject || "general");
  const outcome = String(body.outcome || "").toLowerCase(); // "win" | "loss" | "draw" | "forfeit"
  if (!user_id || !match_id || !["win", "loss", "draw", "forfeit"].includes(outcome)) {
    return jsonResponse({ error: "user_id, match_id, and valid outcome are required" }, 400);
  }

  const authCheck = await requireOwnerAuth(request, env, user_id);
  if (!authCheck.ok) return authCheck.response;

  const userStr = await env.RANK_KV.get(`user:${user_id}`);
  if (!userStr) return jsonResponse({ error: "User not found" }, 404);
  const userData = JSON.parse(userStr);

  if (!Array.isArray(userData.bullet_matches_recorded)) userData.bullet_matches_recorded = [];
  if (userData.bullet_matches_recorded.includes(match_id)) {
    return jsonResponse({
      success: true,
      already_recorded: true,
      new_elo: userData.bullet_elo || 1000,
      elo_delta: 0,
      xp_awarded: 0,
      points_awarded: 0,
      bullet_wins: userData.bullet_wins || 0,
      bullet_matches: userData.bullet_matches || 0,
      bullet_streak: userData.bullet_streak || 0,
      bullet_best_streak: userData.bullet_best_streak || 0
    });
  }

  const oldElo = userData.bullet_elo || 1000;
  const oppElo = Math.max(800, Math.min(2500, parseInt(body.opponent_elo || 1000, 10) || 1000));
  const expected = 1 / (1 + Math.pow(10, (oppElo - oldElo) / 400));
  const actual = outcome === "win" ? 1 : (outcome === "draw" ? 0.5 : 0);
  let delta = Math.round(32 * (actual - expected));
  if (outcome === "win") delta = Math.max(12, delta);
  else if (outcome === "loss" || outcome === "forfeit") delta = Math.min(-12, Math.max(-25, delta));

  const newElo = Math.max(800, oldElo + delta);
  const actualDelta = newElo - oldElo;

  userData.bullet_elo = newElo;
  userData.bullet_matches = (userData.bullet_matches || 0) + 1;
  if (outcome === "win") {
    userData.bullet_wins = (userData.bullet_wins || 0) + 1;
    userData.bullet_streak = (userData.bullet_streak || 0) + 1;
    userData.bullet_best_streak = Math.max(userData.bullet_best_streak || 0, userData.bullet_streak);
  } else if (outcome !== "draw") {
    userData.bullet_streak = 0;
  }

  userData.bullet_matches_recorded.push(match_id);
  if (userData.bullet_matches_recorded.length > 50) {
    userData.bullet_matches_recorded = userData.bullet_matches_recorded.slice(-50);
  }

  const today = new Date().toISOString().split("T")[0];
  if (userData.bullet_daily_date !== today) {
    userData.bullet_daily_date = today;
    userData.bullet_daily_count = 0;
  }

  let xpAwarded = 0;
  let pointsAwarded = 0;
  if (outcome !== "forfeit" && (userData.bullet_daily_count || 0) < 8) {
    userData.bullet_daily_count = (userData.bullet_daily_count || 0) + 1;
    xpAwarded = outcome === "win" ? 25 : (outcome === "draw" ? 15 : 10);
    pointsAwarded = outcome === "win" ? 10 : (outcome === "draw" ? 5 : 0);
  }

  const currentWeek = getCurrentWeek();
  const currentMonth = getCurrentMonthSAST();
  ensureMonthlyBucket(userData, currentMonth);
  userData.monthly_bullet_matches = (userData.monthly_bullet_matches || 0) + 1;
  if (outcome === "win") {
    userData.monthly_bullet_wins = (userData.monthly_bullet_wins || 0) + 1;
  }

  if (xpAwarded > 0) {
    userData.total_xp = (userData.total_xp || 0) + xpAwarded;
    userData.personal_total_xp = (userData.personal_total_xp || 0) + xpAwarded;
    if (!userData.subjects_xp) userData.subjects_xp = {};
    if (subject && subject !== "general") {
      userData.subjects_xp[subject] = (userData.subjects_xp[subject] || 0) + xpAwarded;
    }
    if (userData.last_week !== currentWeek) {
      userData.weekly_xp = 0;
      userData.last_week = currentWeek;
    }
    userData.weekly_xp = (userData.weekly_xp || 0) + xpAwarded;

    if (userData.monthly_xp_month !== currentMonth) {
      userData.monthly_xp_month = currentMonth;
      userData.monthly_xp = 0;
      userData.monthly_subjects_xp = {};
    }
    userData.monthly_xp = (userData.monthly_xp || 0) + xpAwarded;
    if (subject && subject !== "general") {
      if (!userData.monthly_subjects_xp) userData.monthly_subjects_xp = {};
      userData.monthly_subjects_xp[subject] = (userData.monthly_subjects_xp[subject] || 0) + xpAwarded;
    }
  }
  if (pointsAwarded > 0) {
    userData.dtech_points = (userData.dtech_points || 0) + pointsAwarded;
  }

  await env.RANK_KV.put(`user:${user_id}`, JSON.stringify(userData));
  await updateBulletLeaderboard(env, userData);
  if (xpAwarded > 0) {
    await updateLeaderboards(env, userData, currentWeek, xpAwarded, subject);
  }
  await updateMonthlyLeaderboard(env, userData, currentMonth, subject);

  return jsonResponse({
    success: true,
    new_elo: newElo,
    elo_delta: actualDelta,
    xp_awarded: xpAwarded,
    points_awarded: pointsAwarded,
    bullet_wins: userData.bullet_wins || 0,
    bullet_matches: userData.bullet_matches || 0,
    bullet_streak: userData.bullet_streak || 0,
    bullet_best_streak: userData.bullet_best_streak || 0
  });
}

async function handleGetBulletLeaderboard(request, env) {
  const url = new URL(request.url);
  const grade = url.searchParams.get("grade") || "grade12";
  const key = grade === "all" ? "leaderboard_bullet_global" : `leaderboard_bullet_${grade}`;
  let board = [];
  try {
    const raw = await env.RANK_KV.get(key);
    if (raw) board = JSON.parse(raw);
  } catch (_) { board = []; }
  return jsonResponse({ grade, leaderboard: board });
}

function _buildGradeHofFromBoards(monthKey, grade, monthlyBoard, bulletBoard) {
  const categories = [];
  const makeCertId = (catKey, uid) => `DTECH-${monthKey.replace("-", "")}-${grade.toUpperCase()}-${catKey.toUpperCase()}-${String(uid || "").slice(0, 6).toUpperCase()}`;

  if (Array.isArray(monthlyBoard) && monthlyBoard.length > 0) {
    const dux = monthlyBoard[0];
    categories.push({
      key: "dux",
      badge: "🏆 Top Overall Learner (Grade Dux)",
      title: "Grade Dux",
      user_id: dux.user_id,
      username: dux.username,
      name: dux.name || "",
      surname: dux.surname || "",
      school: dux.school || "",
      metric: `${dux.monthly_xp || 0} Monthly XP`,
      cert_id: makeCertId("dux", dux.user_id)
    });

    const monthlyAccCandidates = monthlyBoard.filter(u => (u.monthly_quizzes_completed || 0) >= 3);
    const accCandidates = monthlyAccCandidates.length > 0
      ? monthlyAccCandidates
      : monthlyBoard.filter(u => (u.quizzes_completed || 0) >= 3);
    if (accCandidates.length > 0) {
      const useMonthly = monthlyAccCandidates.length > 0;
      const star = accCandidates.slice().sort((a, b) => {
        const accB = useMonthly ? (b.monthly_accuracy || 0) : (b.accuracy || 0);
        const accA = useMonthly ? (a.monthly_accuracy || 0) : (a.accuracy || 0);
        return accB - accA || (b.monthly_xp || 0) - (a.monthly_xp || 0);
      })[0];
      const accVal = useMonthly ? (star.monthly_accuracy || 0) : (star.accuracy || 0);
      categories.push({
        key: "accuracy_star",
        badge: "🔥 Consistency & Accuracy Star",
        title: "Accuracy Star",
        user_id: star.user_id,
        username: star.username,
        name: star.name || "",
        surname: star.surname || "",
        school: star.school || "",
        metric: `${accVal}% Monthly Accuracy`,
        cert_id: makeCertId("acc", star.user_id)
      });
    }

    const subjectBest = {};
    for (const u of monthlyBoard) {
      const subs = u.monthly_subjects_xp || {};
      for (const [subKey, subXp] of Object.entries(subs)) {
        if (subXp > 0 && (!subjectBest[subKey] || subXp > subjectBest[subKey].xp)) {
          subjectBest[subKey] = { xp: subXp, user: u };
        }
      }
    }
    Object.keys(subjectBest).sort().forEach(subKey => {
      const { xp, user } = subjectBest[subKey];
      const niceSub = subKey.replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase());
      categories.push({
        key: `subject_${subKey}`,
        badge: `📚 Top ${niceSub} Scholar`,
        title: `${niceSub} Scholar`,
        user_id: user.user_id,
        username: user.username,
        name: user.name || "",
        surname: user.surname || "",
        school: user.school || "",
        metric: `${xp} ${niceSub} XP`,
        cert_id: makeCertId(subKey.slice(0, 6), user.user_id)
      });
    });
  }

  if (Array.isArray(monthlyBoard) && monthlyBoard.length > 0) {
    const monthlyBulletPlayers = monthlyBoard.filter(u => (u.monthly_bullet_matches || 0) >= 1);
    if (monthlyBulletPlayers.length > 0) {
      const mChamp = monthlyBulletPlayers.slice().sort((a, b) =>
        (b.monthly_bullet_wins || 0) - (a.monthly_bullet_wins || 0) ||
        (b.bullet_elo || 1000) - (a.bullet_elo || 1000)
      )[0];
      categories.push({
        key: "bullet_champ",
        badge: "⚡ Monthly Bullet Champion",
        title: "Monthly Bullet Champion",
        user_id: mChamp.user_id,
        username: mChamp.username,
        name: mChamp.name || "",
        surname: mChamp.surname || "",
        school: mChamp.school || "",
        metric: `${mChamp.monthly_bullet_wins || 0} Monthly Wins · ${mChamp.bullet_elo || 1000} ELO`,
        cert_id: makeCertId("bltm", mChamp.user_id)
      });
    }
  }

  if (Array.isArray(bulletBoard) && bulletBoard.length > 0) {
    const champ = bulletBoard[0];
    categories.push({
      key: "bullet_overall",
      badge: "👑 Top Overall Bullet Player",
      title: "Top Overall Bullet Player",
      user_id: champ.user_id,
      username: champ.username,
      name: champ.name || "",
      surname: champ.surname || "",
      school: champ.school || "",
      metric: `${champ.bullet_elo || 1000} Total ELO (${champ.bullet_wins || 0} Wins)`,
      cert_id: makeCertId("blt", champ.user_id)
    });
  }

  return categories;
}

async function snapshotMonthHallOfFame(env, monthKey) {
  if (!monthKey) return null;
  const existing = await env.RANK_KV.get(`hof:${monthKey}`);
  if (existing) return JSON.parse(existing);

  const grades = ["grade12","grade11","grade10","grade9","grade8","grade7","grade6","grade5","grade4","grade3","grade2","grade1"];
  const byGrade = {};
  for (const g of grades) {
    let monthlyBoard = [];
    let bulletBoard = [];
    try {
      const mRaw = await env.RANK_KV.get(`leaderboard_monthly_${g}_${monthKey}`);
      if (mRaw) monthlyBoard = JSON.parse(mRaw);
    } catch (_) {}
    try {
      const bRaw = await env.RANK_KV.get(`leaderboard_bullet_${g}`);
      if (bRaw) bulletBoard = JSON.parse(bRaw);
    } catch (_) {}
    const cats = _buildGradeHofFromBoards(monthKey, g, monthlyBoard, bulletBoard);
    if (cats.length > 0) byGrade[g] = cats;
  }

  const overallChamp = await hydrateOverallChampion(env, monthKey);
  const snapshot = { month: monthKey, finalized_at: Date.now(), overall_champion: overallChamp, grades: byGrade };
  await env.RANK_KV.put(`hof:${monthKey}`, JSON.stringify(snapshot));

  let idx = [];
  try {
    const rawIdx = await env.RANK_KV.get("hof:months_index");
    if (rawIdx) idx = JSON.parse(rawIdx);
  } catch (_) {}
  if (!idx.includes(monthKey)) {
    idx.unshift(monthKey);
    await env.RANK_KV.put("hof:months_index", JSON.stringify(idx));
  }
  return snapshot;
}

async function handleGetHallOfFame(request, env) {
  const url = new URL(request.url);
  const currentMonth = getCurrentMonthSAST();
  const reqMonth = url.searchParams.get("month") || currentMonth;
  const grade = url.searchParams.get("grade") || "grade12";

  let archivedMonths = [];
  try {
    const rawIdx = await env.RANK_KV.get("hof:months_index");
    if (rawIdx) archivedMonths = JSON.parse(rawIdx);
  } catch (_) {}

  const months = [currentMonth, ...archivedMonths.filter(m => m !== currentMonth)];

  if (reqMonth !== currentMonth) {
    const snapRaw = await env.RANK_KV.get(`hof:${reqMonth}`);
    if (snapRaw) {
      const snap = JSON.parse(snapRaw);
      return jsonResponse({
        months,
        current_month: currentMonth,
        active_month: reqMonth,
        grade,
        is_live_preview: false,
        overall_champion: snap.overall_champion || null,
        categories: (snap.grades && snap.grades[grade]) || []
      });
    }
  }

  let monthlyBoard = [];
  let bulletBoard = [];
  try {
    const mRaw = await env.RANK_KV.get(`leaderboard_monthly_${grade}_${reqMonth}`);
    if (mRaw) monthlyBoard = JSON.parse(mRaw);
  } catch (_) {}
  if (monthlyBoard.length === 0) {
    monthlyBoard = await hydrateHofBoardFromExisting(env, grade);
  }
  try {
    const bRaw = await env.RANK_KV.get(`leaderboard_bullet_${grade}`);
    if (bRaw) bulletBoard = JSON.parse(bRaw);
  } catch (_) {}

  const overallChamp = await hydrateOverallChampion(env, reqMonth);

  return jsonResponse({
    months,
    current_month: currentMonth,
    active_month: reqMonth,
    grade,
    is_live_preview: true,
    overall_champion: overallChamp,
    categories: _buildGradeHofFromBoards(reqMonth, grade, monthlyBoard, bulletBoard)
  });
}

async function hydrateOverallChampion(env, monthKey) {
  try {
    const currentWeek = getCurrentWeek();
    let raw = await env.RANK_KV.get(`leaderboard:allgrades:weekly:${currentWeek}`);
    let list = raw ? JSON.parse(raw) : [];
    list = (Array.isArray(list) ? list : []).filter(e => e && (e.xp || 0) > 0);
    if (list.length === 0) {
      const ovRaw = await env.RANK_KV.get("leaderboard:allgrades:overall");
      const ovList = ovRaw ? JSON.parse(ovRaw) : [];
      list = (Array.isArray(ovList) ? ovList : []).filter(e => e && (e.xp || 0) > 0);
    }
    if (list.length === 0) return null;

    const top = list[0];
    const uRaw = await env.RANK_KV.get(`user:${top.user_id}`);
    if (!uRaw) return null;
    const u = JSON.parse(uRaw);
    const xpVal = top.xp || u.total_xp || 0;
    return {
      user_id: u.user_id,
      username: u.username,
      name: u.name || "",
      surname: u.surname || "",
      school: u.school || "",
      grade: u.grade || "grade12",
      xp: xpVal,
      accuracy: u.accuracy_percentage || 0,
      quizzes_completed: u.quizzes_completed || 0,
      cert_id: `DTECH-${String(monthKey || "").replace("-", "")}-ALL-CHAMP-${String(u.user_id || "").slice(0, 6).toUpperCase()}`
    };
  } catch (_) {
    return null;
  }
}

async function hydrateHofBoardFromExisting(env, grade) {
  try {
    const currentWeek = getCurrentWeek();
    let raw = await env.RANK_KV.get(`leaderboard:${grade}:weekly:${currentWeek}`);
    let list = raw ? JSON.parse(raw) : [];
    list = (Array.isArray(list) ? list : []).filter(e => e && (e.xp || 0) > 0);
    if (list.length === 0) {
      const ovRaw = await env.RANK_KV.get(`leaderboard:${grade}:overall`);
      const ovList = ovRaw ? JSON.parse(ovRaw) : [];
      list = (Array.isArray(ovList) ? ovList : []).filter(e => e && (e.xp || 0) > 0);
    }
    if (list.length === 0) return [];

    const topEntries = list.slice(0, 15);
    const hydrated = await Promise.all(topEntries.map(async (entry) => {
      if (!entry || !entry.user_id) return null;
      try {
        const uRaw = await env.RANK_KV.get(`user:${entry.user_id}`);
        if (!uRaw) return null;
        const u = JSON.parse(uRaw);
        const xpVal = entry.xp || u.total_xp || 0;
        if (xpVal <= 0) return null;
        return {
          user_id: u.user_id,
          username: u.username,
          name: u.name || "",
          surname: u.surname || "",
          school: u.school || "",
          grade: u.grade || grade,
          monthly_xp: xpVal,
          accuracy: u.accuracy_percentage || 0,
          quizzes_completed: u.quizzes_completed || 0,
          monthly_subjects_xp: u.subjects_xp || {},
          bullet_elo: u.bullet_elo || 1000,
          bullet_wins: u.bullet_wins || 0,
          study_streak_days: u.study_streak_days || 0
        };
      } catch (_) {
        return null;
      }
    }));

    return hydrated
      .filter(Boolean)
      .sort((a, b) => (b.monthly_xp || 0) - (a.monthly_xp || 0));
  } catch (_) {
    return [];
  }
}

async function handleAdminSnapshotHof(request, env) {
  if (!isValidAdminSecret(request, null, env)) {
    return jsonResponse({ error: "Unauthorized" }, 401);
  }
  let body = {};
  try { body = await request.json(); } catch (_) {}
  const monthKey = body.month || getPreviousMonthSAST();
  const snap = await snapshotMonthHallOfFame(env, monthKey);
  return jsonResponse({ success: true, snapshot: snap });
}
