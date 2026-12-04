/**
 * D-TECH Question Generation API — Cloudflare Worker Gateway (Hardened)
 *
 * Security & Metering Architecture:
 *   - Strict origin-allowlist CORS (never wildcard '*' with credential/API-key headers)
 *   - Defensive HTTP security headers on every response (nosniff, DENY, no-referrer, HSTS, CSP)
 *   - Minimal root metadata on GET / (no internal flags, tier maps, or route enumeration)
 *   - Public health endpoint: GET/HEAD /health
 *   - Authenticated endpoints: GET /v1/catalog, GET /v1/usage, GET/POST /v1/questions
 *     (Authentication always executes BEFORE body parsing or parameter validation)
 *   - Constant-time SHA-256 secret & key-hash comparisons via Web Crypto timingSafeEqual fallback
 *   - Atomic SQLite Durable Object (RateLimiterDO) for burst-proof RPM limits, monthly quotas, and admin lockouts
 */

const DEFAULT_CLOUD_RUN_URL = 'https://REPLACE_WITH_YOUR_CLOUD_RUN_URL.run.app';
const CATALOG_CACHE_TTL_SECONDS = 600;
const ABSOLUTE_MAX_COUNT = 500;
const MAX_POST_BODY_BYTES = 16384;
const UPSTREAM_HEALTH_TIMEOUT_MS = 8000;
const UPSTREAM_CATALOG_TIMEOUT_MS = 12000;
const UPSTREAM_QUESTIONS_TIMEOUT_MS = 28000;
const DEFAULT_ALLOWED_ORIGINS = ['https://quiz-api.dtech-services.co.za'];
const ADMIN_MAX_FAILURES = 5;
const ADMIN_LOCKOUT_SECONDS = 900;
const VALID_DIFFICULTIES = new Set(['easy', 'medium', 'middle', 'med', 'hard', 'mixed', 'all']);
const VALID_MODES = new Set(['mcq', 'exam']);
const VALID_DIAGRAMS = new Set(['config', 'svg', 'none']);

const SECURITY_HEADERS = {
    'X-Content-Type-Options': 'nosniff',
    'X-Frame-Options': 'DENY',
    'Referrer-Policy': 'no-referrer',
    'Strict-Transport-Security': 'max-age=31536000; includeSubDomains; preload',
    'Permissions-Policy': 'geolocation=(), microphone=(), camera=()',
    'Content-Security-Policy': "default-src 'none'; frame-ancestors 'none'",
    'X-DTech-Gateway': 'dtech-api',
};

const NO_STORE_HEADERS = {
    'Cache-Control': 'no-store',
    Pragma: 'no-cache',
};

export const PLAN_TIERS = {
    free: {
        label: 'Free Sandbox',
        monthly_quota: 500,
        max_count: 25,
        rpm: 10,
    },
    indie: {
        label: 'Indie / Tutor',
        monthly_quota: 15000,
        max_count: 200,
        rpm: 60,
    },
    school: {
        label: 'School / Platform',
        monthly_quota: 150000,
        max_count: 500,
        rpm: 180,
    },
    unlimited: {
        label: 'Unlimited Internal',
        monthly_quota: -1,
        max_count: 500,
        rpm: 600,
    },
};

/**
 * SQLite-backed Durable Object providing strictly atomic RPM rate-limiting,
 * monthly quota reservation/reconciliation, and per-IP admin brute-force lockouts.
 */
export class RateLimiterDO {
    constructor(state, env) {
        this.state = state;
        this.env = env;
        this.sql = state.storage.sql;
        this._initialized = false;
    }

    _init() {
        if (this._initialized) return;
        this.sql.exec(`
            CREATE TABLE IF NOT EXISTS rpm_windows (
                minute_key TEXT PRIMARY KEY,
                count INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS monthly_quota (
                month_key TEXT PRIMARY KEY,
                used INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS admin_lockout (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                fails INTEGER NOT NULL,
                unlock_at INTEGER NOT NULL
            );
        `);
        this._initialized = true;
    }

    _getOrSeedUsage(monthKey, seedUsed = 0) {
        const rows = this.sql
            .exec('SELECT used FROM monthly_quota WHERE month_key = ?', monthKey)
            .toArray();
        if (rows.length > 0) {
            return Number(rows[0].used || 0);
        }
        const initial = Math.max(0, Math.floor(Number(seedUsed || 0)));
        this.sql.exec(
            'INSERT INTO monthly_quota (month_key, used) VALUES (?, ?)',
            monthKey,
            initial
        );
        return initial;
    }

