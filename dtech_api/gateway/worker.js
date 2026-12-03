/**
 * D-TECH Question Generation API — Cloudflare Worker Gateway (v2 Auth, Quotas & Origin Lockdown)
 *
 * Custom Domain: https://qapi.dtech-services.co.za
 * Workers.dev:   https://sparkling-lake-f2d4.dtech2j.workers.dev
 *
 * Security & Metering Architecture:
 *   1. Public endpoints: GET /, GET /health, GET /v1/catalog (edge-cached 600s).
 *   2. Protected endpoints (when API_KEYS_KV is bound or AUTH_REQUIRED=true):
 *      - GET/POST /v1/questions  (X-API-Key / Bearer token, plan max_count, RPM rate limit, monthly quota)
 *      - GET /v1/usage           (inspect remaining monthly question quota for a key)
 *   3. Admin endpoints (/v1/admin/*):
 *      - Require X-Admin-Secret matching env.ADMIN_SECRET (constant-time compare).
 *   4. Origin Lockdown:
 *      - Injects X-Gateway-Secret (env.GATEWAY_SECRET) on upstream requests to Render so direct
 *        calls bypassing qapi.dtech-services.co.za are rejected with HTTP 403.
 *
 * Required Cloudflare Dashboard Setup for v2 Strict Mode:
 *   - KV Namespace Binding: API_KEYS_KV
 *   - Secrets:              ADMIN_SECRET, GATEWAY_SECRET (must match Render GATEWAY_SECRET)
 *   - Variables:            CLOUD_RUN_URL = "https://dtech-question-api.onrender.com"
 */

const DEFAULT_CLOUD_RUN_URL = 'https://REPLACE_WITH_YOUR_CLOUD_RUN_URL.run.app';
const CATALOG_CACHE_TTL_SECONDS = 600;
const ABSOLUTE_MAX_COUNT = 500;
const DEFAULT_ADMIN_ALLOWED_ORIGINS = ['https://quiz-api.dtech-services.co.za'];
const ADMIN_MAX_FAILURES = 5;
const ADMIN_LOCKOUT_SECONDS = 900; // 15 minutes
const VALID_DIFFICULTIES = new Set(['easy', 'medium', 'middle', 'med', 'hard', 'mixed', 'all']);
const VALID_MODES = new Set(['mcq', 'exam']);
const VALID_DIAGRAMS = new Set(['config', 'svg', 'none']);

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

const CORS_HEADERS = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type, Authorization, X-API-Key',
    'Access-Control-Expose-Headers':
        'X-DTech-Gateway, X-DTech-Cache, X-Plan, X-Quota-Period, X-Quota-Limit, X-Quota-Used, X-Quota-Remaining, X-RateLimit-Limit, X-RateLimit-Remaining',
};

function getAllowedAdminOrigins(env) {
    const allowed = new Set(DEFAULT_ADMIN_ALLOWED_ORIGINS);
    const extra = env && env.ADMIN_ALLOWED_ORIGINS ? String(env.ADMIN_ALLOWED_ORIGINS) : '';
    for (const part of extra.split(',')) {
        const trimmed = part.trim();
        if (trimmed) {
            allowed.add(trimmed);
        }
    }
    return allowed;
}

function evaluateAdminCors(request, env) {
    const origin = (request.headers.get('Origin') || '').trim();
    const headers = {
        'Access-Control-Allow-Methods': 'GET, POST, DELETE, OPTIONS',
        'Access-Control-Allow-Headers': 'Content-Type, X-Admin-Secret',
        'Access-Control-Expose-Headers': 'X-DTech-Gateway, Retry-After',
        Vary: 'Origin',
    };
    if (!origin) {
        return { allowed: true, headers };
    }
    const allowedSet = getAllowedAdminOrigins(env);
    if (allowedSet.has(origin)) {
        headers['Access-Control-Allow-Origin'] = origin;
        return { allowed: true, headers };
    }
    return { allowed: false, headers };
}

function jsonResponse(body, status = 200, extraHeaders = {}, corsHeaders = CORS_HEADERS) {
    return new Response(JSON.stringify(body, null, 2), {
        status,
        headers: {
            'Content-Type': 'application/json; charset=utf-8',
            'X-DTech-Gateway': 'cloudflare-v2',
            ...corsHeaders,
            ...extraHeaders,
        },
    });
}

function errorResponse(message, status, errorCode, extra = {}, extraHeaders = {}, corsHeaders = CORS_HEADERS) {
    return jsonResponse(
        {
            error: message,
            error_code: errorCode,
            ...extra,
        },
        status,
        extraHeaders,
        corsHeaders
    );
}