    async fetch(request) {
        this._init();
        const url = new URL(request.url);
        const path = url.pathname;

        if (path === '/consume' && request.method === 'POST') {
            const body = await request.json();
            const minuteKey = String(body.minute_key || '');
            const rpmLimit = Math.max(1, Number(body.rpm || 1));
            const monthKey = String(body.month_key || '');
            const monthlyQuota = Number(body.monthly_quota ?? -1);
            const requestedCount = Math.max(0, Math.floor(Number(body.requested_count || 0)));
            const seedUsed = Number(body.seed_used || 0);

            // Synchronous SQL block: zero awaits between check and increment -> atomic per-DO turn
            this.sql.exec('DELETE FROM rpm_windows WHERE minute_key != ?', minuteKey);
            const rpmRows = this.sql
                .exec('SELECT count FROM rpm_windows WHERE minute_key = ?', minuteKey)
                .toArray();
            const curRpm = rpmRows.length > 0 ? Number(rpmRows[0].count || 0) : 0;

            if (curRpm >= rpmLimit) {
                return Response.json({
                    allowed: false,
                    reason: 'rate_limited',
                    rpm_limit: rpmLimit,
                    rpm_remaining: 0,
                });
            }

            const curUsed = monthKey ? this._getOrSeedUsage(monthKey, seedUsed) : 0;
            if (requestedCount > 0 && monthlyQuota >= 0 && curUsed + requestedCount > monthlyQuota) {
                return Response.json({
                    allowed: false,
                    reason: 'quota_exceeded',
                    rpm_limit: rpmLimit,
                    rpm_remaining: Math.max(0, rpmLimit - curRpm),
                    used: curUsed,
                    remaining: Math.max(0, monthlyQuota - curUsed),
                });
            }

            const nextRpm = curRpm + 1;
            this.sql.exec(
                'INSERT INTO rpm_windows (minute_key, count) VALUES (?, ?) ON CONFLICT(minute_key) DO UPDATE SET count = excluded.count',
                minuteKey,
                nextRpm
            );

            let nextUsed = curUsed;
            if (monthKey && requestedCount > 0) {
                nextUsed = curUsed + requestedCount;
                this.sql.exec(
                    'INSERT INTO monthly_quota (month_key, used) VALUES (?, ?) ON CONFLICT(month_key) DO UPDATE SET used = excluded.used',
                    monthKey,
                    nextUsed
                );
            }

            return Response.json({
                allowed: true,
                rpm_limit: rpmLimit,
                rpm_remaining: Math.max(0, rpmLimit - nextRpm),
                used: nextUsed,
            });
        }

        if (path === '/reconcile' && request.method === 'POST') {
            const body = await request.json();
            const monthKey = String(body.month_key || '');
            const delta = Math.trunc(Number(body.delta || 0));
            const curUsed = this._getOrSeedUsage(monthKey, 0);
            const nextUsed = Math.max(0, curUsed + delta);
            this.sql.exec(
                'INSERT INTO monthly_quota (month_key, used) VALUES (?, ?) ON CONFLICT(month_key) DO UPDATE SET used = excluded.used',
                monthKey,
                nextUsed
            );
            return Response.json({ used: nextUsed });
        }

        if (path === '/usage' && request.method === 'GET') {
            const monthKey = String(url.searchParams.get('month_key') || '');
            const seedUsed = Number(url.searchParams.get('seed_used') || 0);
            const used = this._getOrSeedUsage(monthKey, seedUsed);
            return Response.json({ used });
        }

        if (path === '/reset' && request.method === 'POST') {
            const body = await request.json();
            const monthKey = String(body.month_key || '');
            if (monthKey) {
                this.sql.exec('DELETE FROM monthly_quota WHERE month_key = ?', monthKey);
            } else {
                this.sql.exec('DELETE FROM monthly_quota');
                this.sql.exec('DELETE FROM rpm_windows');
            }
            return Response.json({ reset: true });
        }

        if (path === '/admin-fail-check' && request.method === 'POST') {
            const nowMs = Date.now();
            const rows = this.sql.exec('SELECT fails, unlock_at FROM admin_lockout WHERE id = 1').toArray();
            if (rows.length === 0) {
                return Response.json({ locked: false, fails: 0 });
            }
            const row = rows[0];
            if (Number(row.unlock_at) > nowMs) {
                return Response.json({
                    locked: true,
                    fails: Number(row.fails),
                    retry_after_seconds: Math.max(1, Math.ceil((Number(row.unlock_at) - nowMs) / 1000)),
                });
            }
            this.sql.exec('DELETE FROM admin_lockout WHERE id = 1');
            return Response.json({ locked: false, fails: 0 });
        }

        if (path === '/admin-fail-record' && request.method === 'POST') {
            const body = await request.json();
            const maxFails = Math.max(1, Number(body.max_failures || ADMIN_MAX_FAILURES));
            const lockSecs = Math.max(60, Number(body.lockout_seconds || ADMIN_LOCKOUT_SECONDS));
            const nowMs = Date.now();
            const rows = this.sql.exec('SELECT fails, unlock_at FROM admin_lockout WHERE id = 1').toArray();
            let fails = rows.length > 0 ? Number(rows[0].fails || 0) : 0;
            if (rows.length > 0 && Number(rows[0].unlock_at) > 0 && Number(rows[0].unlock_at) <= nowMs) {
                fails = 0;
            }
            fails += 1;
            const unlockAt = fails >= maxFails ? nowMs + lockSecs * 1000 : 0;
            this.sql.exec(
                'INSERT INTO admin_lockout (id, fails, unlock_at) VALUES (1, ?, ?) ON CONFLICT(id) DO UPDATE SET fails = excluded.fails, unlock_at = excluded.unlock_at',
                fails,
                unlockAt
            );
            return Response.json({
                locked: fails >= maxFails,
                fails,
                retry_after_seconds: fails >= maxFails ? lockSecs : 0,
            });
        }

        if (path === '/admin-fail-clear' && request.method === 'POST') {
            this.sql.exec('DELETE FROM admin_lockout WHERE id = 1');
            return Response.json({ cleared: true });
        }

        return Response.json({ error: 'unknown_do_route' }, { status: 404 });
    }
}

function getAllowedOrigins(env, isAdmin = false) {
    const allowed = new Set(DEFAULT_ALLOWED_ORIGINS);
    const raw = isAdmin
        ? (env && env.ADMIN_ALLOWED_ORIGINS ? String(env.ADMIN_ALLOWED_ORIGINS) : '')
        : (env && env.ALLOWED_ORIGINS ? String(env.ALLOWED_ORIGINS) : '');
    for (const part of raw.split(',')) {
        const trimmed = part.trim();
        if (trimmed && trimmed !== '*') {
            allowed.add(trimmed);
        }
    }
    return allowed;
}

function evaluateCors(request, env, { isAdmin = false, allowAuthHeaders = false } = {}) {
    const origin = (request.headers.get('Origin') || '').trim();
    const baseHeaders = { Vary: 'Origin' };
    if (!origin) {
        return { allowed: true, headers: baseHeaders };
    }
    const allowedSet = getAllowedOrigins(env, isAdmin);
    if (!allowedSet.has(origin)) {
        return { allowed: false, headers: baseHeaders };
    }
    const headers = {
        ...baseHeaders,
        'Access-Control-Allow-Origin': origin,
        'Access-Control-Allow-Methods': isAdmin ? 'GET, POST, DELETE, OPTIONS' : 'GET, POST, OPTIONS',
        'Access-Control-Allow-Headers': isAdmin
            ? 'Content-Type, X-Admin-Secret'
            : allowAuthHeaders
              ? 'Content-Type, Authorization, X-API-Key'
              : 'Content-Type',
        'Access-Control-Expose-Headers': isAdmin
            ? 'X-DTech-Gateway, Retry-After'
            : 'X-DTech-Gateway, X-DTech-Cache, X-Plan, X-Quota-Period, X-Quota-Limit, X-Quota-Used, X-Quota-Remaining, X-RateLimit-Limit, X-RateLimit-Remaining, Retry-After',
        'Access-Control-Max-Age': '600',
    };
    return { allowed: true, headers };
}

function jsonResponse(body, status = 200, extraHeaders = {}, corsHeaders = { Vary: 'Origin' }) {
    const cacheHeaders = status >= 400 ? NO_STORE_HEADERS : {};
    return new Response(JSON.stringify(body, null, 2), {
        status,
        headers: {
            'Content-Type': 'application/json; charset=utf-8',
            ...SECURITY_HEADERS,
            ...cacheHeaders,
            ...corsHeaders,
            ...extraHeaders,
        },
    });
}

function errorResponse(message, status, errorCode, extra = {}, extraHeaders = {}, corsHeaders = { Vary: 'Origin' }) {
    return jsonResponse(
        {
            error: message,
            error_code: errorCode,
            ...extra,
        },
        status,
        { ...NO_STORE_HEADERS, ...extraHeaders },
        corsHeaders
    );
}

function getUpstreamBase(env) {
    const raw = env && env.CLOUD_RUN_URL ? String(env.CLOUD_RUN_URL).trim() : DEFAULT_CLOUD_RUN_URL;
    return raw.replace(/\/+$/, '');
}

function isUpstreamConfigured(baseUrl) {
    return Boolean(baseUrl) && !baseUrl.includes('REPLACE_WITH_YOUR_CLOUD_RUN_URL');
}

function isAuthEnabled(env) {
    const flag = env && env.AUTH_REQUIRED !== undefined ? String(env.AUTH_REQUIRED).trim().toLowerCase() : '';
    if (flag === 'false' || flag === '0') {
        return false;
    }
    return true;
}

function getMonthKey(now = new Date()) {
    return now.toISOString().slice(0, 7);
}

function getMinuteKey(now = new Date()) {
    return now.toISOString().slice(0, 16).replace(/[-:T]/g, '');
}

async function sha256Bytes(value) {
    const bytes = new TextEncoder().encode(String(value));
    const digest = await crypto.subtle.digest('SHA-256', bytes);
    return new Uint8Array(digest);
}

async function sha256Hex(value) {
    const bytes = await sha256Bytes(value);
    return Array.from(bytes)
        .map((b) => b.toString(16).padStart(2, '0'))
        .join('');
}

async function timingSafeEqualAsync(a, b) {
    const sa = String(a || '');
    const sb = String(b || '');
    if (!sa || !sb) {
        return false;
    }
    const [hashA, hashB] = await Promise.all([sha256Bytes(sa), sha256Bytes(sb)]);
    if (typeof crypto.subtle.timingSafeEqual === 'function') {
        return crypto.subtle.timingSafeEqual(hashA, hashB);
    }
    let diff = 0;
    for (let i = 0; i < hashA.length; i++) {
        diff |= hashA[i] ^ hashB[i];
    }
    return diff === 0;
}

function generateApiKey() {
    const buf = new Uint8Array(16);
    crypto.getRandomValues(buf);
    const hex = Array.from(buf)
        .map((b) => b.toString(16).padStart(2, '0'))
        .join('');
    return `dtech_live_${hex}`;
}

function extractApiKey(request) {
    const direct = request.headers.get('X-API-Key');
    if (direct && direct.trim()) {
        return direct.trim();
    }
    const auth = request.headers.get('Authorization');
    if (auth && auth.toLowerCase().startsWith('bearer ')) {
        const token = auth.slice(7).trim();
        if (token) return token;
    }
    return '';
}

function validateQuestionParams(params) {
    const grade = params.grade;
    const subject = params.subject;
    if (!grade || !subject) {
        return "Both 'grade' and 'subject' are required.";
    }

    if (params.count !== undefined && params.count !== null && params.count !== '') {
        const parsedCount = Number(params.count);
        if (!Number.isInteger(parsedCount) || parsedCount < 1 || parsedCount > ABSOLUTE_MAX_COUNT) {
            return `'count' must be an integer between 1 and ${ABSOLUTE_MAX_COUNT}.`;
        }
    }

    if (params.difficulty && !VALID_DIFFICULTIES.has(String(params.difficulty).trim().toLowerCase())) {
        return `Invalid 'difficulty'. Use easy, medium (or middle), hard, or mixed.`;
    }

    if (params.mode && !VALID_MODES.has(String(params.mode).trim().toLowerCase())) {
        return `Invalid 'mode'. Use mcq or exam.`;
    }

    if (params.diagrams && !VALID_DIAGRAMS.has(String(params.diagrams).trim().toLowerCase())) {
        return `Invalid 'diagrams'. Use config, svg, or none.`;
    }

    return null;
}

function buildUpstreamHeaders(env, hasJsonBody = false, requestId = '') {
    const headers = new Headers({ Accept: 'application/json' });
    if (hasJsonBody) {
        headers.set('Content-Type', 'application/json');
    }
    if (requestId) {
        headers.set('X-Request-Id', requestId);
    }
    if (env && env.GATEWAY_SECRET) {
        headers.set('X-Gateway-Secret', String(env.GATEWAY_SECRET).trim());
    }
    return headers;
}

async function fetchWithTimeout(resource, options = {}, timeoutMs = UPSTREAM_QUESTIONS_TIMEOUT_MS) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    try {
        return await fetch(resource, { ...options, signal: controller.signal });
    } catch (err) {
        if ((err && err.name === 'AbortError') || controller.signal.aborted) {
            const timeoutErr = new Error('Upstream request timed out');
            timeoutErr.isTimeout = true;
            throw timeoutErr;
        }
        throw err;
    } finally {
        clearTimeout(timer);
    }
}