function getUpstreamBase(env) {
    const raw = (env && env.CLOUD_RUN_URL) ? String(env.CLOUD_RUN_URL).trim() : DEFAULT_CLOUD_RUN_URL;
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
    return now.toISOString().slice(0, 7); // YYYY-MM (UTC)
}

function getMinuteKey(now = new Date()) {
    return now.toISOString().slice(0, 16).replace(/[-:T]/g, ''); // YYYYMMDDHHMM (UTC)
}

async function sha256Hex(value) {
    const bytes = new TextEncoder().encode(String(value));
    const digest = await crypto.subtle.digest('SHA-256', bytes);
    return Array.from(new Uint8Array(digest))
        .map((b) => b.toString(16).padStart(2, '0'))
        .join('');
}

function timingSafeEqual(a, b) {
    const sa = String(a || '');
    const sb = String(b || '');
    if (!sa || !sb || sa.length !== sb.length) {
        return false;
    }
    let diff = 0;
    for (let i = 0; i < sa.length; i++) {
        diff |= sa.charCodeAt(i) ^ sb.charCodeAt(i);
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

function buildUpstreamHeaders(env, hasJsonBody = false) {
    const headers = new Headers({ Accept: 'application/json' });
    if (hasJsonBody) {
        headers.set('Content-Type', 'application/json');
    }
    if (env && env.GATEWAY_SECRET) {
        headers.set('X-Gateway-Secret', String(env.GATEWAY_SECRET).trim());
    }
    return headers;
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

async function authenticateApiKey(request, env) {
    if (!env || !env.API_KEYS_KV) {
        return {
            ok: false,
            response: errorResponse(
                'Authentication KV store (API_KEYS_KV) is not bound to this Worker.',
                503,
                'kv_not_bound'
            ),
        };
    }

    const rawKey = extractApiKey(request);
    if (!rawKey) {
        return {
            ok: false,
            response: errorResponse(
                'API key required. Pass your key via the X-API-Key header or Authorization: Bearer <key>.',
                401,
                'missing_api_key'
            ),
        };
    }

    const keyHash = await sha256Hex(rawKey);
    const record = await env.API_KEYS_KV.get(`key:${keyHash}`, { type: 'json' });
    if (!record) {
        return {
            ok: false,
            response: errorResponse('Invalid API key.', 401, 'invalid_api_key'),
        };
    }

    if (record.active === false) {
        return {
            ok: false,
            response: errorResponse('This API key has been suspended or revoked.', 403, 'key_revoked'),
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
                    'key_expired'
                ),
            };
        }
    }

    return { ok: true, keyHash, record, tier: resolveTierConfig(record) };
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
    const adminCors = evaluateAdminCors(request, env);
    const adminJson = (body, status = 200, extraHeaders = {}) =>
        jsonResponse(body, status, { 'Cache-Control': 'no-store', ...extraHeaders }, adminCors.headers);
    const adminError = (message, status, errorCode, extra = {}, extraHeaders = {}) =>
        errorResponse(message, status, errorCode, extra, { 'Cache-Control': 'no-store', ...extraHeaders }, adminCors.headers);

    if (!adminCors.allowed) {
        return adminError('Cross-origin admin request forbidden.', 403, 'forbidden_admin_origin');
    }

    if (!env || !env.ADMIN_SECRET || !env.API_KEYS_KV) {
        return adminError(
            'Admin API is disabled until ADMIN_SECRET and API_KEYS_KV are configured on the Worker.',
            503,
            'admin_not_configured'
        );
    }

    const clientIp =
        (request.headers.get('CF-Connecting-IP') ||
            (request.headers.get('X-Forwarded-For') || '').split(',')[0] ||
            'unknown').trim();
    const failKey = `admin_fail:${await sha256Hex(clientIp)}`;
    const failCount = Number((await env.API_KEYS_KV.get(failKey)) || 0);
    if (failCount >= ADMIN_MAX_FAILURES) {
        return adminError(
            'Too many failed admin authentication attempts. Please retry later.',
            429,
            'admin_rate_limited',
            { retry_after_seconds: ADMIN_LOCKOUT_SECONDS },
            { 'Retry-After': String(ADMIN_LOCKOUT_SECONDS) }
        );
    }

    const providedAdmin = request.headers.get('X-Admin-Secret') || '';
    if (!providedAdmin) {
        return adminError('Missing X-Admin-Secret header.', 401, 'missing_admin_secret');
    }
    if (!timingSafeEqual(providedAdmin, env.ADMIN_SECRET)) {
        const nextFails = failCount + 1;
        await env.API_KEYS_KV.put(failKey, String(nextFails), { expirationTtl: ADMIN_LOCKOUT_SECONDS });
        if (nextFails >= ADMIN_MAX_FAILURES) {
            return adminError(
                'Too many failed admin authentication attempts. Please retry later.',
                429,
                'admin_rate_limited',
                { retry_after_seconds: ADMIN_LOCKOUT_SECONDS },
                { 'Retry-After': String(ADMIN_LOCKOUT_SECONDS) }
            );
        }
        return adminError('Invalid X-Admin-Secret.', 403, 'invalid_admin_secret');
    }
    if (failCount > 0) {
        await env.API_KEYS_KV.delete(failKey);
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
                const usedRaw = await env.API_KEYS_KV.get(`usage:${keyHash}:${monthKey}`);
                const used = Number(usedRaw || 0);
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
        }

        const tier = resolveTierConfig(existing);
        const usedRaw = await env.API_KEYS_KV.get(`usage:${keyHash}:${monthKey}`);
        const used = Number(usedRaw || 0);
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
        await Promise.all([
            env.API_KEYS_KV.delete(`key:${keyHash}`),
            env.API_KEYS_KV.delete(`usage:${keyHash}:${monthKey}`),
        ]);
        return adminJson({ deleted: true, key_hash: keyHash });
    }

    return adminError(`Unknown admin route '${path}'.`, 404, 'not_found');
}