function resolveTierConfig(record) {
    const tier = PLAN_TIERS[record.plan] || PLAN_TIERS.free;
    const monthlyQuota =
        record.custom_monthly_quota !== undefined && record.custom_monthly_quota !== null
            ? Number(record.custom_monthly_quota)
            : tier.monthly_quota;
    return {
        plan: record.plan in PLAN_TIERS ? record.plan : 'free',
        label: tier.label,
        monthly_quota: monthlyQuota,
        max_count: tier.max_count,
        rpm: tier.rpm,
    };
}

function getKeyLimiterStub(env, keyHash) {
    return env.RATE_LIMITER.get(env.RATE_LIMITER.idFromName(`key:${keyHash}`));
}

async function getAuthoritativeUsage(env, keyHash, monthKey) {
    const kvSeedRaw = env && env.API_KEYS_KV ? await env.API_KEYS_KV.get(`usage:${keyHash}:${monthKey}`) : '0';
    const seedUsed = Number(kvSeedRaw || 0);
    if (env && env.RATE_LIMITER) {
        const stub = getKeyLimiterStub(env, keyHash);
        const resp = await stub.fetch(
            `https://do/usage?month_key=${encodeURIComponent(monthKey)}&seed_used=${encodeURIComponent(String(seedUsed))}`
        );
        const data = await resp.json();
        return Number(data.used || 0);
    }
    return seedUsed;
}

async function authenticateApiKey(request, env, corsHeaders) {
    if (!env || !env.API_KEYS_KV) {
        return {
            ok: false,
            response: errorResponse(
                'Authentication service is temporarily unavailable.',
                503,
                'auth_unavailable',
                {},
                {},
                corsHeaders
            ),
        };
    }

    const rawKey = extractApiKey(request);
    if (!rawKey) {
        return {
            ok: false,
            response: errorResponse(
                'API key required. Pass your key via X-API-Key or Authorization: Bearer <key>.',
                401,
                'missing_api_key',
                {},
                {},
                corsHeaders
            ),
        };
    }

    const keyHash = await sha256Hex(rawKey);
    const record = await env.API_KEYS_KV.get(`key:${keyHash}`, { type: 'json' });
    if (!record) {
        return {
            ok: false,
            response: errorResponse('Invalid API key.', 401, 'invalid_api_key', {}, {}, corsHeaders),
        };
    }

    if (record.key_hash) {
        const hashMatches = await timingSafeEqualAsync(keyHash, record.key_hash);
        if (!hashMatches) {
            return {
                ok: false,
                response: errorResponse('Invalid API key.', 401, 'invalid_api_key', {}, {}, corsHeaders),
            };
        }
    }

    if (record.active === false) {
        return {
            ok: false,
            response: errorResponse('This API key has been suspended or revoked.', 403, 'key_revoked', {}, {}, corsHeaders),
        };
    }

    if (record.expires_at) {
        const expMs = Date.parse(record.expires_at);
        if (!Number.isNaN(expMs) && Date.now() > expMs) {
            return {
                ok: false,
                response: errorResponse(
                    `This API key expired on ${record.expires_at}.`,
                    403,
                    'key_expired',
                    {},
                    {},
                    corsHeaders
                ),
            };
        }
    }

    return { ok: true, keyHash, record, tier: resolveTierConfig(record) };
}

async function enforceDoRateAndQuota(env, auth, requestedCount) {
    if (!env || !env.RATE_LIMITER) {
        return {
            ok: false,
            response: errorResponse(
                'Rate limiter service is temporarily unavailable.',
                503,
                'rate_limiter_unavailable',
                {},
                {},
                auth.corsHeaders
            ),
        };
    }
    const now = new Date();
    const minKey = getMinuteKey(now);
    const monthKey = getMonthKey(now);
    const kvSeedRaw = await env.API_KEYS_KV.get(`usage:${auth.keyHash}:${monthKey}`);
    const seedUsed = Number(kvSeedRaw || 0);

    const stub = getKeyLimiterStub(env, auth.keyHash);
    const doResp = await stub.fetch('https://do/consume', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            minute_key: minKey,
            rpm: auth.tier.rpm,
            month_key: monthKey,
            monthly_quota: auth.tier.monthly_quota,
            requested_count: requestedCount,
            seed_used: seedUsed,
        }),
    });
    const res = await doResp.json();
    if (!res.allowed) {
        if (res.reason === 'rate_limited') {
            return {
                ok: false,
                response: errorResponse(
                    `Rate limit exceeded (${auth.tier.rpm} requests/minute for '${auth.tier.label}'). Please retry shortly.`,
                    429,
                    'rate_limited',
                    { limit_per_minute: auth.tier.rpm },
                    { 'Retry-After': '60', 'X-RateLimit-Limit': String(auth.tier.rpm), 'X-RateLimit-Remaining': '0' },
                    auth.corsHeaders
                ),
            };
        }
        const rem = Number(res.remaining || 0);
        const curUsed = Number(res.used || 0);
        return {
            ok: false,
            response: errorResponse(
                `Monthly quota exceeded (${curUsed}/${auth.tier.monthly_quota} questions used in ${monthKey}, ${rem} remaining).`,
                429,
                'quota_exceeded',
                {
                    period: monthKey,
                    plan: auth.tier.plan,
                    monthly_quota: auth.tier.monthly_quota,
                    used: curUsed,
                    remaining: rem,
                },
                {
                    'X-Plan': auth.tier.plan,
                    'X-Quota-Period': monthKey,
                    'X-Quota-Limit': String(auth.tier.monthly_quota),
                    'X-Quota-Used': String(curUsed),
                    'X-Quota-Remaining': String(rem),
                },
                auth.corsHeaders
            ),
        };
    }

    return {
        ok: true,
        monthKey,
        rpmRemaining: Number(res.rpm_remaining ?? 0),
        reservedUsed: Number(res.used ?? 0),
    };
}

async function listAllKeyRecords(kv) {
    const keys = [];
    let cursor;
    do {
        const page = await kv.list({ prefix: 'key:', cursor });
        if (Array.isArray(page.keys)) {
            keys.push(...page.keys);
        }
        cursor = page.list_complete ? undefined : page.cursor;
    } while (cursor);
    return keys;
}

async function handleAdminRequest(request, env, url) {
    const adminCors = evaluateCors(request, env, { isAdmin: true, allowAuthHeaders: false });
    const adminJson = (body, status = 200, extraHeaders = {}) =>
        jsonResponse(body, status, { ...NO_STORE_HEADERS, ...extraHeaders }, adminCors.headers);
    const adminError = (message, status, errorCode, extra = {}, extraHeaders = {}) =>
        errorResponse(message, status, errorCode, extra, extraHeaders, adminCors.headers);

    if (!adminCors.allowed) {
        return adminError('Cross-origin admin request forbidden.', 403, 'forbidden_admin_origin');
    }

    if (!env || !env.ADMIN_SECRET || !env.API_KEYS_KV) {
        return adminError('Admin service is currently unavailable.', 503, 'admin_not_configured');
    }

    const clientIp = (
        request.headers.get('CF-Connecting-IP') ||
        (request.headers.get('X-Forwarded-For') || '').split(',')[0] ||
        'unknown'
    ).trim();
    const ipHash = await sha256Hex(clientIp);
    const ipStub = env.RATE_LIMITER
        ? env.RATE_LIMITER.get(env.RATE_LIMITER.idFromName(`admin_ip:${ipHash}`))
        : null;

    if (ipStub) {
        const chk = await (await ipStub.fetch('https://do/admin-fail-check', { method: 'POST' })).json();
        if (chk.locked) {
            return adminError(
                'Too many failed admin authentication attempts. Please retry later.',
                429,
                'admin_rate_limited',
                { retry_after_seconds: chk.retry_after_seconds },
                { 'Retry-After': String(chk.retry_after_seconds) }
            );
        }
    }

    const providedAdmin = request.headers.get('X-Admin-Secret') || '';
    if (!providedAdmin) {
        return adminError('Missing X-Admin-Secret header.', 401, 'missing_admin_secret');
    }

    const adminValid = await timingSafeEqualAsync(providedAdmin, env.ADMIN_SECRET);
    if (!adminValid) {
        if (ipStub) {
            const rec = await (
                await ipStub.fetch('https://do/admin-fail-record', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ max_failures: ADMIN_MAX_FAILURES, lockout_seconds: ADMIN_LOCKOUT_SECONDS }),
                })
            ).json();
            if (rec.locked) {
                return adminError(
                    'Too many failed admin authentication attempts. Please retry later.',
                    429,
                    'admin_rate_limited',
                    { retry_after_seconds: rec.retry_after_seconds },
                    { 'Retry-After': String(rec.retry_after_seconds) }
                );
            }
        }
        return adminError('Invalid X-Admin-Secret.', 403, 'invalid_admin_secret');
    }

    if (ipStub) {
        await ipStub.fetch('https://do/admin-fail-clear', { method: 'POST' });
    }

    const path = url.pathname;
    const monthKey = getMonthKey();

    if (path === '/v1/admin/plans' && request.method === 'GET') {
        return adminJson({ plans: PLAN_TIERS });
    }

    if (path === '/v1/admin/keys' && request.method === 'GET') {
        const listed = await listAllKeyRecords(env.API_KEYS_KV);
        const rows = await Promise.all(
            listed.map(async (entry) => {
                const keyHash = entry.name.slice(4);
                const rec = await env.API_KEYS_KV.get(entry.name, { type: 'json' });
                if (!rec) return null;
                const tier = resolveTierConfig(rec);
                const used = await getAuthoritativeUsage(env, keyHash, monthKey);
                const remaining = tier.monthly_quota < 0 ? -1 : Math.max(0, tier.monthly_quota - used);
                return {
                    key_hash: keyHash,
                    key_prefix: rec.key_prefix,
                    owner_name: rec.owner_name,
                    owner_email: rec.owner_email || null,
                    plan: tier.plan,
                    plan_label: tier.label,
                    active: rec.active !== false,
                    monthly_quota: tier.monthly_quota,
                    custom_monthly_quota: rec.custom_monthly_quota ?? null,
                    max_count_per_request: tier.max_count,
                    rate_limit_per_min: tier.rpm,
                    used,
                    remaining,
                    period: monthKey,
                    created_at: rec.created_at,
                    expires_at: rec.expires_at || null,
                };
            })
        );
        const items = rows.filter(Boolean).sort((a, b) => String(b.created_at).localeCompare(String(a.created_at)));
        return adminJson({ period: monthKey, total: items.length, keys: items });
    }

    if (path === '/v1/admin/keys' && request.method === 'POST') {
        let body;
        try {
            body = await request.json();
        } catch (_) {
            return adminError('Invalid JSON body.', 400, 'invalid_json');
        }
        const ownerName = String(body?.owner_name || '').trim();
        if (!ownerName) {
            return adminError("'owner_name' is required.", 400, 'missing_owner_name');
        }
        const plan = String(body?.plan || 'free').trim().toLowerCase();
        if (!(plan in PLAN_TIERS)) {
            return adminError(
                `Invalid plan '${plan}'. Choose one of: ${Object.keys(PLAN_TIERS).join(', ')}.`,
                400,
                'invalid_plan'
            );
        }

        let customQuota = null;
        if (body.custom_monthly_quota !== undefined && body.custom_monthly_quota !== null && body.custom_monthly_quota !== '') {
            customQuota = Number(body.custom_monthly_quota);
            if (!Number.isInteger(customQuota) || customQuota < -1) {
                return adminError("'custom_monthly_quota' must be an integer >= -1.", 400, 'invalid_quota');
            }
        }

        const apiKey = generateApiKey();
        const keyHash = await sha256Hex(apiKey);
        const record = {
            key_hash: keyHash,
            key_prefix: `${apiKey.slice(0, 15)}...`,
            owner_name: ownerName,
            owner_email: body.owner_email ? String(body.owner_email).trim() : null,
            plan,
            custom_monthly_quota: customQuota,
            active: true,
            created_at: new Date().toISOString(),
            expires_at: body.expires_at ? String(body.expires_at).trim() : null,
        };

        await env.API_KEYS_KV.put(`key:${keyHash}`, JSON.stringify(record));
        const tier = resolveTierConfig(record);

        return adminJson(
            {
                message: 'API key created. Store api_key securely — it will not be shown again.',
                api_key: apiKey,
                key_hash: keyHash,
                ...record,
                plan_label: tier.label,
                monthly_quota: tier.monthly_quota,
                max_count_per_request: tier.max_count,
                rate_limit_per_min: tier.rpm,
            },
            201
        );
    }

    if (path === '/v1/admin/keys/update' && request.method === 'POST') {
        let body;
        try {
            body = await request.json();
        } catch (_) {
            return adminError('Invalid JSON body.', 400, 'invalid_json');
        }
        const keyHash = String(body?.key_hash || '').trim();
        if (!keyHash) {
            return adminError("'key_hash' is required.", 400, 'missing_key_hash');
        }
        const existing = await env.API_KEYS_KV.get(`key:${keyHash}`, { type: 'json' });
        if (!existing) {
            return adminError('API key record not found.', 404, 'key_not_found');
        }

        if (body.plan !== undefined) {
            const p = String(body.plan).trim().toLowerCase();
            if (!(p in PLAN_TIERS)) {
                return adminError(`Invalid plan '${p}'.`, 400, 'invalid_plan');
            }
            existing.plan = p;
        }
        if (body.active !== undefined) {
            existing.active = Boolean(body.active);
        }
        if (body.custom_monthly_quota !== undefined) {
            existing.custom_monthly_quota =
                body.custom_monthly_quota === null || body.custom_monthly_quota === ''
                    ? null
                    : Number(body.custom_monthly_quota);
        }
        if (body.expires_at !== undefined) {
            existing.expires_at = body.expires_at ? String(body.expires_at).trim() : null;
        }
        existing.updated_at = new Date().toISOString();
        await env.API_KEYS_KV.put(`key:${keyHash}`, JSON.stringify(existing));

        if (body.reset_usage === true) {
            await env.API_KEYS_KV.delete(`usage:${keyHash}:${monthKey}`);
            if (env.RATE_LIMITER) {
                const stub = getKeyLimiterStub(env, keyHash);
                await stub.fetch('https://do/reset', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ month_key: monthKey }),
                });
            }
        }

        const tier = resolveTierConfig(existing);
        const used = await getAuthoritativeUsage(env, keyHash, monthKey);
        return adminJson({
            key_hash: keyHash,
            ...existing,
            plan_label: tier.label,
            monthly_quota: tier.monthly_quota,
            used,
            remaining: tier.monthly_quota < 0 ? -1 : Math.max(0, tier.monthly_quota - used),
            period: monthKey,
        });
    }

    if (path === '/v1/admin/keys' && request.method === 'DELETE') {
        let keyHash = url.searchParams.get('key_hash') || '';
        if (!keyHash) {
            try {
                const body = await request.json();
                keyHash = String(body?.key_hash || '').trim();
            } catch (_) {}
        }
        if (!keyHash) {
            return adminError("'key_hash' is required.", 400, 'missing_key_hash');
        }
        const ops = [
            env.API_KEYS_KV.delete(`key:${keyHash}`),
            env.API_KEYS_KV.delete(`usage:${keyHash}:${monthKey}`),
        ];
        if (env.RATE_LIMITER) {
            ops.push(
                getKeyLimiterStub(env, keyHash).fetch('https://do/reset', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({}),
                })
            );
        }
        await Promise.all(ops);
        return adminJson({ deleted: true, key_hash: keyHash });
    }

    return adminError(`Unknown admin route '${path}'.`, 404, 'not_found');
}