export default {
    async fetch(request, env, ctx) {
        const url = new URL(request.url);
        const path = url.pathname;

        if (request.method === 'OPTIONS') {
            if (path.startsWith('/v1/admin/')) {
                const adminCors = evaluateAdminCors(request, env);
                if (!adminCors.allowed) {
                    return new Response(null, { status: 403, headers: adminCors.headers });
                }
                return new Response(null, { status: 204, headers: adminCors.headers });
            }
            return new Response(null, { status: 204, headers: CORS_HEADERS });
        }

        const upstreamBase = getUpstreamBase(env);
        const authRequired = isAuthEnabled(env);

        // 1. Public edge root metadata (does not wake upstream)
        if ((path === '/' || path === '') && request.method === 'GET') {
            return jsonResponse({
                service: 'D-TECH CAPS Question API Gateway',
                gateway_version: '2.1.0',
                auth_mode: authRequired ? (env && env.API_KEYS_KV ? 'api-key-v2' : 'api-key-v2 (kv_not_bound)') : 'open-v1',
                auth_required: authRequired,
                upstream_configured: isUpstreamConfigured(upstreamBase),
                plans: Object.fromEntries(
                    Object.entries(PLAN_TIERS).map(([id, p]) => [
                        id,
                        { label: p.label, monthly_quota: p.monthly_quota, max_count: p.max_count, rpm: p.rpm },
                    ])
                ),
                endpoints: [
                    'GET /health',
                    'GET /v1/catalog',
                    'GET /v1/usage (X-API-Key)',
                    'GET /v1/questions?grade=12&subject=mathematics&topic=calculus&difficulty=hard&count=20',
                    'POST /v1/questions',
                ],
            });
        }

        // 2. Admin routes (handled at edge via ADMIN_SECRET + API_KEYS_KV)
        if (path.startsWith('/v1/admin/')) {
            return handleAdminRequest(request, env, url);
        }

        // 3. Self-service usage endpoint
        if (path === '/v1/usage' && request.method === 'GET') {
            if (!authRequired && (!env || !env.API_KEYS_KV)) {
                return jsonResponse({
                    auth_required: false,
                    mode: 'open-v1',
                    message: 'Authentication is currently open; bind API_KEYS_KV to enable tracked quotas.',
                });
            }
            const auth = await authenticateApiKey(request, env);
            if (!auth.ok) {
                return auth.response;
            }
            const monthKey = getMonthKey();
            const usedRaw = await env.API_KEYS_KV.get(`usage:${auth.keyHash}:${monthKey}`);
            const used = Number(usedRaw || 0);
            const remaining = auth.tier.monthly_quota < 0 ? -1 : Math.max(0, auth.tier.monthly_quota - used);
            return jsonResponse({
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
            });
        }

        if (!isUpstreamConfigured(upstreamBase)) {
            return errorResponse(
                'Gateway upstream is not configured yet. Set CLOUD_RUN_URL in Cloudflare Worker Variables.',
                503,
                'upstream_not_configured'
            );
        }

        // 4. Public /health check
        if (path === '/health' && (request.method === 'GET' || request.method === 'HEAD')) {
            try {
                const upstreamResp = await fetch(`${upstreamBase}${path}`, {
                    method: request.method,
                    headers: buildUpstreamHeaders(env, false),
                });
                const outHeaders = new Headers(upstreamResp.headers);
                Object.entries(CORS_HEADERS).forEach(([k, v]) => outHeaders.set(k, v));
                outHeaders.set('X-DTech-Gateway', 'cloudflare-v2');
                return new Response(upstreamResp.body, { status: upstreamResp.status, headers: outHeaders });
            } catch (err) {
                return errorResponse(`Failed to reach upstream: ${err.message}`, 502, 'upstream_unreachable');
            }
        }

        // 5. Public edge-cached /v1/catalog (injects X-Gateway-Secret for origin lockdown)
        if (path === '/v1/catalog' && request.method === 'GET') {
            const cache = caches.default;
            const cacheKey = new Request(url.toString(), { method: 'GET' });
            const cachedResp = await cache.match(cacheKey);
            if (cachedResp) {
                const hitHeaders = new Headers(cachedResp.headers);
                Object.entries(CORS_HEADERS).forEach(([k, v]) => hitHeaders.set(k, v));
                hitHeaders.set('X-DTech-Gateway', 'cloudflare-v2');
                hitHeaders.set('X-DTech-Cache', 'HIT');
                return new Response(cachedResp.body, { status: cachedResp.status, headers: hitHeaders });
            }

            try {
                const upstreamResp = await fetch(`${upstreamBase}${path}${url.search}`, {
                    method: 'GET',
                    headers: buildUpstreamHeaders(env, false),
                });
                const bodyText = await upstreamResp.text();
                const headers = {
                    'Content-Type': upstreamResp.headers.get('Content-Type') || 'application/json; charset=utf-8',
                    'Cache-Control': upstreamResp.ok ? `public, max-age=${CATALOG_CACHE_TTL_SECONDS}` : 'no-store',
                    'X-DTech-Gateway': 'cloudflare-v2',
                    'X-DTech-Cache': 'MISS',
                    ...CORS_HEADERS,
                };
                const respToReturn = new Response(bodyText, { status: upstreamResp.status, headers });
                if (upstreamResp.ok && ctx && typeof ctx.waitUntil === 'function') {
                    ctx.waitUntil(cache.put(cacheKey, respToReturn.clone()));
                }
                return respToReturn;
            } catch (err) {
                return errorResponse(`Failed to reach catalog upstream: ${err.message}`, 502, 'upstream_unreachable');
            }
        }

        // 6. Strict Auth + Parameter Validation + Rate Limiting + Monthly Quotas on /v1/questions
        if (path !== '/v1/questions') {
            return errorResponse(`Unknown route '${path}'.`, 404, 'not_found');
        }

        let params;
        let forwardBody = null;
        if (request.method === 'GET') {
            params = Object.fromEntries(url.searchParams.entries());
        } else if (request.method === 'POST') {
            const rawBody = await request.text();
            try {
                params = JSON.parse(rawBody || '{}');
            } catch (_) {
                return errorResponse('Invalid JSON body.', 400, 'invalid_json');
            }
            if (!params || typeof params !== 'object' || Array.isArray(params)) {
                return errorResponse('Request body must be a JSON object.', 400, 'invalid_body');
            }
            forwardBody = rawBody;
        } else {
            return errorResponse(`Method ${request.method} not allowed.`, 405, 'method_not_allowed');
        }

        const paramErr = validateQuestionParams(params);
        if (paramErr) {
            return errorResponse(paramErr, 400, 'invalid_parameters');
        }

        const requestedCount = params.count !== undefined && params.count !== '' ? Number(params.count) : 20;

        let auth = null;
        let monthKey = null;
        let currentUsed = 0;
        let rlRemaining = null;

        if (authRequired) {
            auth = await authenticateApiKey(request, env);
            if (!auth.ok) {
                return auth.response;
            }

            if (requestedCount > auth.tier.max_count) {
                return errorResponse(
                    `Requested count (${requestedCount}) exceeds your '${auth.tier.label}' plan limit of ${auth.tier.max_count} questions per request.`,
                    400,
                    'plan_count_limit_exceeded',
                    { plan: auth.tier.plan, max_count_per_request: auth.tier.max_count }
                );
            }

            const now = new Date();
            const minKey = getMinuteKey(now);
            const rlStorageKey = `rl:${auth.keyHash}:${minKey}`;
            const curRpm = Number((await env.API_KEYS_KV.get(rlStorageKey)) || 0);
            if (curRpm >= auth.tier.rpm) {
                return errorResponse(
                    `Rate limit exceeded (${auth.tier.rpm} requests/minute for '${auth.tier.label}'). Please retry shortly.`,
                    429,
                    'rate_limited',
                    { limit_per_minute: auth.tier.rpm },
                    { 'Retry-After': '60', 'X-RateLimit-Limit': String(auth.tier.rpm), 'X-RateLimit-Remaining': '0' }
                );
            }
            rlRemaining = Math.max(0, auth.tier.rpm - (curRpm + 1));
            const rlWrite = env.API_KEYS_KV.put(rlStorageKey, String(curRpm + 1), { expirationTtl: 120 });
            if (ctx && typeof ctx.waitUntil === 'function') {
                ctx.waitUntil(rlWrite);
            } else {
                await rlWrite;
            }

            monthKey = getMonthKey(now);
            currentUsed = Number((await env.API_KEYS_KV.get(`usage:${auth.keyHash}:${monthKey}`)) || 0);
            if (auth.tier.monthly_quota >= 0 && currentUsed + requestedCount > auth.tier.monthly_quota) {
                const rem = Math.max(0, auth.tier.monthly_quota - currentUsed);
                return errorResponse(
                    `Monthly quota exceeded (${currentUsed}/${auth.tier.monthly_quota} questions used in ${monthKey}, ${rem} remaining).`,
                    429,
                    'quota_exceeded',
                    {
                        period: monthKey,
                        plan: auth.tier.plan,
                        monthly_quota: auth.tier.monthly_quota,
                        used: currentUsed,
                        remaining: rem,
                    },
                    {
                        'X-Plan': auth.tier.plan,
                        'X-Quota-Period': monthKey,
                        'X-Quota-Limit': String(auth.tier.monthly_quota),
                        'X-Quota-Used': String(currentUsed),
                        'X-Quota-Remaining': String(rem),
                    }
                );
            }
        }

        // 7. Forward authenticated request with X-Gateway-Secret to origin
        try {
            const upstreamResp = await fetch(`${upstreamBase}${path}${url.search}`, {
                method: request.method,
                headers: buildUpstreamHeaders(env, forwardBody !== null),
                body: forwardBody,
            });

            const outHeaders = new Headers(upstreamResp.headers);
            Object.entries(CORS_HEADERS).forEach(([k, v]) => outHeaders.set(k, v));
            outHeaders.set('X-DTech-Gateway', 'cloudflare-v2');
            outHeaders.set('X-DTech-Cache', 'BYPASS');

            if (auth && upstreamResp.ok) {
                let billedCount = requestedCount;
                try {
                    const parsed = await upstreamResp.clone().json();
                    if (parsed && parsed.meta && typeof parsed.meta.count === 'number') {
                        billedCount = parsed.meta.count;
                    }
                } catch (_) {}

                const newUsed = currentUsed + billedCount;
                const usageKey = `usage:${auth.keyHash}:${monthKey}`;
                await env.API_KEYS_KV.put(usageKey, String(newUsed), { expirationTtl: 65 * 86400 });

                const rem = auth.tier.monthly_quota < 0 ? -1 : Math.max(0, auth.tier.monthly_quota - newUsed);
                outHeaders.set('X-Plan', auth.tier.plan);
                outHeaders.set('X-Quota-Period', monthKey);
                outHeaders.set('X-Quota-Limit', String(auth.tier.monthly_quota));
                outHeaders.set('X-Quota-Used', String(newUsed));
                outHeaders.set('X-Quota-Remaining', String(rem));
                outHeaders.set('X-RateLimit-Limit', String(auth.tier.rpm));
                outHeaders.set('X-RateLimit-Remaining', String(rlRemaining ?? 0));
            } else if (auth) {
                outHeaders.set('X-Plan', auth.tier.plan);
            }

            return new Response(upstreamResp.body, {
                status: upstreamResp.status,
                headers: outHeaders,
            });
        } catch (err) {
            return errorResponse(
                `Failed to reach question engine upstream: ${err.message}`,
                502,
                'upstream_unreachable'
            );
        }
    },

    async scheduled(event, env, ctx) {
        const upstreamBase = getUpstreamBase(env);
        if (!isUpstreamConfigured(upstreamBase)) {
            return;
        }
        ctx.waitUntil(
            fetch(`${upstreamBase}/health`, {
                method: 'GET',
                headers: { Accept: 'application/json', 'User-Agent': 'DTech-KeepWarm-Cron/1.0' },
            }).catch(() => {})
        );
    },
};