async function handleFetch(request, env, ctx, reqId) {
    const url = new URL(request.url);
        const path = url.pathname;
        const isAdminRoute = path.startsWith('/v1/admin/');
        const isAuthApiRoute = path === '/v1/usage' || path === '/v1/catalog' || path === '/v1/questions';

        if (request.method === 'OPTIONS') {
            const cors = evaluateCors(request, env, {
                isAdmin: isAdminRoute,
                allowAuthHeaders: isAuthApiRoute,
            });
            if (!cors.allowed) {
                return new Response(null, { status: 403, headers: { ...SECURITY_HEADERS, ...NO_STORE_HEADERS, ...cors.headers } });
            }
            return new Response(null, { status: 204, headers: { ...SECURITY_HEADERS, ...cors.headers } });
        }

        if (isAdminRoute) {
            return handleAdminRequest(request, env, url);
        }

        const cors = evaluateCors(request, env, {
            isAdmin: false,
            allowAuthHeaders: isAuthApiRoute,
        });
        if (!cors.allowed) {
            return errorResponse('Cross-origin request forbidden.', 403, 'forbidden_origin', {}, {}, cors.headers);
        }

        const upstreamBase = getUpstreamBase(env);
        const authRequired = isAuthEnabled(env);

        // 1. Minimal root response (no route map, tier internals, or config flags)
        if ((path === '/' || path === '') && request.method === 'GET') {
            return jsonResponse(
                {
                    service: 'D-TECH CAPS Question API',
                    status: 'ok',
                    docs: 'https://quiz-api.dtech-services.co.za/docs.html',
                },
                200,
                { 'Cache-Control': 'public, max-age=60' },
                cors.headers
            );
        }

        // 2. Self-service usage inspection (authenticated, zero quota cost)
        if (path === '/v1/usage' && request.method === 'GET') {
            if (!authRequired && (!env || !env.API_KEYS_KV)) {
                return jsonResponse(
                    { auth_required: false, message: 'Authentication disabled.' },
                    200,
                    NO_STORE_HEADERS,
                    cors.headers
                );
            }
            const auth = await authenticateApiKey(request, env, cors.headers);
            if (!auth.ok) {
                return auth.response;
            }
            const monthKey = getMonthKey();
            const used = await getAuthoritativeUsage(env, auth.keyHash, monthKey);
            const remaining = auth.tier.monthly_quota < 0 ? -1 : Math.max(0, auth.tier.monthly_quota - used);
            return jsonResponse(
                {
                    auth_required: true,
                    key_prefix: auth.record.key_prefix,
                    owner_name: auth.record.owner_name,
                    plan: auth.tier.plan,
                    plan_label: auth.tier.label,
                    active: auth.record.active !== false,
                    expires_at: auth.record.expires_at || null,
                    period: monthKey,
                    monthly_quota: auth.tier.monthly_quota,
                    used,
                    remaining,
                    max_count_per_request: auth.tier.max_count,
                    rate_limit_per_min: auth.tier.rpm,
                },
                200,
                NO_STORE_HEADERS,
                cors.headers
            );
        }

        if (!isUpstreamConfigured(upstreamBase)) {
            return errorResponse('API upstream service is currently unavailable.', 503, 'upstream_not_configured', {}, {}, cors.headers);
        }

        // 3. Public health check
        if (path === '/health' && (request.method === 'GET' || request.method === 'HEAD')) {
            try {
                const upstreamResp = await fetchWithTimeout(
                    `${upstreamBase}${path}`,
                    {
                        method: request.method,
                        headers: buildUpstreamHeaders(env, false, reqId),
                    },
                    UPSTREAM_HEALTH_TIMEOUT_MS
                );
                const outHeaders = new Headers(upstreamResp.headers);
                Object.entries(SECURITY_HEADERS).forEach(([k, v]) => outHeaders.set(k, v));
                Object.entries(cors.headers).forEach(([k, v]) => outHeaders.set(k, v));
                return new Response(upstreamResp.body, { status: upstreamResp.status, headers: outHeaders });
            } catch (err) {
                if (err && err.isTimeout) {
                    return errorResponse('Upstream health check timed out.', 504, 'gateway_timeout', {}, {}, cors.headers);
                }
                return errorResponse(`Failed to reach upstream: ${err.message}`, 502, 'upstream_unreachable', {}, {}, cors.headers);
            }
        }

        // 4. Authenticated curriculum catalog (/v1/catalog) with atomic RPM protection
        if (path === '/v1/catalog' && request.method === 'GET') {
            let auth = null;
            let rl = null;
            if (authRequired) {
                auth = await authenticateApiKey(request, env, cors.headers);
                if (!auth.ok) {
                    return auth.response;
                }
                auth.corsHeaders = cors.headers;
                rl = await enforceDoRateAndQuota(env, auth, 0);
                if (!rl.ok) {
                    return rl.response;
                }
            }

            const cache = typeof caches !== 'undefined' && caches.default ? caches.default : null;
            const cacheKey = new Request(`https://internal-cache.dtech/v1/catalog${url.search}`, { method: 'GET' });
            if (cache) {
                const cachedResp = await cache.match(cacheKey);
                if (cachedResp) {
                    const hitHeaders = new Headers(cachedResp.headers);
                    Object.entries(SECURITY_HEADERS).forEach(([k, v]) => hitHeaders.set(k, v));
                    Object.entries(NO_STORE_HEADERS).forEach(([k, v]) => hitHeaders.set(k, v));
                    Object.entries(cors.headers).forEach(([k, v]) => hitHeaders.set(k, v));
                    hitHeaders.set('X-DTech-Cache', 'HIT');
                    if (rl) {
                        hitHeaders.set('X-RateLimit-Limit', String(auth.tier.rpm));
                        hitHeaders.set('X-RateLimit-Remaining', String(rl.rpmRemaining));
                    }
                    return new Response(cachedResp.body, { status: cachedResp.status, headers: hitHeaders });
                }
            }

            try {
                const upstreamResp = await fetchWithTimeout(
                    `${upstreamBase}${path}${url.search}`,
                    {
                        method: 'GET',
                        headers: buildUpstreamHeaders(env, false, reqId),
                    },
                    UPSTREAM_CATALOG_TIMEOUT_MS
                );
                const bodyText = await upstreamResp.text();
                if (cache && upstreamResp.ok) {
                    const cacheEntry = new Response(bodyText, {
                        status: upstreamResp.status,
                        headers: {
                            'Content-Type': upstreamResp.headers.get('Content-Type') || 'application/json; charset=utf-8',
                            'Cache-Control': `public, max-age=${CATALOG_CACHE_TTL_SECONDS}`,
                        },
                    });
                    if (ctx && typeof ctx.waitUntil === 'function') {
                        ctx.waitUntil(cache.put(cacheKey, cacheEntry));
                    } else {
                        await cache.put(cacheKey, cacheEntry);
                    }
                }
                const outHeaders = {
                    'Content-Type': upstreamResp.headers.get('Content-Type') || 'application/json; charset=utf-8',
                    'X-DTech-Cache': 'MISS',
                    ...SECURITY_HEADERS,
                    ...NO_STORE_HEADERS,
                    ...cors.headers,
                };
                if (rl) {
                    outHeaders['X-RateLimit-Limit'] = String(auth.tier.rpm);
                    outHeaders['X-RateLimit-Remaining'] = String(rl.rpmRemaining);
                }
                return new Response(bodyText, { status: upstreamResp.status, headers: outHeaders });
            } catch (err) {
                if (err && err.isTimeout) {
                    return errorResponse('Catalog upstream timed out.', 504, 'gateway_timeout', {}, {}, cors.headers);
                }
                return errorResponse(`Failed to reach catalog upstream: ${err.message}`, 502, 'upstream_unreachable', {}, {}, cors.headers);
            }
        }

        // 5. Protected Question Generation (/v1/questions): Auth BEFORE body parsing & validation!
        if (path !== '/v1/questions') {
            return errorResponse(`Unknown route '${path}'.`, 404, 'not_found', {}, {}, cors.headers);
        }

        if (request.method !== 'GET' && request.method !== 'POST') {
            return errorResponse(`Method ${request.method} not allowed.`, 405, 'method_not_allowed', {}, {}, cors.headers);
        }

        let auth = null;
        if (authRequired) {
            auth = await authenticateApiKey(request, env, cors.headers);
            if (!auth.ok) {
                return auth.response;
            }
            auth.corsHeaders = cors.headers;
        }

        let params;
        let forwardBody = null;
        if (request.method === 'GET') {
            params = Object.fromEntries(url.searchParams.entries());
        } else {
            const lenHdr = Number(request.headers.get('Content-Length') || 0);
            if (lenHdr > MAX_POST_BODY_BYTES) {
                return errorResponse('Request payload too large.', 413, 'payload_too_large', {}, {}, cors.headers);
            }
            const rawBody = await request.text();
            if (rawBody.length > MAX_POST_BODY_BYTES) {
                return errorResponse('Request payload too large.', 413, 'payload_too_large', {}, {}, cors.headers);
            }
            try {
                params = JSON.parse(rawBody || '{}');
            } catch (_) {
                return errorResponse('Invalid JSON body.', 400, 'invalid_json', {}, {}, cors.headers);
            }
            if (!params || typeof params !== 'object' || Array.isArray(params)) {
                return errorResponse('Request body must be a JSON object.', 400, 'invalid_body', {}, {}, cors.headers);
            }
            forwardBody = rawBody;
        }

        const paramErr = validateQuestionParams(params);
        if (paramErr) {
            return errorResponse(paramErr, 400, 'invalid_parameters', {}, {}, cors.headers);
        }

        const requestedCount = params.count !== undefined && params.count !== '' ? Number(params.count) : 20;

        let rlState = null;
        if (auth) {
            if (requestedCount > auth.tier.max_count) {
                return errorResponse(
                    `Requested count (${requestedCount}) exceeds your '${auth.tier.label}' plan limit of ${auth.tier.max_count} questions per request.`,
                    400,
                    'plan_count_limit_exceeded',
                    { plan: auth.tier.plan, max_count_per_request: auth.tier.max_count },
                    {},
                    cors.headers
                );
            }
            rlState = await enforceDoRateAndQuota(env, auth, requestedCount);
            if (!rlState.ok) {
                return rlState.response;
            }
        }

        const reconcileUsage = async (delta) => {
            if (!auth || !rlState || delta === 0) return rlState ? rlState.reservedUsed : 0;
            const stub = getKeyLimiterStub(env, auth.keyHash);
            const r = await stub.fetch('https://do/reconcile', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ month_key: rlState.monthKey, delta }),
            });
            const d = await r.json();
            return Number(d.used || 0);
        };

        try {
            const upstreamResp = await fetchWithTimeout(
                `${upstreamBase}${path}${url.search}`,
                {
                    method: request.method,
                    headers: buildUpstreamHeaders(env, forwardBody !== null, reqId),
                    body: forwardBody,
                },
                UPSTREAM_QUESTIONS_TIMEOUT_MS
            );

            const outHeaders = new Headers(upstreamResp.headers);
            Object.entries(SECURITY_HEADERS).forEach(([k, v]) => outHeaders.set(k, v));
            Object.entries(NO_STORE_HEADERS).forEach(([k, v]) => outHeaders.set(k, v));
            Object.entries(cors.headers).forEach(([k, v]) => outHeaders.set(k, v));
            outHeaders.set('X-DTech-Cache', 'BYPASS');

            if (auth && upstreamResp.ok) {
                let billedCount = requestedCount;
                try {
                    const parsed = await upstreamResp.clone().json();
                    if (parsed && parsed.meta && typeof parsed.meta.count === 'number') {
                        billedCount = parsed.meta.count;
                    }
                } catch (_) {}

                let finalUsed = rlState.reservedUsed;
                if (billedCount !== requestedCount) {
                    finalUsed = await reconcileUsage(billedCount - requestedCount);
                }

                // Async mirror to KV for admin backup observability
                const usageKey = `usage:${auth.keyHash}:${rlState.monthKey}`;
                const mirror = env.API_KEYS_KV.put(usageKey, String(finalUsed), { expirationTtl: 65 * 86400 });
                if (ctx && typeof ctx.waitUntil === 'function') {
                    ctx.waitUntil(mirror);
                } else {
                    await mirror;
                }

                const rem = auth.tier.monthly_quota < 0 ? -1 : Math.max(0, auth.tier.monthly_quota - finalUsed);
                outHeaders.set('X-Plan', auth.tier.plan);
                outHeaders.set('X-Quota-Period', rlState.monthKey);
                outHeaders.set('X-Quota-Limit', String(auth.tier.monthly_quota));
                outHeaders.set('X-Quota-Used', String(finalUsed));
                outHeaders.set('X-Quota-Remaining', String(rem));
                outHeaders.set('X-RateLimit-Limit', String(auth.tier.rpm));
                outHeaders.set('X-RateLimit-Remaining', String(rlState.rpmRemaining));
            } else if (auth) {
                await reconcileUsage(-requestedCount);
                outHeaders.set('X-Plan', auth.tier.plan);
            }

            return new Response(upstreamResp.body, {
                status: upstreamResp.status,
                headers: outHeaders,
            });
        } catch (err) {
            if (auth && rlState) {
                await reconcileUsage(-requestedCount);
            }
            if (err && err.isTimeout) {
                return errorResponse(
                    'Question engine timed out while generating questions. Your quota was not charged.',
                    504,
                    'gateway_timeout',
                    {},
                    {},
                    cors.headers
                );
            }
            return errorResponse(
                `Failed to reach question engine upstream: ${err.message}`,
                502,
                'upstream_unreachable',
                {},
                {},
                cors.headers
            );
        }
}

export default {
    async fetch(request, env, ctx) {
        const incomingRid = (request.headers.get('X-Request-Id') || '').trim();
        const reqId = /^[A-Za-z0-9._-]{1,64}$/.test(incomingRid)
            ? incomingRid
            : (typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function'
                ? crypto.randomUUID()
                : `${Date.now()}-${Math.random().toString(16).slice(2, 10)}`);
        const resp = await handleFetch(request, env, ctx, reqId);
        const outHeaders = new Headers(resp.headers);
        if (!outHeaders.has('X-Request-Id')) {
            outHeaders.set('X-Request-Id', reqId);
        }
        return new Response(resp.body, {
            status: resp.status,
            statusText: resp.statusText,
            headers: outHeaders,
        });
    },

    async scheduled(event, env, ctx) {
        const upstreamBase = getUpstreamBase(env);
        if (!isUpstreamConfigured(upstreamBase)) {
            return;
        }
        ctx.waitUntil(
            fetchWithTimeout(
                `${upstreamBase}/health`,
                {
                    method: 'GET',
                    headers: { Accept: 'application/json', 'User-Agent': 'DTech-KeepWarm-Cron/1.0' },
                },
                UPSTREAM_HEALTH_TIMEOUT_MS
            ).catch(() => {})
        );
    },
};
