import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import worker, {
    RateLimiterDO,
    PURCHASABLE_PLANS,
    PLAN_TIERS,
    CREDIT_PACKS,
    PAYG_PRICING,
    getIsoWeekKey,
    calculatePaygCost,
    calculateCheckoutQuote,
    verifyFirebaseIdToken,
    verifyYocoWebhookSignature,
} from '../gateway/worker.js';

let DatabaseSync = null;
if (process.env.FORCE_FALLBACK_SQL !== '1') {
    try {
        ({ DatabaseSync } = await import('node:sqlite'));
    } catch (_) {
        DatabaseSync = null;
    }
}

class FallbackSqlEngine {
    constructor() {
        this.rpmWindows = new Map();
        this.monthlyQuota = new Map();
        this.adminLockout = null;
        this.creditWallet = null;
        this.claimState = null;
        this.opLock = null;
    }

    exec(sql, ...params) {
        const s = sql.replace(/\s+/g, ' ').trim();
        if (s.startsWith('CREATE TABLE')) {
            return { toArray: () => [] };
        }
        if (s.startsWith('DELETE FROM rpm_windows WHERE minute_key != ?')) {
            const keep = params[0];
            for (const k of [...this.rpmWindows.keys()]) {
                if (k !== keep) this.rpmWindows.delete(k);
            }
            return { toArray: () => [] };
        }
        if (s.startsWith('SELECT count FROM rpm_windows WHERE minute_key = ?')) {
            const val = this.rpmWindows.get(params[0]);
            return { toArray: () => (val === undefined ? [] : [{ count: val }]) };
        }
        if (s.startsWith('INSERT INTO rpm_windows')) {
            this.rpmWindows.set(params[0], Number(params[1]));
            return { toArray: () => [] };
        }
        if (s.startsWith('DELETE FROM rpm_windows')) {
            this.rpmWindows.clear();
            return { toArray: () => [] };
        }
        if (s.startsWith('SELECT used FROM monthly_quota WHERE month_key = ?')) {
            const val = this.monthlyQuota.get(params[0]);
            return { toArray: () => (val === undefined ? [] : [{ used: val }]) };
        }
        if (s.startsWith('INSERT INTO monthly_quota')) {
            this.monthlyQuota.set(params[0], Number(params[1]));
            return { toArray: () => [] };
        }
        if (s.startsWith('DELETE FROM monthly_quota WHERE month_key = ?')) {
            this.monthlyQuota.delete(params[0]);
            return { toArray: () => [] };
        }
        if (s.startsWith('DELETE FROM monthly_quota')) {
            this.monthlyQuota.clear();
            return { toArray: () => [] };
        }
        if (s.startsWith('SELECT balance, lifetime_added, lifetime_used, updated_at FROM credit_wallet')) {
            return { toArray: () => (this.creditWallet ? [this.creditWallet] : []) };
        }
        if (s.startsWith('INSERT INTO credit_wallet')) {
            this.creditWallet = {
                balance: Number(params[0]),
                lifetime_added: Number(params[1]),
                lifetime_used: Number(params[2]),
                updated_at: params[3],
            };
            return { toArray: () => [] };
        }
        if (s.startsWith('DELETE FROM credit_wallet')) {
            this.creditWallet = null;
            return { toArray: () => [] };
        }
        if (s.startsWith('SELECT fails, unlock_at FROM admin_lockout')) {
            return { toArray: () => (this.adminLockout ? [this.adminLockout] : []) };
        }
        if (s.startsWith('INSERT INTO admin_lockout')) {
            this.adminLockout = { fails: Number(params[0]), unlock_at: Number(params[1]) };
            return { toArray: () => [] };
        }
        if (s.startsWith('DELETE FROM admin_lockout')) {
            this.adminLockout = null;
            return { toArray: () => [] };
        }
        if (s.startsWith('SELECT claimed, pin_fails FROM claim_state')) {
            return { toArray: () => (this.claimState ? [this.claimState] : []) };
        }
        if (s.startsWith('SELECT claimed FROM claim_state')) {
            return { toArray: () => (this.claimState ? [{ claimed: this.claimState.claimed }] : []) };
        }
        if (s.startsWith('INSERT INTO claim_state (id, claimed, pin_fails) VALUES (1, 1, 0)')) {
            this.claimState = { claimed: 1, pin_fails: this.claimState ? this.claimState.pin_fails : 0 };
            return { toArray: () => [] };
        }
        if (s.startsWith('INSERT INTO claim_state')) {
            this.claimState = { claimed: Number(params[0]), pin_fails: Number(params[1]) };
            return { toArray: () => [] };
        }
        if (s.startsWith('DELETE FROM claim_state')) {
            this.claimState = null;
            return { toArray: () => [] };
        }
        if (s.startsWith('SELECT unlock_at FROM op_lock')) {
            return { toArray: () => (this.opLock ? [this.opLock] : []) };
        }
        if (s.startsWith('INSERT INTO op_lock')) {
            this.opLock = { unlock_at: Number(params[0]) };
            return { toArray: () => [] };
        }
        if (s.startsWith('DELETE FROM op_lock')) {
            this.opLock = null;
            return { toArray: () => [] };
        }
        throw new Error(`FallbackSqlEngine unsupported SQL: ${s}`);
    }
}

function createDoSqlAdapter() {
    if (!DatabaseSync) {
        return new FallbackSqlEngine();
    }
    const db = new DatabaseSync(':memory:');
    return {
        exec(sql, ...params) {
            const trimmed = sql.trim();
            if (params.length === 0) {
                if (/^SELECT\b/i.test(trimmed)) {
                    const rows = db.prepare(trimmed).all();
                    return { toArray: () => rows };
                }
                db.exec(trimmed);
                return { toArray: () => [] };
            }
            const stmt = db.prepare(trimmed);
            if (/^SELECT\b/i.test(trimmed)) {
                const rows = stmt.all(...params);
                return { toArray: () => rows };
            }
            stmt.run(...params);
            return { toArray: () => [] };
        },
    };
}

class MockKV {
    constructor() {
        this.map = new Map();
        this.meta = new Map();
    }
    async get(key, opts) {
        if (!this.map.has(key)) return null;
        const val = this.map.get(key);
        if (opts && opts.type === 'json') {
            return JSON.parse(val);
        }
        return val;
    }
    async put(key, value, opts) {
        this.map.set(key, String(value));
        this.meta.set(key, opts || {});
    }
    async delete(key) {
        this.map.delete(key);
        this.meta.delete(key);
    }
    async list({ prefix = '' } = {}) {
        const keys = [];
        for (const k of this.map.keys()) {
            if (!prefix || k.startsWith(prefix)) keys.push({ name: k });
        }
        return { keys, list_complete: true };
    }
}

function createMockEnv() {
    const kv = new MockKV();
    const doInstances = new Map();
    const env = {
        API_KEYS_KV: kv,
        ADMIN_SECRET: 'test-admin-secret-xyz',
        GATEWAY_SECRET: 'test-gw-secret-xyz',
        CLOUD_RUN_URL: 'https://mock-upstream.internal',
        ALLOWED_ORIGINS: 'https://quiz-api.dtech-services.co.za',
        ADMIN_ALLOWED_ORIGINS: 'https://quiz-api.dtech-services.co.za',
        RATE_LIMITER: {
            idFromName(name) {
                return name;
            },
            get(id) {
                if (!doInstances.has(id)) {
                    const sql = createDoSqlAdapter();
                    const instance = new RateLimiterDO({ storage: { sql } }, env);
                    doInstances.set(id, {
                        fetch(input, init) {
                            const req = input instanceof Request ? input : new Request(input, init);
                            return instance.fetch(req);
                        },
                    });
                }
                return doInstances.get(id);
            },
        },
    };
    return env;
}

const ADMIN_HDRS = {
    'X-Admin-Secret': 'test-admin-secret-xyz',
    'Content-Type': 'application/json',
};

let upstreamHandler = async (url, init) => {
    const u = new URL(url);
    const count = Number(u.searchParams.get('count') || 20);
    return new Response(
        JSON.stringify({ meta: { count }, questions: Array.from({ length: count }, (_, i) => ({ id: i })) }),
        { status: 200, headers: { 'Content-Type': 'application/json' } }
    );
};

let yocoCheckoutHandler = null;
let identityToolkitHandler = null;
let resendEmailHandler = null;
let firestoreMockDocs = new Map();

const originalFetch = globalThis.fetch;
globalThis.fetch = async (resource, init = {}) => {
    const urlStr = typeof resource === 'string' ? resource : resource.url;
    if (urlStr.startsWith('https://mock-upstream.internal')) {
        return upstreamHandler(urlStr, init);
    }
    if (urlStr.startsWith('https://identitytoolkit.googleapis.com/v1/projects/')) {
        if (identityToolkitHandler) return identityToolkitHandler(urlStr, init);
        const body = JSON.parse(init.body || '{}');
        const mode = body.requestType === 'PASSWORD_RESET' ? 'resetPassword' : 'verifyEmail';
        return new Response(
            JSON.stringify({
                oobLink: `https://dtech-api-5415b.firebaseapp.com/__/auth/action?mode=${mode}&oobCode=mock_oob_${mode}_123&continueUrl=${encodeURIComponent(body.continueUrl || '')}&lang=en`,
            }),
            { status: 200, headers: { 'Content-Type': 'application/json' } }
        );
    }
    if (urlStr === 'https://api.resend.com/emails') {
        if (resendEmailHandler) return resendEmailHandler(urlStr, init);
        return new Response(JSON.stringify({ id: `re_mock_${crypto.randomUUID().slice(0, 8)}` }), {
            status: 200,
            headers: { 'Content-Type': 'application/json' },
        });
    }
    if (urlStr.startsWith('https://payments.yoco.com/api/checkouts')) {
        if (yocoCheckoutHandler) return yocoCheckoutHandler(urlStr, init);
        const body = JSON.parse(init.body || '{}');
        const id = `chk_mock_${crypto.randomUUID().slice(0, 8)}`;
        return new Response(
            JSON.stringify({ id, redirectUrl: `https://c.yoco.com/checkout/${id}`, amount: body.amount }),
            { status: 200, headers: { 'Content-Type': 'application/json' } }
        );
    }
    if (urlStr === 'https://oauth2.googleapis.com/token') {
        return new Response(
            JSON.stringify({ access_token: 'mock_google_access_token', expires_in: 3600 }),
            { status: 200, headers: { 'Content-Type': 'application/json' } }
        );
    }
    if (urlStr.startsWith('https://firestore.googleapis.com/v1/')) {
        const u = new URL(urlStr);
        const docPath = u.pathname.split('/documents/')[1] || '';
        const method = String(init.method || 'GET').toUpperCase();
        if (method === 'PATCH') {
            const parsed = JSON.parse(init.body || '{}');
            const prev = firestoreMockDocs.get(docPath) || {};
            firestoreMockDocs.set(docPath, { ...prev, ...(parsed.fields || {}) });
            return new Response(
                JSON.stringify({ name: `projects/dtech-api-5415b/databases/(default)/documents/${docPath}`, fields: firestoreMockDocs.get(docPath) }),
                { status: 200, headers: { 'Content-Type': 'application/json' } }
            );
        }
        if (method === 'GET') {
            if (docPath.endsWith('/payments')) {
                const prefix = `${docPath}/`;
                const documents = [];
                for (const [k, fields] of firestoreMockDocs.entries()) {
                    if (k.startsWith(prefix)) {
                        documents.push({ name: `projects/dtech-api-5415b/databases/(default)/documents/${k}`, fields });
                    }
                }
                return new Response(JSON.stringify({ documents }), { status: 200, headers: { 'Content-Type': 'application/json' } });
            }
            const fields = firestoreMockDocs.get(docPath);
            if (!fields) return new Response(JSON.stringify({ error: { code: 404 } }), { status: 404 });
            return new Response(JSON.stringify({ name: docPath, fields }), { status: 200, headers: { 'Content-Type': 'application/json' } });
        }
    }
    return originalFetch(resource, init);
};

async function callWorker(env, path, { method = 'GET', headers = {}, body = null } = {}) {
    const req = new Request(`https://qapi.dtech-services.co.za${path}`, {
        method,
        headers,
        body: body ? (typeof body === 'string' ? body : JSON.stringify(body)) : undefined,
    });
    const ctx = { waitUntil: () => {} };
    const resp = await worker.fetch(req, env, ctx);
    const text = await resp.text();
    let json = null;
    try { json = JSON.parse(text); } catch (_) {}
    return { status: resp.status, headers: resp.headers, json, text };
}

function sha256Hex(v) {
    return crypto.createHash('sha256').update(String(v)).digest('hex');
}

const env = createMockEnv();
console.log(`Using SQL backend: ${DatabaseSync ? 'node:sqlite' : 'FallbackSqlEngine'}`);

// Check static pricing exports
assert.ok(PURCHASABLE_PLANS.includes('indie_term'));
assert.ok(PURCHASABLE_PLANS.includes('school_term'));
assert.equal(PLAN_TIERS.free.billing_mode, 'weekly');
assert.equal(PLAN_TIERS.free.period_quota, 100);
assert.equal(PLAN_TIERS.free.max_count, 20);
assert.equal(PLAN_TIERS.free.rpm, 8);
assert.equal(PLAN_TIERS.weekly.billing_mode, 'weekly');
assert.equal(PLAN_TIERS.weekly.period_quota, 3000);
assert.equal(PLAN_TIERS.weekly.max_count, 50);
assert.equal(PLAN_TIERS.weekly.rpm, 30);
assert.equal(PLAN_TIERS.weekly.price_zar, 49);
assert.equal(PLAN_TIERS.indie.period_quota, 25000);
assert.equal(PLAN_TIERS.indie.max_count, 100);
assert.equal(PLAN_TIERS.indie.price_zar, 149);
assert.equal(PLAN_TIERS.indie_term.duration_days, 90);
assert.equal(PLAN_TIERS.indie_term.price_zar, 399);
assert.equal(PLAN_TIERS.school.max_count, 150);
assert.equal(PLAN_TIERS.school.rpm, 120);
assert.equal(PLAN_TIERS.school_term.duration_days, 90);
assert.equal(PLAN_TIERS.school_term.price_zar, 2199);
assert.equal(PLAN_TIERS.enterprise.max_count, 250);
assert.equal(PLAN_TIERS.enterprise.rpm, 300);
assert.equal(PLAN_TIERS.unlimited.max_count, 1000);
assert.equal(PLAN_TIERS.credits.billing_mode, 'credits');
assert.equal(PLAN_TIERS.payg.billing_mode, 'payg');
assert.equal(CREDIT_PACKS.micro.credits, 2000);
assert.equal(CREDIT_PACKS.micro.price_zar, 39);
assert.equal(CREDIT_PACKS.starter.credits, 5000);
assert.equal(CREDIT_PACKS.starter.price_zar, 79);
assert.equal(PAYG_PRICING.tier1_rate_zar, 0.025);
assert.match(getIsoWeekKey(new Date('2026-12-04T12:00:00Z')), /^\d{4}-W\d{2}$/);
assert.equal(calculatePaygCost(10000).estimated_zar, 250);
assert.equal(calculatePaygCost(60000).estimated_zar, 1400); // 50k*0.025 + 10k*0.015 = 1250 + 150

// 1. Legacy KV key backwards-compatibility (no billing_mode / custom_quota / credits_mirror)
{
    const legacyKey = 'dtech_live_0000000000000000000000000000legacy';
    const legacyHash = sha256Hex(legacyKey);
    await env.API_KEYS_KV.put(`key:${legacyHash}`, JSON.stringify({
        key_hash: legacyHash,
        key_prefix: 'dtech_live_0000...',
        owner_name: 'Legacy School',
        plan: 'free',
        custom_monthly_quota: 15,
        active: true,
        created_at: '2026-11-01T00:00:00Z',
    }));

    const r1 = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=10', {
        headers: { 'X-API-Key': legacyKey },
    });
    assert.equal(r1.status, 200);
    assert.equal(r1.headers.get('X-Plan'), 'free');
    assert.equal(r1.headers.get('X-Billing-Mode'), 'weekly');
    assert.equal(r1.headers.get('X-Quota-Used'), '10');
    assert.equal(r1.headers.get('X-Quota-Remaining'), '5');

    const r2 = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=10', {
        headers: { 'X-API-Key': legacyKey },
    });
    assert.equal(r2.status, 429);
    assert.equal(r2.json.error_code, 'quota_exceeded');
    console.log('[PASS] 1. Legacy KV key compatibility');
}

// 2. Monthly subscription: normal consume, partial count reconcile, upstream 500 & 504 full refund
{
    const created = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Monthly App', plan: 'indie', custom_quota: 50 },
    });
    assert.equal(created.status, 201);
    const key = created.json.api_key;

    // Normal 20
    let r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=20', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 200);
    assert.equal(r.headers.get('X-Quota-Used'), '20');
    assert.equal(r.headers.get('X-Quota-Remaining'), '30');

    // Partial return: requested 20, upstream returns 12
    upstreamHandler = async () => new Response(JSON.stringify({ meta: { count: 12 }, questions: [] }), { status: 200 });
    r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=20', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 200);
    assert.equal(r.headers.get('X-Quota-Used'), '32');
    assert.equal(r.headers.get('X-Quota-Remaining'), '18');

    // Upstream 500 -> full refund
    upstreamHandler = async () => new Response(JSON.stringify({ detail: 'boom' }), { status: 500 });
    r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=10', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 500);

    // Upstream 504 timeout -> full refund
    upstreamHandler = async () => {
        const err = new Error('Aborted');
        err.name = 'AbortError';
        throw err;
    };
    r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=10', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 504);
    assert.equal(r.json.error_code, 'gateway_timeout');

    // Check /v1/usage still 32 used / 18 remaining
    const u = await callWorker(env, '/v1/usage', { headers: { 'X-API-Key': key } });
    assert.equal(u.status, 200);
    assert.equal(u.json.used, 32);
    assert.equal(u.json.remaining, 18);

    // Restore default upstream handler
    upstreamHandler = async (url) => {
        const count = Number(new URL(url).searchParams.get('count') || 20);
        return new Response(JSON.stringify({ meta: { count }, questions: [] }), { status: 200 });
    };
    console.log('[PASS] 2. Monthly consume, partial reconcile, 500/504 full refund');
}

// 3. Monthly subscription with credit wallet overage rollover & split refund
{
    const created = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Overage School', plan: 'indie', custom_quota: 10, initial_credits: 25, allow_credit_overage: true },
    });
    assert.equal(created.status, 201);
    const key = created.json.api_key;
    assert.equal(created.json.credits_balance, 25);

    // Request 18: uses 10 monthly quota + 8 credits
    let r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=18', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 200);
    assert.equal(r.headers.get('X-Quota-Used'), '10');
    assert.equal(r.headers.get('X-Quota-Remaining'), '0');
    assert.equal(r.headers.get('X-Credits-Charged'), '8');
    assert.equal(r.headers.get('X-Credits-Balance'), '17');

    // Next request 10 with partial return of 4: reserves 0 quota + 10 credits, refunds 6 credits on shortfall
    upstreamHandler = async () => new Response(JSON.stringify({ meta: { count: 4 }, questions: [] }), { status: 200 });
    r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=10', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 200);
    assert.equal(r.headers.get('X-Credits-Charged'), '4');
    assert.equal(r.headers.get('X-Credits-Balance'), '13');

    // Request 10 on upstream failure -> full credit refund back to 13
    upstreamHandler = async () => new Response('err', { status: 502 });
    r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=10', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 502);

    const u = await callWorker(env, '/v1/usage', { headers: { 'X-API-Key': key } });
    assert.equal(u.json.credits_balance, 13);
    assert.equal(u.json.credits_lifetime_used, 12);

    upstreamHandler = async (url) => {
        const count = Number(new URL(url).searchParams.get('count') || 20);
        return new Response(JSON.stringify({ meta: { count }, questions: [] }), { status: 200 });
    };
    console.log('[PASS] 3. Monthly credit overage rollover & split refund');
}

// 4. Weekly pass (ISO week YYYY-Www)
{
    const created = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Bootcamp Week', plan: 'weekly' },
    });
    assert.equal(created.status, 201);
    const key = created.json.api_key;
    assert.equal(created.json.billing_mode, 'weekly');
    assert.equal(created.json.period_quota, 3000);
    assert.equal(created.json.max_count_per_request, 50);

    const expectedWeek = getIsoWeekKey();
    const r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=50', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 200);
    assert.equal(r.headers.get('X-Billing-Mode'), 'weekly');
    assert.equal(r.headers.get('X-Quota-Period'), expectedWeek);
    assert.equal(r.headers.get('X-Quota-Limit'), '3000');
    assert.equal(r.headers.get('X-Quota-Remaining'), '2950');

    // Test limit enforcement by updating custom_quota to 70 and requesting 30
    await callWorker(env, '/v1/admin/keys/update', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { key_hash: created.json.key_hash, custom_quota: 70 },
    });
    const blocked = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=30', { headers: { 'X-API-Key': key } });
    assert.equal(blocked.status, 429);
    assert.equal(blocked.json.error_code, 'quota_exceeded');
    assert.equal(blocked.json.period, expectedWeek);
    console.log('[PASS] 4. Weekly pass (YYYY-Www) enforcement');
}

// 5. Prepaid credits plan + insufficient_credits + pack top-up + custom delta
{
    const created = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Credits NGO', plan: 'credits', initial_credits: 15 },
    });
    assert.equal(created.status, 201);
    const key = created.json.api_key;
    const keyHash = created.json.key_hash;

    let r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=10', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 200);
    assert.equal(r.headers.get('X-Billing-Mode'), 'credits');
    assert.equal(r.headers.get('X-Quota-Period'), 'credits');
    assert.equal(r.headers.get('X-Credits-Charged'), '10');
    assert.equal(r.headers.get('X-Credits-Balance'), '5');
    assert.equal(r.headers.get('X-Quota-Remaining'), '5');

    // Request 10 with only 5 left -> 429 insufficient_credits
    r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=10', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 429);
    assert.equal(r.json.error_code, 'insufficient_credits');

    // Top-up via starter pack (+5000 -> 5005)
    let topup = await callWorker(env, '/v1/admin/keys/credits', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { key_hash: keyHash, pack: 'starter', note: 'EFT #991' },
    });
    assert.equal(topup.status, 200);
    assert.equal(topup.json.credits_balance, 5005);

    // Custom delta (+45 -> 5050)
    topup = await callWorker(env, '/v1/admin/keys/credits', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { key_hash: keyHash, delta: 45, mode: 'add' },
    });
    assert.equal(topup.status, 200);
    assert.equal(topup.json.credits_balance, 5050);

    // Upstream failure refunds all 20 credits
    upstreamHandler = async () => new Response('fail', { status: 503 });
    r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=20', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 503);
    const usage = await callWorker(env, '/v1/usage', { headers: { 'X-API-Key': key } });
    assert.equal(usage.json.credits_balance, 5050);

    upstreamHandler = async (url) => {
        const count = Number(new URL(url).searchParams.get('count') || 20);
        return new Response(JSON.stringify({ meta: { count }, questions: [] }), { status: 200 });
    };
    console.log('[PASS] 5. Prepaid credits, pack top-up & refunds');
}

// 6. Pay-As-You-Go (PAYG) metering, tiered cost & safety cap
{
    const created = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'PAYG Partner', plan: 'payg' },
    });
    assert.equal(created.status, 201);
    const key = created.json.api_key;
    const keyHash = created.json.key_hash;

    const r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=100', { headers: { 'X-API-Key': key } });
    assert.equal(r.status, 200);
    assert.equal(r.headers.get('X-Billing-Mode'), 'payg');
    assert.equal(r.headers.get('X-Quota-Limit'), '-1');
    assert.equal(r.headers.get('X-Quota-Used'), '100');
    assert.equal(r.headers.get('X-Quota-Remaining'), '-1');

    const usage = await callWorker(env, '/v1/usage', { headers: { 'X-API-Key': key } });
    assert.equal(usage.json.billing_mode, 'payg');
    assert.equal(usage.json.payg.estimated_zar, 2.5); // 100 * 0.025 = R2.50

    // Set safety cap = 120 and try requesting 30 -> 429 payg_cap_exceeded
    await callWorker(env, '/v1/admin/keys/update', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { key_hash: keyHash, custom_quota: 120 },
    });
    const blocked = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=30', { headers: { 'X-API-Key': key } });
    assert.equal(blocked.status, 429);
    assert.equal(blocked.json.error_code, 'payg_cap_exceeded');
    console.log('[PASS] 6. PAYG metering, cost math & safety cap');
}

// 7. Admin reset_usage preserves credits, DELETE wipes both usage & credits
{
    const created = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Reset Check', plan: 'indie', initial_credits: 500 },
    });
    const key = created.json.api_key;
    const keyHash = created.json.key_hash;

    await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=25', { headers: { 'X-API-Key': key } });
    const resetResp = await callWorker(env, '/v1/admin/keys/update', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { key_hash: keyHash, reset_usage: true },
    });
    assert.equal(resetResp.status, 200);
    assert.equal(resetResp.json.used, 0);
    assert.equal(resetResp.json.credits_balance, 500); // Preserved!

    // Delete key -> wipes DO usage + credits
    const delResp = await callWorker(env, `/v1/admin/keys?key_hash=${encodeURIComponent(keyHash)}`, {
        method: 'DELETE',
        headers: ADMIN_HDRS,
    });
    assert.equal(delResp.status, 200);
    assert.equal(delResp.json.deleted, true);

    const doState = await (await env.RATE_LIMITER.get(`key:${keyHash}`).fetch('https://do/usage?period_key=2026-12')).json();
    assert.equal(doState.credits_balance, 0);
    assert.equal(doState.used, 0);
    console.log('[PASS] 7. Admin reset preserves credits; DELETE wipes all state');
}

// 8. Free Sandbox 48h auto-expiry, KV expirationTtl purge, and safe upgrade to paid
{
    assert.equal(PLAN_TIERS.free.ttl_days, 2);
    const created = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Free Sandbox Trial', plan: 'free' },
    });
    assert.equal(created.status, 201);
    assert.equal(created.json.auto_expires, true);
    assert.ok(created.json.expires_at);
    const expDeltaMs = Date.parse(created.json.expires_at) - Date.now();
    assert.ok(expDeltaMs > 47 * 3600 * 1000 && expDeltaMs <= 48 * 3600 * 1000 + 5000);

    const kvMetaFree = env.API_KEYS_KV.meta.get(`key:${created.json.key_hash}`);
    assert.ok(kvMetaFree && kvMetaFree.expirationTtl >= 172700 && kvMetaFree.expirationTtl <= 172800);

    // Upgrade from free -> indie: clears auto-expiry and removes KV expirationTtl
    const upgraded = await callWorker(env, '/v1/admin/keys/update', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { key_hash: created.json.key_hash, plan: 'indie' },
    });
    assert.equal(upgraded.status, 200);
    assert.equal(upgraded.json.plan, 'indie');
    assert.equal(upgraded.json.expires_at, null);
    assert.equal(upgraded.json.auto_expires, false);
    const kvMetaPaid = env.API_KEYS_KV.meta.get(`key:${created.json.key_hash}`);
    assert.equal(kvMetaPaid.expirationTtl, undefined);

    // Expired free key is rejected with 403 key_expired
    const expiredFree = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Expired Trial', plan: 'free', expires_at: '2020-01-01T00:00:00Z' },
    });
    assert.equal(expiredFree.status, 201);
    const expReq = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=5', {
        headers: { 'X-API-Key': expiredFree.json.api_key },
    });
    assert.equal(expReq.status, 403);
    assert.equal(expReq.json.error_code, 'key_expired');
    console.log('[PASS] 8. Free key 48h auto-expiry, KV TTL, safe upgrade & 403 expiration');
}

// 9. Account IDs (DT-XXXXXX) & Encrypted Burn-After-Reading Claim Links (with & without PIN)
{
    const created = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Claim Buyer', plan: 'indie' },
    });
    assert.equal(created.status, 201);
    assert.match(created.json.account_id, /^DT-[2-9A-HJ-NP-Z]{6}$/);
    assert.ok(created.json.claim_url && created.json.claim_url.includes('?t='));
    assert.equal(created.json.claim_pin, null);

    const token = new URL(created.json.claim_url).searchParams.get('t');
    const claimHash = sha256Hex(token);
    const kvRaw = await env.API_KEYS_KV.get(`claim:${claimHash}`);
    assert.ok(kvRaw);
    assert.equal(kvRaw.includes(created.json.api_key), false); // never plaintext in KV!
    assert.equal(env.API_KEYS_KV.meta.get(`claim:${claimHash}`).expirationTtl, 172800);

    // /v1/claim/info previews without burning
    const info1 = await callWorker(env, '/v1/claim/info', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: { token },
    });
    assert.equal(info1.status, 200);
    assert.equal(info1.json.account_id, created.json.account_id);
    assert.equal(info1.json.api_key, undefined);
    assert.equal(info1.json.requires_pin, false);

    // /v1/claim decrypts and burns
    const claim1 = await callWorker(env, '/v1/claim', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: { token },
    });
    assert.equal(claim1.status, 200);
    assert.equal(claim1.json.api_key, created.json.api_key);
    assert.equal(claim1.json.account_id, created.json.account_id);

    // Second claim attempt fails cleanly (404)
    const claim2 = await callWorker(env, '/v1/claim', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: { token },
    });
    assert.equal(claim2.status, 404);
    assert.equal(claim2.json.error_code, 'claim_not_found_or_used');

    // /v1/usage exposes account_id
    const usage = await callWorker(env, '/v1/usage', { headers: { 'X-API-Key': claim1.json.api_key } });
    assert.equal(usage.status, 200);
    assert.equal(usage.json.account_id, created.json.account_id);

    // PIN-protected claim link: wrong PIN fails 403, correct PIN succeeds
    const pinCreated = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'PIN Buyer', plan: 'school', require_claim_pin: true },
    });
    assert.match(pinCreated.json.claim_pin, /^\d{6}$/);
    const pinToken = new URL(pinCreated.json.claim_url).searchParams.get('t');

    const badPin = await callWorker(env, '/v1/claim', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: { token: pinToken, pin: '000000' === pinCreated.json.claim_pin ? '111111' : '000000' },
    });
    assert.equal(badPin.status, 403);
    assert.equal(badPin.json.error_code, 'invalid_claim_pin');

    const okPin = await callWorker(env, '/v1/claim', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: { token: pinToken, pin: pinCreated.json.claim_pin },
    });
    assert.equal(okPin.status, 200);
    assert.equal(okPin.json.api_key, pinCreated.json.api_key);

    // 5 wrong PIN attempts lock & destroy claim link
    const lockCreated = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Brute Check', plan: 'indie', require_claim_pin: true },
    });
    const lockTok = new URL(lockCreated.json.claim_url).searchParams.get('t');
    const wrongPin = lockCreated.json.claim_pin === '999999' ? '888888' : '999999';
    for (let i = 0; i < 4; i++) {
        const res = await callWorker(env, '/v1/claim', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: { token: lockTok, pin: wrongPin },
        });
        assert.equal(res.status, 403);
        assert.equal(res.json.error_code, 'invalid_claim_pin');
    }
    const lockedRes = await callWorker(env, '/v1/claim', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: { token: lockTok, pin: wrongPin },
    });
    assert.equal(lockedRes.status, 403);
    assert.equal(lockedRes.json.error_code, 'claim_locked');

    // Even valid PIN now fails 404 (link destroyed)
    const afterLock = await callWorker(env, '/v1/claim', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: { token: lockTok, pin: lockCreated.json.claim_pin },
    });
    assert.equal(afterLock.status, 404);
    console.log('[PASS] 9. Account IDs, AES-GCM claim links, single-use burn & PIN lockout');
}

// 10. Strict Origin-locked Instant Live Demo (/v1/demo & /v1/demo/catalog)
{
    const portalOrigin = 'https://quiz-api.dtech-services.co.za';

    // Missing Origin -> 403 demo_origin_required
    let r = await callWorker(env, '/v1/demo?grade=12&subject=mathematics&count=3');
    assert.equal(r.status, 403);
    assert.equal(r.json.error_code, 'demo_origin_required');

    // Foreign Origin -> 403 forbidden_origin
    r = await callWorker(env, '/v1/demo?grade=12&subject=mathematics&count=3', {
        headers: { Origin: 'https://evil.example' },
    });
    assert.equal(r.status, 403);
    assert.equal(r.json.error_code, 'forbidden_origin');

    // Valid Origin -> /v1/demo/catalog succeeds (costs 0 question quota)
    upstreamHandler = async (url) => {
        if (url.includes('/v1/catalog')) {
            return new Response(JSON.stringify({ total_topics: 108, grades: { '12': { label: 'Grade 12', subjects: {} } } }), { status: 200 });
        }
        const count = Number(new URL(url).searchParams.get('count') || 3);
        return new Response(JSON.stringify({ meta: { count }, questions: Array.from({ length: count }, (_, i) => ({ id: i })) }), { status: 200 });
    };

    const ip1 = { Origin: portalOrigin, 'CF-Connecting-IP': '198.51.100.1' };
    r = await callWorker(env, '/v1/demo/catalog', { headers: ip1 });
    assert.equal(r.status, 200);
    assert.equal(r.json.total_topics, 108);

    // Count > 5 -> 400 demo_count_limit_exceeded
    r = await callWorker(env, '/v1/demo?grade=12&subject=mathematics&count=10', { headers: ip1 });
    assert.equal(r.status, 400);
    assert.equal(r.json.error_code, 'demo_count_limit_exceeded');

    // Valid demo call (count=3) -> 200, X-Plan=demo, X-Quota-Limit=30, X-Quota-Remaining=27
    r = await callWorker(env, '/v1/demo?grade=12&subject=mathematics&topic=calculus&count=3&diagrams=svg', { headers: ip1 });
    assert.equal(r.status, 200);
    assert.equal(r.headers.get('X-Plan'), 'demo');
    assert.equal(r.headers.get('X-Billing-Mode'), 'demo');
    assert.equal(r.headers.get('X-Quota-Limit'), '30');
    assert.equal(r.headers.get('X-Quota-Used'), '3');
    assert.equal(r.headers.get('X-Quota-Remaining'), '27');

    // Upstream 500 refunds daily demo quota cleanly
    upstreamHandler = async () => new Response('fail', { status: 500 });
    r = await callWorker(env, '/v1/demo?grade=12&subject=mathematics&count=4', { headers: ip1 });
    assert.equal(r.status, 500);

    let lastDemoUpstreamQs = null;
    upstreamHandler = async (url) => {
        const u = new URL(url);
        lastDemoUpstreamQs = u.searchParams;
        const count = Number(u.searchParams.get('count') || 3);
        return new Response(JSON.stringify({ meta: { count }, questions: [] }), { status: 200 });
    };
    r = await callWorker(env, '/v1/demo?grade=12&subject=mathematics&count=2', { headers: ip1 });
    assert.equal(r.status, 200);
    assert.equal(lastDemoUpstreamQs.get('diagrams'), 'none');
    assert.equal(r.headers.get('X-Quota-Used'), '5'); // 3 + 2 (failed 4 was refunded!)

    // RPM burst limit (5 calls/min) on distinct IP
    const ip2 = { Origin: portalOrigin, 'CF-Connecting-IP': '198.51.100.2' };
    for (let i = 0; i < 5; i++) {
        const okRes = await callWorker(env, '/v1/demo?grade=12&subject=mathematics&count=1', { headers: ip2 });
        assert.equal(okRes.status, 200);
    }
    const burstBlocked = await callWorker(env, '/v1/demo?grade=12&subject=mathematics&count=1', { headers: ip2 });
    assert.equal(burstBlocked.status, 429);
    assert.equal(burstBlocked.json.error_code, 'rate_limited');

    // Daily 30 Qs/day limit -> 429 demo_quota_exceeded
    const ip3Str = '198.51.100.3';
    const ip3Hash = sha256Hex(ip3Str);
    const todayKey = new Date().toISOString().slice(0, 10);
    await env.RATE_LIMITER.get(`demo_ip:${ip3Hash}`).fetch('https://do/consume', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            minute_key: '199901010000',
            rpm: 5,
            billing_mode: 'monthly',
            period_key: todayKey,
            period_quota: 30,
            requested_count: 28,
            allow_credit_overage: false,
        }),
    });
    const dailyBlocked = await callWorker(env, '/v1/demo?grade=12&subject=mathematics&count=5', {
        headers: { Origin: portalOrigin, 'CF-Connecting-IP': ip3Str },
    });
    assert.equal(dailyBlocked.status, 429);
    assert.equal(dailyBlocked.json.error_code, 'demo_quota_exceeded');
    console.log('[PASS] 10. Strict Origin-locked /v1/demo, RPM & 30/day quota');
}

// 11. Zero KV usage: writes during /v1/questions (Cloudflare Free Tier protection)
{
    const created = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'KV Write Check', plan: 'indie' },
    });
    const key = created.json.api_key;
    const kvListBefore = await env.API_KEYS_KV.list({ prefix: 'usage:' });
    assert.equal(kvListBefore.keys.length, 0);

    const r = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=15', {
        headers: { 'X-API-Key': key },
    });
    assert.equal(r.status, 200);
    assert.equal(r.headers.get('X-Quota-Used'), '15');

    const kvListAfter = await env.API_KEYS_KV.list({ prefix: 'usage:' });
    assert.equal(kvListAfter.keys.length, 0);
    console.log('[PASS] 11. Zero KV usage: writes on hot API path');
}

// Helper: RSA-2048 keypair + signed Firebase JWT + Yoco HMAC signer
function signFirebaseJwt(privateKey, kid, overrides = {}) {
    const nowSec = Math.floor(Date.now() / 1000);
    const b64u = (obj) => Buffer.from(JSON.stringify(obj)).toString('base64url');
    const hdr = b64u({ alg: 'RS256', kid, typ: 'JWT' });
    const pay = b64u({
        aud: 'dtech-api-5415b',
        iss: 'https://securetoken.google.com/dtech-api-5415b',
        sub: 'firebase_uid_alice_01',
        email: 'alice@school.co.za',
        name: 'Alice Dev',
        email_verified: true,
        iat: nowSec - 60,
        auth_time: nowSec - 60,
        exp: nowSec + 3600,
        ...overrides,
    });
    const unsigned = `${hdr}.${pay}`;
    const sig = crypto.sign('RSA-SHA256', Buffer.from(unsigned), privateKey).toString('base64url');
    return `${unsigned}.${sig}`;
}

function signYocoHeaders(rawBody, secret, id = 'msg_test_1', ts = Math.floor(Date.now() / 1000)) {
    const rawSecret = Buffer.from(secret.replace(/^whsec_/, ''), 'base64');
    const sigB64 = crypto.createHmac('sha256', rawSecret).update(`${id}.${ts}.${rawBody}`).digest('base64');
    return {
        'Content-Type': 'application/json',
        'webhook-id': id,
        'webhook-timestamp': String(ts),
        'webhook-signature': `v1,${sigB64}`,
    };
}

// 12. Firebase RS256 JWT Verification & Self-Serve /v1/me/* (Create + Rotate)
const { publicKey: rsaPub, privateKey: rsaPriv } = crypto.generateKeyPairSync('rsa', { modulusLength: 2048 });
const pubJwk = { ...rsaPub.export({ format: 'jwk' }), kid: 'test-kid-1', alg: 'RS256', use: 'sig' };
const { privateKey: svcPriv } = crypto.generateKeyPairSync('rsa', { modulusLength: 2048 });
const svcPkcs8Pem = svcPriv.export({ type: 'pkcs8', format: 'pem' });
const YOCO_WHSEC = `whsec_${Buffer.from('super-secret-yoco-webhook-key-32b').toString('base64')}`;

env.__TEST_FIREBASE_JWKS = [pubJwk];
env.FIREBASE_PROJECT_ID = 'dtech-api-5415b';
env.FIREBASE_CLIENT_EMAIL = 'firebase-adminsdk@dtech-api-5415b.iam.gserviceaccount.com';
env.FIREBASE_PRIVATE_KEY = svcPkcs8Pem.replace(/\n/g, '\\n'); // Also tests literal \n normalization!
env.YOCO_SECRET_KEY = 'sk_test_yoco_secret_123';
env.YOCO_WEBHOOK_SECRET = YOCO_WHSEC;

{
    const validJwt = signFirebaseJwt(rsaPriv, 'test-kid-1');
    const expJwt = signFirebaseJwt(rsaPriv, 'test-kid-1', { exp: Math.floor(Date.now() / 1000) - 10 });
    const badAudJwt = signFirebaseJwt(rsaPriv, 'test-kid-1', { aud: 'other-project' });
    const tamperedJwt = `${validJwt.slice(0, -4)}AAAA`;

    assert.equal((await verifyFirebaseIdToken(validJwt, env)).ok, true);
    assert.equal((await verifyFirebaseIdToken(expJwt, env)).ok, false);
    assert.equal((await verifyFirebaseIdToken(badAudJwt, env)).ok, false);
    assert.equal((await verifyFirebaseIdToken(tamperedJwt, env)).ok, false);

    // /v1/pricing is public
    const pricingResp = await callWorker(env, '/v1/pricing');
    assert.equal(pricingResp.status, 200);
    assert.equal(pricingResp.json.plans.indie.price_zar, 149);
    assert.equal(pricingResp.json.plans.indie_term.price_zar, 399);
    assert.equal(pricingResp.json.plans.free.period_quota, 100);
    assert.equal(pricingResp.json.plans.free.max_count, 20);
    assert.equal(pricingResp.json.credit_packs.micro.price_zar, 39);
    assert.equal(pricingResp.json.payg_wallet_packs, undefined);

    // Before key creation -> provisioned: false
    const ovBefore = await callWorker(env, '/v1/me/overview', {
        headers: { Authorization: `Bearer ${validJwt}`, Origin: 'https://quiz-api.dtech-services.co.za' },
    });
    assert.equal(ovBefore.status, 200);
    assert.equal(ovBefore.json.provisioned, false);

    // Unverified email cannot generate a free API key -> 403 email_not_verified
    const unverifiedJwt = signFirebaseJwt(rsaPriv, 'test-kid-1', {
        sub: 'firebase_uid_unverified',
        email: 'unverified@school.co.za',
        email_verified: false,
    });
    const unverifiedResp = await callWorker(env, '/v1/me/keys/create', {
        method: 'POST',
        headers: { Authorization: `Bearer ${unverifiedJwt}`, 'Content-Type': 'application/json' },
        body: { owner_name: 'Unverified User' },
    });
    assert.equal(unverifiedResp.status, 403);
    assert.equal(unverifiedResp.json.error_code, 'email_not_verified');

    // Create free account key (100/wk, 20/req, 8 RPM, permanent — no KV TTL!)
    const created = await callWorker(env, '/v1/me/keys/create', {
        method: 'POST',
        headers: { Authorization: `Bearer ${validJwt}`, 'Content-Type': 'application/json' },
        body: { owner_name: 'Alice Study App' },
    });
    assert.equal(created.status, 201);
    assert.equal(created.json.plan, 'free');
    assert.equal(created.json.billing_mode, 'weekly');
    assert.equal(created.json.period_quota, 100);
    assert.equal(created.json.max_count_per_request, 20);
    assert.equal(created.json.rate_limit_per_min, 8);
    const aliceAccountId = created.json.account_id;
    const key1 = created.json.api_key;
    const key1Hash = sha256Hex(key1);
    assert.equal(env.API_KEYS_KV.meta.get(`key:${key1Hash}`).expirationTtl, undefined);

    // Duplicate create rejected 409
    const dupCreate = await callWorker(env, '/v1/me/keys/create', {
        method: 'POST',
        headers: { Authorization: `Bearer ${validJwt}`, 'Content-Type': 'application/json' },
        body: {},
    });
    assert.equal(dupCreate.status, 409);

    // Consume 15 questions on key1
    const qRes = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=15', {
        headers: { 'X-API-Key': key1 },
    });
    assert.equal(qRes.status, 200);
    assert.equal(qRes.headers.get('X-Quota-Remaining'), '85');

    // Hardened Rotate Security Gates:
    // 1) Unverified email blocked (403 email_not_verified)
    const aliceUnverifiedJwt = signFirebaseJwt(rsaPriv, 'test-kid-1', { email_verified: false });
    const rotUnverified = await callWorker(env, '/v1/me/keys/rotate', {
        method: 'POST',
        headers: { Authorization: `Bearer ${aliceUnverifiedJwt}`, 'Content-Type': 'application/json' },
        body: { confirm_revoke: true, confirm_account_id: aliceAccountId },
    });
    assert.equal(rotUnverified.status, 403);
    assert.equal(rotUnverified.json.error_code, 'email_not_verified');

    // 2) Stale auth_time (>5m old) blocked (403 recent_auth_required)
    const staleAuthJwt = signFirebaseJwt(rsaPriv, 'test-kid-1', {
        auth_time: Math.floor(Date.now() / 1000) - 600,
    });
    const rotStale = await callWorker(env, '/v1/me/keys/rotate', {
        method: 'POST',
        headers: { Authorization: `Bearer ${staleAuthJwt}`, 'Content-Type': 'application/json' },
        body: { confirm_revoke: true, confirm_account_id: aliceAccountId },
    });
    assert.equal(rotStale.status, 403);
    assert.equal(rotStale.json.error_code, 'recent_auth_required');

    // 3) Missing or mismatched explicit confirmation blocked (400 rotation_confirmation_required)
    const rotNoConf = await callWorker(env, '/v1/me/keys/rotate', {
        method: 'POST',
        headers: { Authorization: `Bearer ${validJwt}`, 'Content-Type': 'application/json' },
        body: {},
    });
    assert.equal(rotNoConf.status, 400);
    assert.equal(rotNoConf.json.error_code, 'rotation_confirmation_required');

    const rotWrongRef = await callWorker(env, '/v1/me/keys/rotate', {
        method: 'POST',
        headers: { Authorization: `Bearer ${validJwt}`, 'Content-Type': 'application/json' },
        body: { confirm_revoke: true, confirm_account_id: 'DT-WRONG1' },
    });
    assert.equal(rotWrongRef.status, 400);
    assert.equal(rotWrongRef.json.error_code, 'rotation_confirmation_required');

    // 4) Valid fresh auth + exact Account Ref confirmation -> rotates & revokes key1
    const rot = await callWorker(env, '/v1/me/keys/rotate', {
        method: 'POST',
        headers: { Authorization: `Bearer ${validJwt}`, 'Content-Type': 'application/json' },
        body: { confirm_revoke: true, confirm_account_id: aliceAccountId },
    });
    assert.equal(rot.status, 200);
    assert.equal(rot.json.migrated_used, 15);
    const key2 = rot.json.api_key;
    assert.notEqual(key2, key1);

    // 5) Immediate second rotation blocked by 60s cooldown (429 rotation_cooldown)
    const rotCooldown = await callWorker(env, '/v1/me/keys/rotate', {
        method: 'POST',
        headers: { Authorization: `Bearer ${validJwt}`, 'Content-Type': 'application/json' },
        body: { confirm_revoke: true, confirm_account_id: aliceAccountId },
    });
    assert.equal(rotCooldown.status, 429);
    assert.equal(rotCooldown.json.error_code, 'rotation_cooldown');

    const oldKeyReq = await callWorker(env, '/v1/usage', { headers: { 'X-API-Key': key1 } });
    assert.equal(oldKeyReq.status, 401);

    const newKeyUsage = await callWorker(env, '/v1/usage', { headers: { 'X-API-Key': key2 } });
    assert.equal(newKeyUsage.status, 200);
    assert.equal(newKeyUsage.json.used, 15);
    assert.equal(newKeyUsage.json.remaining, 85);

    console.log('[PASS] 12. Firebase RS256 JWT verification, /v1/me key create & hardened rotate');
}

// 13. Yoco Itemized Checkout, Standard Webhooks HMAC, Idempotency, Mid-Month Upgrade, Term Passes & Credit Top-Ups
{
    const aliceJwt = signFirebaseJwt(rsaPriv, 'test-kid-1');
    const capturedCheckouts = [];
    yocoCheckoutHandler = async (_url, init) => {
        const body = JSON.parse(init.body || '{}');
        capturedCheckouts.push(body);
        const id = `chk_mock_${crypto.randomUUID().slice(0, 8)}`;
        return new Response(
            JSON.stringify({ id, redirectUrl: `https://c.yoco.com/checkout/${id}`, amount: body.amount }),
            { status: 200, headers: { 'Content-Type': 'application/json' } }
        );
    };

    // Invalid webhook metadata must fail 400 WITHOUT burning DO dedupe lock for that checkoutId
    const badMetaCo = await callWorker(env, '/v1/me/checkout', {
        method: 'POST',
        headers: { Authorization: `Bearer ${aliceJwt}`, 'Content-Type': 'application/json', Origin: 'https://quiz-api.dtech-services.co.za' },
        body: { item_type: 'credit_pack', item_id: 'starter' },
    });
    assert.equal(badMetaCo.status, 200);
    await env.API_KEYS_KV.delete(`yoco_co:${badMetaCo.json.checkout_id}`);
    await env.API_KEYS_KV.delete('yoco_user_pending:firebase_uid_alice_01');
    const badMetaEvt = JSON.stringify({
        id: 'evt_bad_meta_1',
        type: 'payment.succeeded',
        payload: {
            id: 'pay_bad_meta_1',
            status: 'succeeded',
            amount: 7900,
            currency: 'ZAR',
            metadata: { checkoutId: badMetaCo.json.checkout_id },
        },
    });
    const badMetaResp = await callWorker(env, '/v1/webhooks/yoco', {
        method: 'POST',
        headers: signYocoHeaders(badMetaEvt, YOCO_WHSEC, 'msg_bad_meta_1'),
        body: badMetaEvt,
    });
    assert.equal(badMetaResp.status, 400);
    assert.equal(badMetaResp.json.error_code, 'missing_order_metadata');
    const badMetaLockCheck = await env.RATE_LIMITER.get(`yoco_evt:${badMetaCo.json.checkout_id}`).fetch('https://do/claim-burn', { method: 'POST' });
    assert.equal((await badMetaLockCheck.json()).burned, true);

    // Stale webhook timestamp -> fails signature verification (401)
    const sampleEvt = JSON.stringify({ id: 'evt_stale', type: 'payment.succeeded', payload: { status: 'succeeded', amount: 14900, currency: 'ZAR' } });
    const staleHdrs = signYocoHeaders(sampleEvt, YOCO_WHSEC, 'msg_stale', Math.floor(Date.now() / 1000) - 900);
    assert.equal(await verifyYocoWebhookSignature(sampleEvt, staleHdrs, YOCO_WHSEC), false);
    const staleResp = await callWorker(env, '/v1/webhooks/yoco', { method: 'POST', headers: staleHdrs, body: sampleEvt });
    assert.equal(staleResp.status, 401);

    // Deprecated payg_wallet checkout rejected 400
    const badWalletCo = await callWorker(env, '/v1/me/checkout', {
        method: 'POST',
        headers: { Authorization: `Bearer ${aliceJwt}`, 'Content-Type': 'application/json', Origin: 'https://quiz-api.dtech-services.co.za' },
        body: { item_type: 'payg_wallet', item_id: 'payg_50' },
    });
    assert.equal(badWalletCo.status, 400);
    assert.equal(badWalletCo.json.error_code, 'invalid_checkout_item');

    // A) Buy Indie Pass (R149) & verify itemized Yoco checkout payload
    const co1 = await callWorker(env, '/v1/me/checkout', {
        method: 'POST',
        headers: { Authorization: `Bearer ${aliceJwt}`, 'Content-Type': 'application/json', Origin: 'https://quiz-api.dtech-services.co.za' },
        body: { item_type: 'plan', item_id: 'indie' },
    });
    assert.equal(co1.status, 200);
    assert.equal(co1.json.quote.amount_cents, 14900);
    assert.equal(co1.json.quote.action, 'purchase');
    const yocoBody1 = capturedCheckouts[capturedCheckouts.length - 1];
    assert.equal(yocoBody1.amount, 14900);
    assert.equal(yocoBody1.subtotalAmount, 14900);
    assert.equal(yocoBody1.totalDiscount, 0);
    assert.equal(yocoBody1.lineItems.length, 1);
    assert.match(yocoBody1.lineItems[0].displayName, /Indie \/ Tutor/);
    assert.match(yocoBody1.lineItems[0].description, /25,000/);
    assert.match(yocoBody1.lineItems[0].description, /Ref DT-/);
    assert.equal(yocoBody1.lineItems[0].quantity, 1);
    assert.equal(yocoBody1.lineItems[0].pricingDetails.price, 14900);

    // Clear tracking pointer before webhook so overview polling doesn't hit mock Yoco GET during test 13
    const whBody1 = JSON.stringify({
        id: 'evt_indie_1',
        type: 'payment.succeeded',
        createdDate: '2026-12-06T02:00:00Z',
        payload: {
            id: 'pay_indie_1',
            status: 'succeeded',
            amount: 14900,
            currency: 'ZAR',
            mode: 'test',
            metadata: { checkoutId: co1.json.checkout_id },
        },
    });
    const wh1 = await callWorker(env, '/v1/webhooks/yoco', {
        method: 'POST',
        headers: signYocoHeaders(whBody1, YOCO_WHSEC, 'msg_indie_1'),
        body: whBody1,
    });
    assert.equal(wh1.status, 200);
    assert.equal(wh1.json.fulfilled, true);
    assert.equal(wh1.json.plan, 'indie');

    // Duplicate webhook replay -> idempotent duplicate: true
    const whDup = await callWorker(env, '/v1/webhooks/yoco', {
        method: 'POST',
        headers: signYocoHeaders(whBody1, YOCO_WHSEC, 'msg_indie_1_retry'),
        body: whBody1,
    });
    assert.equal(whDup.status, 200);
    assert.equal(whDup.json.duplicate, true);

    // B) Mid-month Upgrade quote (indie R149 -> school R799 = R650 difference!) + itemized discount check
    const ovAfterIndie = await callWorker(env, '/v1/me/overview', {
        headers: { Authorization: `Bearer ${aliceJwt}` },
    });
    assert.equal(ovAfterIndie.status, 200);
    assert.equal(ovAfterIndie.json.key.effective_plan, 'indie');
    assert.equal(ovAfterIndie.json.quotes.plans.school.action, 'upgrade');
    assert.equal(ovAfterIndie.json.quotes.plans.school.discount_zar, 149);
    assert.equal(ovAfterIndie.json.quotes.plans.school.amount_zar, 650);
    assert.equal(ovAfterIndie.json.payments.length, 1);

    const co2 = await callWorker(env, '/v1/me/checkout', {
        method: 'POST',
        headers: { Authorization: `Bearer ${aliceJwt}`, 'Content-Type': 'application/json' },
        body: { item_type: 'plan', item_id: 'school' },
    });
    assert.equal(co2.status, 200);
    assert.equal(co2.json.quote.amount_cents, 65000);
    const yocoBody2 = capturedCheckouts[capturedCheckouts.length - 1];
    assert.equal(yocoBody2.subtotalAmount, 79900);
    assert.equal(yocoBody2.totalDiscount, 14900);
    assert.equal(yocoBody2.amount, 65000);
    assert.equal(yocoBody2.subtotalAmount - yocoBody2.totalDiscount, yocoBody2.amount);
    assert.equal(yocoBody2.lineItems[0].pricingDetails.price, 79900);
    assert.match(yocoBody2.lineItems[0].description, /Upgrade/);

    const whBody2 = JSON.stringify({
        id: 'evt_school_upg',
        type: 'payment.succeeded',
        createdDate: '2026-12-06T02:05:00Z',
        payload: {
            id: 'pay_school_upg',
            status: 'successful',
            amount: 65000,
            currency: 'ZAR',
            metadata: { checkoutId: co2.json.checkout_id },
        },
    });
    const wh2 = await callWorker(env, '/v1/webhooks/yoco', {
        method: 'POST',
        headers: signYocoHeaders(whBody2, YOCO_WHSEC, 'msg_school_upg'),
        body: whBody2,
    });
    assert.equal(wh2.status, 200);
    assert.equal(wh2.json.plan, 'school');

    // C) Credit Pack top-up while School Pass is active -> keeps School Pass + adds 5000 rollover credits
    const co3 = await callWorker(env, '/v1/me/checkout', {
        method: 'POST',
        headers: { Authorization: `Bearer ${aliceJwt}`, 'Content-Type': 'application/json' },
        body: { item_type: 'credit_pack', item_id: 'starter' },
    });
    const whBody3 = JSON.stringify({
        id: 'evt_cred_topup',
        type: 'payment.succeeded',
        createdDate: '2026-12-06T02:10:00Z',
        payload: {
            id: 'pay_cred_topup',
            status: 'successful',
            amount: 7900,
            currency: 'ZAR',
            metadata: { checkoutId: co3.json.checkout_id },
        },
    });
    const wh3 = await callWorker(env, '/v1/webhooks/yoco', {
        method: 'POST',
        headers: signYocoHeaders(whBody3, YOCO_WHSEC, 'msg_cred_topup'),
        body: whBody3,
    });
    assert.equal(wh3.status, 200);
    assert.equal(wh3.json.plan, 'school');
    assert.equal(wh3.json.credits_balance, 5000);

    // D) Bob signs up on Free, buys Micro Credit Pack (R39 / 2000 credits) -> upgrades from free to credits mode
    const bobJwt = signFirebaseJwt(rsaPriv, 'test-kid-1', { sub: 'firebase_uid_bob_02', email: 'bob@tutor.co.za', name: 'Bob Tutor' });
    await callWorker(env, '/v1/me/keys/create', {
        method: 'POST',
        headers: { Authorization: `Bearer ${bobJwt}`, 'Content-Type': 'application/json' },
        body: {},
    });
    const coBob = await callWorker(env, '/v1/me/checkout', {
        method: 'POST',
        headers: { Authorization: `Bearer ${bobJwt}`, 'Content-Type': 'application/json' },
        body: { item_type: 'credit_pack', item_id: 'micro' },
    });
    assert.equal(coBob.status, 200);
    assert.equal(coBob.json.quote.amount_cents, 3900);
    assert.equal(coBob.json.quote.credits_to_add, 2000);
    const yocoBodyBob = capturedCheckouts[capturedCheckouts.length - 1];
    assert.equal(yocoBodyBob.subtotalAmount, 3900);
    assert.equal(yocoBodyBob.totalDiscount, 0);
    assert.match(yocoBodyBob.lineItems[0].displayName, /Micro Pack/);

    const whBodyBob = JSON.stringify({
        id: 'evt_bob_micro',
        type: 'payment.succeeded',
        createdDate: '2026-12-06T02:12:00Z',
        payload: {
            id: 'pay_bob_micro',
            status: 'successful',
            amount: 3900,
            currency: 'ZAR',
            metadata: { checkoutId: coBob.json.checkout_id },
        },
    });
    const whBob = await callWorker(env, '/v1/webhooks/yoco', {
        method: 'POST',
        headers: signYocoHeaders(whBodyBob, YOCO_WHSEC, 'msg_bob_micro'),
        body: whBodyBob,
    });
    assert.equal(whBob.status, 200);
    assert.equal(whBob.json.plan, 'credits');
    assert.equal(whBob.json.credits_balance, 2000);

    // E) Dave buys 90-day Indie Term Pass (R399) -> 90d expiry + prorated upgrade quote to School
    const daveJwt = signFirebaseJwt(rsaPriv, 'test-kid-1', { sub: 'firebase_uid_dave_04', email: 'dave@school.co.za', name: 'Dave Term' });
    await callWorker(env, '/v1/me/keys/create', {
        method: 'POST',
        headers: { Authorization: `Bearer ${daveJwt}`, 'Content-Type': 'application/json' },
        body: {},
    });
    const coDave = await callWorker(env, '/v1/me/checkout', {
        method: 'POST',
        headers: { Authorization: `Bearer ${daveJwt}`, 'Content-Type': 'application/json' },
        body: { item_type: 'plan', item_id: 'indie_term' },
    });
    assert.equal(coDave.status, 200);
    assert.equal(coDave.json.quote.amount_cents, 39900);
    assert.equal(coDave.json.quote.duration_days, 90);
    const whBodyDave = JSON.stringify({
        id: 'evt_dave_term',
        type: 'payment.succeeded',
        createdDate: '2026-12-06T02:14:00Z',
        payload: {
            id: 'pay_dave_term',
            status: 'successful',
            amount: 39900,
            currency: 'ZAR',
            metadata: { checkoutId: coDave.json.checkout_id },
        },
    });
    const whDave = await callWorker(env, '/v1/webhooks/yoco', {
        method: 'POST',
        headers: signYocoHeaders(whBodyDave, YOCO_WHSEC, 'msg_dave_term'),
        body: whBodyDave,
    });
    assert.equal(whDave.status, 200);
    assert.equal(whDave.json.plan, 'indie_term');
    const termDaysOut = (Date.parse(whDave.json.pass_expires_at) - Date.now()) / 86400000;
    assert.ok(termDaysOut > 89 && termDaysOut <= 90.1);

    const ovDave = await callWorker(env, '/v1/me/overview', {
        headers: { Authorization: `Bearer ${daveJwt}` },
    });
    assert.equal(ovDave.json.quotes.plans.school.action, 'upgrade');
    assert.equal(
        ovDave.json.quotes.plans.school.full_price_cents - ovDave.json.quotes.plans.school.discount_cents,
        ovDave.json.quotes.plans.school.amount_cents
    );

    const ovAliceFinal = await callWorker(env, '/v1/me/overview', {
        headers: { Authorization: `Bearer ${aliceJwt}` },
    });
    assert.equal(ovAliceFinal.json.payments.length, 3);
    assert.equal(ovAliceFinal.json.usage.credits_balance, 5000);

    yocoCheckoutHandler = null;
    console.log('[PASS] 13. Yoco itemized checkout, HMAC webhooks, idempotency, mid-month upgrade, 90d term & micro pack');
}

// 14. Soft pass expiry falls back to Free (100/wk) + preserves rollover credits
{
    const carolJwt = signFirebaseJwt(rsaPriv, 'test-kid-1', { sub: 'firebase_uid_carol_03', email: 'carol@ed.co.za', name: 'Carol' });
    const created = await callWorker(env, '/v1/me/keys/create', {
        method: 'POST',
        headers: { Authorization: `Bearer ${carolJwt}`, 'Content-Type': 'application/json' },
        body: {},
    });
    const carolKey = created.json.api_key;
    const carolHash = sha256Hex(carolKey);

    // Manually set an expired Indie pass + 40 rollover credits
    const rec = await env.API_KEYS_KV.get(`key:${carolHash}`, { type: 'json' });
    rec.plan = 'indie';
    rec.pass_expires_at = '2020-01-01T00:00:00Z';
    rec.credits_mirror = 40;
    await env.API_KEYS_KV.put(`key:${carolHash}`, JSON.stringify(rec));
    await env.RATE_LIMITER.get(`key:${carolHash}`).fetch('https://do/credits/adjust', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ delta: 40, mode: 'set' }),
    });

    const ov = await callWorker(env, '/v1/me/overview', { headers: { Authorization: `Bearer ${carolJwt}` } });
    assert.equal(ov.status, 200);
    assert.equal(ov.json.key.pass_expired, true);
    assert.equal(ov.json.key.effective_plan, 'free');
    assert.equal(ov.json.usage.period_quota, 100);
    assert.equal(ov.json.usage.credits_balance, 40);

    // Calling /v1/questions succeeds on Free tier (200 OK, not 403!)
    const qResp = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=10', {
        headers: { 'X-API-Key': carolKey },
    });
    assert.equal(qResp.status, 200);
    assert.equal(qResp.headers.get('X-Plan'), 'free');
    assert.equal(qResp.headers.get('X-Billing-Mode'), 'weekly');
    assert.equal(qResp.headers.get('X-Quota-Remaining'), '90');
    console.log('[PASS] 14. Soft pass expiry graceful fallback to Free + credit preservation');
}

// 15. Active /v1/me/checkout/verify reconciliation, legacy KV prefix discovery, KV payment mirror & webhook idempotency
{
    const eveJwt = signFirebaseJwt(rsaPriv, 'test-kid-1', { sub: 'firebase_uid_eve_05', email: 'eve@ed.co.za', name: 'Eve Verify' });
    await callWorker(env, '/v1/me/keys/create', {
        method: 'POST',
        headers: { Authorization: `Bearer ${eveJwt}`, 'Content-Type': 'application/json' },
        body: {},
    });

    const mockYocoCheckouts = new Map();
    yocoCheckoutHandler = async (urlStr, init) => {
        const method = String(init.method || 'GET').toUpperCase();
        if (method === 'POST') {
            const body = JSON.parse(init.body || '{}');
            const id = `chk_verify_${crypto.randomUUID().slice(0, 8)}`;
            const rec = {
                id,
                redirectUrl: `https://c.yoco.com/checkout/${id}`,
                amount: body.amount,
                currency: body.currency || 'ZAR',
                status: 'created',
                paymentId: null,
                metadata: body.metadata || {},
                createdDate: '2026-12-07T03:30:00Z',
            };
            mockYocoCheckouts.set(id, rec);
            return new Response(JSON.stringify(rec), { status: 200, headers: { 'Content-Type': 'application/json' } });
        }
        if (method === 'GET') {
            const id = decodeURIComponent(urlStr.split('/').pop() || '');
            const rec = mockYocoCheckouts.get(id);
            if (!rec) return new Response(JSON.stringify({ message: 'Not found' }), { status: 404 });
            return new Response(JSON.stringify(rec), { status: 200, headers: { 'Content-Type': 'application/json' } });
        }
        return new Response(JSON.stringify({ message: 'Method not allowed' }), { status: 405 });
    };

    // 15a) Checkout 1: Starter Credit Pack (R79, 5000 credits) paid on Yoco without webhook delivery -> explicit verify fulfills once
    const coEve1 = await callWorker(env, '/v1/me/checkout', {
        method: 'POST',
        headers: { Authorization: `Bearer ${eveJwt}`, 'Content-Type': 'application/json' },
        body: { item_type: 'credit_pack', item_id: 'starter' },
    });
    assert.equal(coEve1.status, 200);
    const yocoRec1 = mockYocoCheckouts.get(coEve1.json.checkout_id);
    yocoRec1.status = 'completed';
    yocoRec1.paymentId = 'pay_eve_pack_1';

    const verify1 = await callWorker(env, '/v1/me/checkout/verify', {
        method: 'POST',
        headers: { Authorization: `Bearer ${eveJwt}`, 'Content-Type': 'application/json' },
        body: { checkout_id: coEve1.json.checkout_id },
    });
    assert.equal(verify1.status, 200);
    assert.equal(verify1.json.fulfilled_count, 1);
    assert.equal(verify1.json.fulfilled[0].credits_balance, 5000);

    // Repeat verify on already fulfilled checkout -> checked: 1 with duplicate or 0 new credits
    const verify1Dup = await callWorker(env, '/v1/me/checkout/verify', {
        method: 'POST',
        headers: { Authorization: `Bearer ${eveJwt}`, 'Content-Type': 'application/json' },
        body: { checkout_id: coEve1.json.checkout_id },
    });
    assert.equal(verify1Dup.status, 200);
    assert.equal(verify1Dup.json.fulfilled_count, 0);
    assert.equal(verify1Dup.json.duplicate_count, 1);
    assert.equal(verify1Dup.json.already_fulfilled.length, 1);
    assert.equal(verify1Dup.json.already_fulfilled[0].receipt.item_id, 'starter');

    // Late Yoco webhook after verify already fulfilled -> duplicate: true, balance remains 5000
    const lateWhBody = JSON.stringify({
        id: 'evt_eve_late_1',
        type: 'payment.succeeded',
        createdDate: '2026-12-07T03:31:00Z',
        payload: {
            id: 'pay_eve_pack_1',
            status: 'succeeded',
            amount: 7900,
            currency: 'ZAR',
            metadata: { checkoutId: coEve1.json.checkout_id },
        },
    });
    const lateWh = await callWorker(env, '/v1/webhooks/yoco', {
        method: 'POST',
        headers: signYocoHeaders(lateWhBody, YOCO_WHSEC, 'msg_eve_late_1'),
        body: lateWhBody,
    });
    assert.equal(lateWh.status, 200);
    assert.equal(lateWh.json.duplicate, true);

    // 15b) Checkout 2: Indie Pass (R149) with missing yoco_user_pending pointer (pre-fix legacy checkout) -> empty-body verify discovers yoco_co:*
    const coEve2 = await callWorker(env, '/v1/me/checkout', {
        method: 'POST',
        headers: { Authorization: `Bearer ${eveJwt}`, 'Content-Type': 'application/json' },
        body: { item_type: 'plan', item_id: 'indie' },
    });
    assert.equal(coEve2.status, 200);
    await env.API_KEYS_KV.delete('yoco_user_pending:firebase_uid_eve_05');
    const yocoRec2 = mockYocoCheckouts.get(coEve2.json.checkout_id);
    yocoRec2.status = 'completed';
    yocoRec2.paymentId = 'pay_eve_indie_2';

    const verify2 = await callWorker(env, '/v1/me/checkout/verify', {
        method: 'POST',
        headers: { Authorization: `Bearer ${eveJwt}`, 'Content-Type': 'application/json' },
        body: {},
    });
    assert.equal(verify2.status, 200);
    assert.equal(verify2.json.fulfilled_count, 1);
    assert.equal(verify2.json.fulfilled[0].plan, 'indie');

    // 15c) Overview shows both payments and preserves rollover credits even when Firestore is disabled
    const envNoFirestore = { ...env, FIREBASE_SERVICE_ACCOUNT_JSON: '' };
    const ovEveNoFs = await callWorker(envNoFirestore, '/v1/me/overview', {
        headers: { Authorization: `Bearer ${eveJwt}` },
    });
    assert.equal(ovEveNoFs.status, 200);
    assert.equal(ovEveNoFs.json.key.effective_plan, 'indie');
    assert.equal(ovEveNoFs.json.usage.credits_balance, 5000);
    assert.equal(ovEveNoFs.json.payments.length, 2);

    yocoCheckoutHandler = null;
    console.log('[PASS] 15. /v1/me/checkout/verify reconciliation, KV discovery, KV payment mirror & webhook dedupe');
}

// 16. Unlimited 1000-question stress capacity, downgrade protection, and failed checkout reporting
{
    const prevUpstream = upstreamHandler;
    upstreamHandler = async (url) => {
        const u = new URL(url);
        const count = Number(u.searchParams.get('count') || 20);
        return new Response(
            JSON.stringify({ meta: { count }, questions: Array.from({ length: count }, (_, i) => ({ id: i })) }),
            { status: 200, headers: { 'Content-Type': 'application/json' } }
        );
    };

    // Unlimited key requesting count=1000 succeeds
    const unlimitedRes = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Stress Tester', plan: 'unlimited' },
    });
    assert.equal(unlimitedRes.status, 201);
    assert.equal(unlimitedRes.json.max_count_per_request, 1000);
    const stressResp = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=1000', {
        headers: { 'X-API-Key': unlimitedRes.json.api_key },
    });
    assert.equal(stressResp.status, 200);
    assert.equal(stressResp.json.meta.count, 1000);

    // Free key requesting count=21 rejected cleanly
    const freeRes = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Free Tester', plan: 'free' },
    });
    const overFree = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=21', {
        headers: { 'X-API-Key': freeRes.json.api_key },
    });
    assert.equal(overFree.status, 400);
    assert.equal(overFree.json.error_code, 'plan_count_limit_exceeded');

    // Active School account cannot downgrade to Indie/Weekly
    const aliceJwt = signFirebaseJwt(rsaPriv, 'test-kid-1');
    const aliceOv = await callWorker(env, '/v1/me/overview', {
        headers: { Authorization: `Bearer ${aliceJwt}` },
    });
    assert.equal(aliceOv.status, 200);
    assert.equal(aliceOv.json.quotes.plans.indie.purchasable, false);
    assert.equal(aliceOv.json.quotes.plans.indie.action, 'downgrade_blocked');
    const badDowngrade = await callWorker(env, '/v1/me/checkout', {
        method: 'POST',
        headers: { Authorization: `Bearer ${aliceJwt}`, 'Content-Type': 'application/json' },
        body: { item_type: 'plan', item_id: 'indie' },
    });
    assert.equal(badDowngrade.status, 400);
    assert.equal(badDowngrade.json.error_code, 'downgrade_not_allowed');

    // Unlimited account cannot purchase lower tiers (unlimited_plan_active), while failed checkout reports failed[]
    const frankJwt = signFirebaseJwt(rsaPriv, 'test-kid-1', { sub: 'firebase_uid_frank_06', email: 'frank@ed.co.za', name: 'Frank Unlimited' });
    const frankCreate = await callWorker(env, '/v1/me/keys/create', {
        method: 'POST',
        headers: { Authorization: `Bearer ${frankJwt}`, 'Content-Type': 'application/json' },
        body: {},
    });
    const frankHash = sha256Hex(frankCreate.json.api_key);
    const frankRec = await env.API_KEYS_KV.get(`key:${frankHash}`, { type: 'json' });

    const mockFrankCos = new Map();
    yocoCheckoutHandler = async (urlStr, init) => {
        const method = String(init.method || 'GET').toUpperCase();
        if (method === 'POST') {
            const body = JSON.parse(init.body || '{}');
            const id = `chk_fail_${crypto.randomUUID().slice(0, 8)}`;
            const rec = {
                id,
                redirectUrl: `https://c.yoco.com/checkout/${id}`,
                amount: body.amount,
                currency: 'ZAR',
                status: 'created',
                metadata: body.metadata || {},
            };
            mockFrankCos.set(id, rec);
            return new Response(JSON.stringify(rec), { status: 200 });
        }
        const id = decodeURIComponent(urlStr.split('/').pop() || '');
        return new Response(JSON.stringify(mockFrankCos.get(id) || {}), { status: mockFrankCos.has(id) ? 200 : 404 });
    };

    const failCo = await callWorker(env, '/v1/me/checkout', {
        method: 'POST',
        headers: { Authorization: `Bearer ${frankJwt}`, 'Content-Type': 'application/json' },
        body: { item_type: 'plan', item_id: 'school' },
    });
    assert.equal(failCo.status, 200);
    mockFrankCos.get(failCo.json.checkout_id).status = 'failed';
    const failVerify = await callWorker(env, '/v1/me/checkout/verify', {
        method: 'POST',
        headers: { Authorization: `Bearer ${frankJwt}`, 'Content-Type': 'application/json' },
        body: { checkout_id: failCo.json.checkout_id },
    });
    assert.equal(failVerify.status, 200);
    assert.equal(failVerify.json.failed_count, 1);
    assert.equal(failVerify.json.failed[0].item_id, 'school');
    assert.equal(await env.API_KEYS_KV.get(`yoco_co:${failCo.json.checkout_id}`), null);

    // Promote Frank to unlimited -> plan checkout blocked 400 unlimited_plan_active
    frankRec.plan = 'unlimited';
    await env.API_KEYS_KV.put(`key:${frankHash}`, JSON.stringify(frankRec));
    const blockedUnlim = await callWorker(env, '/v1/me/checkout', {
        method: 'POST',
        headers: { Authorization: `Bearer ${frankJwt}`, 'Content-Type': 'application/json' },
        body: { item_type: 'plan', item_id: 'indie' },
    });
    assert.equal(blockedUnlim.status, 400);
    assert.equal(blockedUnlim.json.error_code, 'unlimited_plan_active');

    yocoCheckoutHandler = null;
    upstreamHandler = prevUpstream;
    console.log('[PASS] 16. Unlimited 1000-count stress cap, downgrade block & failed checkout reporting');
}

// 17. Branded Resend transactional emails (/v1/me/auth/send-verification & /v1/auth/reset-password)
{
    const portalOrigin = 'https://quiz-api.dtech-services.co.za';
    const unverifiedJwt = signFirebaseJwt(rsaPriv, 'test-kid-1', {
        sub: 'firebase_uid_unverified_02',
        email: 'unverified@school.co.za',
        name: 'New Teacher',
        email_verified: false,
    });
    const verifiedJwt = signFirebaseJwt(rsaPriv, 'test-kid-1', {
        sub: 'firebase_uid_alice_01',
        email: 'alice@school.co.za',
        email_verified: true,
    });

    // 17a) Without RESEND_API_KEY -> 503 custom_email_not_configured + fallback_recommended
    const noKeyEnv = { ...env, RESEND_API_KEY: '' };
    const noKeyVerify = await callWorker(noKeyEnv, '/v1/me/auth/send-verification', {
        method: 'POST',
        headers: { Authorization: `Bearer ${unverifiedJwt}`, Origin: portalOrigin },
        body: {},
    });
    assert.equal(noKeyVerify.status, 503);
    assert.equal(noKeyVerify.json.error_code, 'custom_email_not_configured');
    assert.equal(noKeyVerify.json.fallback_recommended, true);

    const envWithResend = { ...env, RESEND_API_KEY: 're_test_live_secret_123' };
    const sentEmails = [];
    const recordResendEmail = async (_url, init) => {
        const parsed = JSON.parse(init.body || '{}');
        parsed._headers = init.headers || {};
        sentEmails.push(parsed);
        return new Response(JSON.stringify({ id: `re_sent_${sentEmails.length}` }), { status: 200 });
    };
    resendEmailHandler = recordResendEmail;

    // 17b) Unverified user receives branded verification email with rewritten quiz-api.dtech-services.co.za/auth-action URL
    const sendVerify = await callWorker(envWithResend, '/v1/me/auth/send-verification', {
        method: 'POST',
        headers: { Authorization: `Bearer ${unverifiedJwt}`, Origin: portalOrigin },
        body: {},
    });
    assert.equal(sendVerify.status, 200);
    assert.equal(sendVerify.json.sent, true);
    assert.equal(sendVerify.json.provider, 'resend');
    assert.equal(sentEmails.length, 1);
    assert.ok(sentEmails[0]._headers['User-Agent'] && sentEmails[0]._headers['User-Agent'].includes('dtech-caps-api-gateway'));
    assert.equal(sentEmails[0].from, 'D-TECH CAPS API <noreply@dtech-services.co.za>');
    assert.deepEqual(sentEmails[0].to, ['unverified@school.co.za']);
    assert.match(sentEmails[0].subject, /Verify your email/);
    assert.ok(sentEmails[0].html.includes('https://quiz-api.dtech-services.co.za/auth-action?mode=verifyEmail'));
    assert.ok(!sentEmails[0].html.includes('firebaseapp.com'));

    // 17c) Already verified user returns already_verified: true without calling Resend
    const alreadyVer = await callWorker(envWithResend, '/v1/me/auth/send-verification', {
        method: 'POST',
        headers: { Authorization: `Bearer ${verifiedJwt}`, Origin: portalOrigin },
        body: {},
    });
    assert.equal(alreadyVer.status, 200);
    assert.equal(alreadyVer.json.already_verified, true);
    assert.equal(sentEmails.length, 1);

    // 17d) Password reset email sent via Resend with rewritten /auth-action?mode=resetPassword link
    const resetHdrs = { Origin: portalOrigin, 'CF-Connecting-IP': '198.51.100.77', 'Content-Type': 'application/json' };
    const sendReset = await callWorker(envWithResend, '/v1/auth/reset-password', {
        method: 'POST',
        headers: resetHdrs,
        body: { email: 'alice@school.co.za' },
    });
    assert.equal(sendReset.status, 200);
    assert.equal(sendReset.json.sent, true);
    assert.equal(sentEmails.length, 2);
    assert.ok(sentEmails[1].html.includes('https://quiz-api.dtech-services.co.za/auth-action?mode=resetPassword'));

    // 17e) EMAIL_NOT_FOUND returns 200 anti-enumeration WITHOUT calling Resend
    identityToolkitHandler = async () =>
        new Response(JSON.stringify({ error: { message: 'EMAIL_NOT_FOUND' } }), { status: 400 });
    const notFoundReset = await callWorker(envWithResend, '/v1/auth/reset-password', {
        method: 'POST',
        headers: resetHdrs,
        body: { email: 'nobody@school.co.za' },
    });
    assert.equal(notFoundReset.status, 200);
    assert.equal(notFoundReset.json.sent, true);
    assert.equal(sentEmails.length, 2);
    identityToolkitHandler = null;

    // 17f) Resend 429 rate-limit triggers 503 fallback_recommended: true
    resendEmailHandler = async () => new Response(JSON.stringify({ message: 'Daily limit reached' }), { status: 429 });
    const resend429 = await callWorker(envWithResend, '/v1/auth/reset-password', {
        method: 'POST',
        headers: resetHdrs,
        body: { email: 'alice@school.co.za' },
    });
    assert.equal(resend429.status, 503);
    assert.equal(resend429.json.error_code, 'email_provider_unavailable');
    assert.equal(resend429.json.fallback_recommended, true);
    resendEmailHandler = recordResendEmail;

    // 17g) DO per-minute/daily rate limit blocks spammy reset retries (429 after 3 per minute on same IP)
    const rlBlocked = await callWorker(envWithResend, '/v1/auth/reset-password', {
        method: 'POST',
        headers: resetHdrs,
        body: { email: 'alice@school.co.za' },
    });
    assert.equal(rlBlocked.status, 429);
    assert.equal(rlBlocked.json.error_code, 'email_rate_limited');

    // 17h) Quoted + trailing-comma + double-escaped FIREBASE_PRIVATE_KEY & RESEND_API_KEY parse cleanly
    const quotedKeyVal = `"${String(env.FIREBASE_PRIVATE_KEY).replace(/\n/g, '\\\\n')}",`;
    const envQuotedKey = {
        ...envWithResend,
        RESEND_API_KEY: '"re_test_key_123",',
        FIREBASE_CLIENT_EMAIL: '"quoted-key-test@dtech-api-5415b.iam.gserviceaccount.com",',
        FIREBASE_PRIVATE_KEY: quotedKeyVal,
    };
    const quotedReset = await callWorker(envQuotedKey, '/v1/auth/reset-password', {
        method: 'POST',
        headers: { Origin: portalOrigin, 'CF-Connecting-IP': '198.51.100.88', 'Content-Type': 'application/json' },
        body: { email: 'alice-quoted@school.co.za' },
    });
    assert.equal(quotedReset.status, 200);
    assert.equal(quotedReset.json.sent, true);
    assert.equal(sentEmails[sentEmails.length - 1]._headers.Authorization, 'Bearer re_test_key_123');

    // 17i) Email Enumeration Protection (HTTP 200 { kind, email } without oobLink) returns 200 without calling Resend
    const emailCountBeforeEnum = sentEmails.length;
    identityToolkitHandler = async () =>
        new Response(JSON.stringify({ kind: 'identitytoolkit#GetOobConfirmationCodeResponse', email: 'nonexistent-enum@school.co.za' }), { status: 200 });
    const enumProtectedReset = await callWorker(envWithResend, '/v1/auth/reset-password', {
        method: 'POST',
        headers: { Origin: portalOrigin, 'CF-Connecting-IP': '198.51.100.89', 'Content-Type': 'application/json' },
        body: { email: 'nonexistent-enum@school.co.za' },
    });
    assert.equal(enumProtectedReset.status, 200);
    assert.equal(enumProtectedReset.json.sent, true);
    assert.equal(enumProtectedReset.json.provider, 'resend');
    assert.equal(sentEmails.length, emailCountBeforeEnum);
    identityToolkitHandler = null;

    console.log('[PASS] 17. Branded Resend verification & reset emails, URL rewrite, anti-bounce & fallback');
}

// 18. Security & Revenue Protection Suite (count:null bypass, credit regen, lockouts, upgrade arbitrage, expiry, verify ownership, admin & reset limits)
{
    const prevUpstream = upstreamHandler;
    let lastForwardedPostBody = null;
    upstreamHandler = async (url, init) => {
        if (init && init.method === 'POST' && init.body) {
            lastForwardedPostBody = JSON.parse(init.body);
            const cnt = Number(lastForwardedPostBody.count || 20);
            return new Response(JSON.stringify({ meta: { count: cnt }, questions: Array.from({ length: cnt }, (_, i) => ({ id: i })) }), {
                status: 200,
                headers: { 'Content-Type': 'application/json' },
            });
        }
        return prevUpstream(url, init);
    };

    // 18a) POST /v1/questions with count: null charges 20 (never 0!), normalizes forwardBody, and blocks when quota exhausted
    const zeroKeyRes = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'NullBypass Tester', plan: 'free', custom_quota: 20 },
    });
    assert.equal(zeroKeyRes.status, 201);
    const nullFirst = await callWorker(env, '/v1/questions', {
        method: 'POST',
        headers: { 'X-API-Key': zeroKeyRes.json.api_key, 'Content-Type': 'application/json' },
        body: { grade: '12', subject: 'mathematics', topic: 'calculus', count: null },
    });
    assert.equal(nullFirst.status, 200);
    assert.equal(nullFirst.headers.get('X-Quota-Used'), '20');
    assert.equal(lastForwardedPostBody.count, 20);
    const nullSecond = await callWorker(env, '/v1/questions', {
        method: 'POST',
        headers: { 'X-API-Key': zeroKeyRes.json.api_key, 'Content-Type': 'application/json' },
        body: { grade: '12', subject: 'mathematics', topic: 'calculus', count: null },
    });
    assert.equal(nullSecond.status, 429);
    assert.equal(nullSecond.json.error_code, 'quota_exceeded');
    upstreamHandler = prevUpstream;

    // 18b) Key rotation when DO credits_balance === 0 and stale credits_mirror > 0 migrates 0 credits (no infinite credit regen!)
    const rotUid = 'firebase_uid_rot_sec_18';
    const rotJwt = signFirebaseJwt(rsaPriv, 'test-kid-1', { sub: rotUid, email: 'rotsec@ed.co.za', name: 'Rot Sec', email_verified: true });
    const rotCreate = await callWorker(env, '/v1/me/keys/create', {
        method: 'POST',
        headers: { Authorization: `Bearer ${rotJwt}`, 'Content-Type': 'application/json' },
        body: {},
    });
    assert.equal(rotCreate.status, 201);
    const rotOldHash = sha256Hex(rotCreate.json.api_key);
    await callWorker(env, '/v1/admin/keys/credits', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { key_hash: rotOldHash, delta: 20, mode: 'set' },
    });
    const credKeyUse = await callWorker(env, '/v1/admin/keys/update', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { key_hash: rotOldHash, plan: 'credits' },
    });
    assert.equal(credKeyUse.status, 200);
    const spendAll = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=20', {
        headers: { 'X-API-Key': rotCreate.json.api_key },
    });
    assert.equal(spendAll.status, 200);
    assert.equal(spendAll.headers.get('X-Credits-Balance'), '0');
    // KV still holds stale credits_mirror: 20, while DO holds balance: 0, lifetime_added: 20, lifetime_used: 20
    const rotated = await callWorker(env, '/v1/me/keys/rotate', {
        method: 'POST',
        headers: { Authorization: `Bearer ${rotJwt}`, 'Content-Type': 'application/json' },
        body: { confirm_revoke: true, confirm_account_id: rotCreate.json.account_id },
    });
    assert.equal(rotated.status, 200);
    assert.equal(rotated.json.migrated_credits, 0);
    const ovAfterRot = await callWorker(env, '/v1/me/overview', {
        headers: { Authorization: `Bearer ${rotJwt}` },
    });
    assert.equal(ovAfterRot.json.usage.credits_balance, 0);
    assert.equal(ovAfterRot.json.usage.credits_lifetime_added, 20);
    assert.equal(ovAfterRot.json.usage.credits_lifetime_used, 20);

    // 18c) Per-UID DO lock rejects overlapping key create/rotate calls (409 operation_in_progress)
    const lockUid = 'firebase_uid_lock_18';
    const lockJwt = signFirebaseJwt(rsaPriv, 'test-kid-1', { sub: lockUid, email: 'lock@ed.co.za', email_verified: true });
    const lockStub = env.RATE_LIMITER.get(env.RATE_LIMITER.idFromName(`uid_lock:${lockUid}`));
    await lockStub.fetch('https://do/lock/acquire', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ ttl_ms: 10000 }) });
    const blockedCreate = await callWorker(env, '/v1/me/keys/create', {
        method: 'POST',
        headers: { Authorization: `Bearer ${lockJwt}`, 'Content-Type': 'application/json' },
        body: {},
    });
    assert.equal(blockedCreate.status, 409);
    assert.equal(blockedCreate.json.error_code, 'operation_in_progress');
    await lockStub.fetch('https://do/lock/release', { method: 'POST' });

    // 18d) Term upgrade arbitrage fix (indie_term 90d -> school 30d yields ~30d expiry, not 90d) + elapsed pro-ration
    const now18 = new Date('2026-12-07T12:00:00Z');
    const halfElapsedSchool = calculateCheckoutQuote(
        { plan: 'indie', pass_paid_zar: 149, pass_expires_at: new Date(now18.getTime() + 15 * 86400 * 1000).toISOString() },
        'plan',
        'school',
        now18
    );
    assert.equal(halfElapsedSchool.action, 'upgrade');
    assert.equal(halfElapsedSchool.discount_zar, 75);
    assert.equal(halfElapsedSchool.amount_zar, 724);

    const termUid = 'firebase_uid_term_18';
    const termJwt = signFirebaseJwt(rsaPriv, 'test-kid-1', { sub: termUid, email: 'term18@ed.co.za', email_verified: true });
    const termCreate = await callWorker(env, '/v1/me/keys/create', {
        method: 'POST',
        headers: { Authorization: `Bearer ${termJwt}`, 'Content-Type': 'application/json' },
        body: {},
    });
    const termKeyHash = sha256Hex(termCreate.json.api_key);
    await callWorker(env, '/v1/admin/keys/update', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: {
            key_hash: termKeyHash,
            plan: 'indie_term',
            pass_expires_at: new Date(Date.now() + 89 * 86400 * 1000).toISOString(),
        },
    });
    const upgCo = await callWorker(env, '/v1/me/checkout', {
        method: 'POST',
        headers: { Authorization: `Bearer ${termJwt}`, 'Content-Type': 'application/json' },
        body: { item_type: 'plan', item_id: 'school' },
    });
    assert.equal(upgCo.status, 200);
    const upgWhBody = JSON.stringify({
        id: 'evt_term_to_school_18',
        type: 'payment.succeeded',
        createdDate: new Date().toISOString(),
        payload: {
            id: 'pay_term_to_school_18',
            status: 'succeeded',
            amount: upgCo.json.quote.amount_cents,
            currency: 'ZAR',
            metadata: { checkoutId: upgCo.json.checkout_id },
        },
    });
    const upgWh = await callWorker(env, '/v1/webhooks/yoco', {
        method: 'POST',
        headers: signYocoHeaders(upgWhBody, YOCO_WHSEC, 'msg_term_upg_18'),
        body: upgWhBody,
    });
    assert.equal(upgWh.status, 200);
    assert.equal(upgWh.json.plan, 'school');
    const daysGranted = (Date.parse(upgWh.json.pass_expires_at) - Date.now()) / (86400 * 1000);
    assert.ok(daysGranted > 29 && daysGranted < 32, `Expected ~30d expiry after 90d->30d upgrade, got ${daysGranted}d`);

    // 18e) Expired credits_expires_at blocks spending credits even when DO balance > 0
    await callWorker(env, '/v1/admin/keys/credits', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { key_hash: rotOldHash.length ? sha256Hex(rotated.json.api_key) : '', delta: 500, mode: 'set' },
    });
    const expiredCredRec = await env.API_KEYS_KV.get(`key:${sha256Hex(rotated.json.api_key)}`, { type: 'json' });
    expiredCredRec.credits_expires_at = new Date(Date.now() - 86400 * 1000).toISOString();
    await env.API_KEYS_KV.put(`key:${sha256Hex(rotated.json.api_key)}`, JSON.stringify(expiredCredRec));
    const blockedExpired = await callWorker(env, '/v1/questions?grade=12&subject=mathematics&count=5', {
        headers: { 'X-API-Key': rotated.json.api_key },
    });
    assert.equal(blockedExpired.status, 429);
    assert.equal(blockedExpired.json.error_code, 'insufficient_credits');
    assert.equal(blockedExpired.json.credits_expired, true);

    // 18f) Cross-user /v1/me/checkout/verify cannot delete or view another user's checkout
    const victimFailedId = 'chk_victim_failed_18';
    await env.API_KEYS_KV.put(
        `yoco_co:${victimFailedId}`,
        JSON.stringify({ checkout_id: victimFailedId, uid: lockUid, item_type: 'plan', item_id: 'school', expected_amount_cents: 79900 })
    );
    yocoCheckoutHandler = async (urlStr) => {
        if (urlStr.endsWith(`/${victimFailedId}`)) {
            return new Response(
                JSON.stringify({ id: victimFailedId, status: 'failed', amount: 79900, metadata: { uid: lockUid, item_type: 'plan', item_id: 'school' } }),
                { status: 200, headers: { 'Content-Type': 'application/json' } }
            );
        }
        return new Response('{}', { status: 404 });
    };
    const crossVerify = await callWorker(env, '/v1/me/checkout/verify', {
        method: 'POST',
        headers: { Authorization: `Bearer ${termJwt}`, 'Content-Type': 'application/json' },
        body: { checkout_id: victimFailedId },
    });
    assert.equal(crossVerify.status, 200);
    assert.equal(crossVerify.json.failed_count, 0);
    assert.equal(crossVerify.json.errors[0].code, 'checkout_owner_mismatch');
    assert.ok(await env.API_KEYS_KV.get(`yoco_co:${victimFailedId}`, { type: 'json' }));
    yocoCheckoutHandler = null;

    // 18g) Admin update clears stale pass_expires_at on upgrade and preserves permanent Firebase free accounts; GET /v1/pricing omits unlimited
    const staleRec = await env.API_KEYS_KV.get(`key:${termKeyHash}`, { type: 'json' });
    staleRec.pass_expires_at = new Date(Date.now() - 86400 * 1000).toISOString();
    await env.API_KEYS_KV.put(`key:${termKeyHash}`, JSON.stringify(staleRec));
    const admUpg = await callWorker(env, '/v1/admin/keys/update', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { key_hash: termKeyHash, plan: 'school' },
    });
    assert.equal(admUpg.status, 200);
    assert.equal(admUpg.json.plan, 'school');
    assert.ok(Date.parse(admUpg.json.pass_expires_at) > Date.now() + 20 * 86400 * 1000);
    const admFbFree = await callWorker(env, '/v1/admin/keys/update', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { key_hash: termKeyHash, plan: 'free' },
    });
    assert.equal(admFbFree.status, 200);
    assert.equal(admFbFree.json.expires_at, null);
    assert.equal(admFbFree.json.auto_expires, false);

    const pricingPublic = await callWorker(env, '/v1/pricing');
    assert.equal(pricingPublic.status, 200);
    assert.equal(pricingPublic.json.plans.unlimited, undefined);

    // 18h) /v1/auth/reset-password returns identical body (no Resend id) & enforces per-email rate limit across IPs
    const envReset18 = { ...env, RESEND_API_KEY: 're_test_18' };
    resendEmailHandler = async () => new Response(JSON.stringify({ id: 're_secret_uuid_123' }), { status: 200 });
    const resetOk1 = await callWorker(envReset18, '/v1/auth/reset-password', {
        method: 'POST',
        headers: { Origin: 'https://quiz-api.dtech-services.co.za', 'CF-Connecting-IP': '198.51.100.201', 'Content-Type': 'application/json' },
        body: { email: 'victim18@school.co.za' },
    });
    assert.equal(resetOk1.status, 200);
    assert.deepEqual(resetOk1.json, { sent: true, provider: 'resend' });
    const resetOk2 = await callWorker(envReset18, '/v1/auth/reset-password', {
        method: 'POST',
        headers: { Origin: 'https://quiz-api.dtech-services.co.za', 'CF-Connecting-IP': '198.51.100.202', 'Content-Type': 'application/json' },
        body: { email: 'victim18@school.co.za' },
    });
    assert.equal(resetOk2.status, 200);
    const resetPerEmailBlocked = await callWorker(envReset18, '/v1/auth/reset-password', {
        method: 'POST',
        headers: { Origin: 'https://quiz-api.dtech-services.co.za', 'CF-Connecting-IP': '198.51.100.203', 'Content-Type': 'application/json' },
        body: { email: 'victim18@school.co.za' },
    });
    assert.equal(resetPerEmailBlocked.status, 429);
    assert.equal(resetPerEmailBlocked.json.error_code, 'email_rate_limited');
    resendEmailHandler = null;

    // 18i) Claim info fails immediately if DO says burned (even if KV eventual consistency leaves record behind)
    const burnedClaimRes = await callWorker(env, '/v1/admin/keys', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { owner_name: 'Claim Burn Test', plan: 'free', create_claim_link: true },
    });
    const claimTok = new URL(burnedClaimRes.json.claim_url).searchParams.get('t');
    const claimStub18 = env.RATE_LIMITER.get(env.RATE_LIMITER.idFromName(`claim:${sha256Hex(claimTok)}`));
    await claimStub18.fetch('https://do/claim-burn', { method: 'POST' });
    const claimInfoAfterBurn = await callWorker(env, '/v1/claim/info', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: { token: claimTok },
    });
    assert.equal(claimInfoAfterBurn.status, 404);
    assert.equal(claimInfoAfterBurn.json.error_code, 'claim_not_found_or_used');

    // 18j) GET /v1/admin/keys lists keys with tier/rec credit expiry fields (no ReferenceError 500)
    const adminListRes = await callWorker(env, '/v1/admin/keys?limit=10', {
        method: 'GET',
        headers: ADMIN_HDRS,
    });
    assert.equal(adminListRes.status, 200);
    assert.ok(Array.isArray(adminListRes.json.keys) && adminListRes.json.keys.length >= 1);
    assert.equal(typeof adminListRes.json.keys[0].credits_expired, 'boolean');
    assert.ok('credits_expires_at' in adminListRes.json.keys[0]);

    // 18k) Unlimited Admin In-Dev preview endpoints require X-Admin-Secret, forward X-Dtech-Indev: 1,
    // consume zero quota, and strip any client-spoofed X-Dtech-Indev header on public routes
    const indevUnauthCat = await callWorker(env, '/v1/admin/indev/catalog', { method: 'GET' });
    assert.equal(indevUnauthCat.status, 401);
    const indevUnauthQs = await callWorker(env, '/v1/admin/indev/questions', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: { grade: '10', subject: 'mathematics', topic: 'algebra', count: 5 },
    });
    assert.equal(indevUnauthQs.status, 401);

    let lastUpstreamIndevHeader = null;
    const prevUp18k = upstreamHandler;
    upstreamHandler = async (url, init) => {
        const hdrs = init && init.headers ? new Headers(init.headers) : new Headers();
        lastUpstreamIndevHeader = hdrs.get('X-Dtech-Indev');
        if (String(url).includes('/v1/catalog')) {
            return new Response(
                JSON.stringify({ total_grades: 3, total_topics: 120, grades: { '10': { label: 'Grade 10', in_dev: true, subject_count: 1, subjects: {} } } }),
                { status: 200, headers: { 'Content-Type': 'application/json' } }
            );
        }
        if (String(url).includes('/v1/questions')) {
            const body = JSON.parse(init && init.body ? init.body : '{}');
            const cnt = Number(body.count || 20);
            return new Response(
                JSON.stringify({ meta: { count: cnt }, questions: Array.from({ length: cnt }, (_, i) => ({ id: i })) }),
                { status: 200, headers: { 'Content-Type': 'application/json' } }
            );
        }
        return prevUp18k(url, init);
    };

    const indevCatRes = await callWorker(env, '/v1/admin/indev/catalog', {
        method: 'GET',
        headers: ADMIN_HDRS,
    });
    assert.equal(indevCatRes.status, 200);
    assert.equal(lastUpstreamIndevHeader, '1');
    assert.equal(indevCatRes.json.grades['10'].in_dev, true);

    lastUpstreamIndevHeader = null;
    const indevQsRes = await callWorker(env, '/v1/admin/indev/questions', {
        method: 'POST',
        headers: ADMIN_HDRS,
        body: { grade: '10', subject: 'mathematics', topic: 'algebra', count: 25, diagrams: 'svg', fresh: true },
    });
    assert.equal(indevQsRes.status, 200);
    assert.equal(lastUpstreamIndevHeader, '1');
    assert.equal(indevQsRes.json.meta.count, 25);

    // Public catalog/questions with spoofed X-Dtech-Indev header must NEVER forward X-Dtech-Indev: 1
    lastUpstreamIndevHeader = 'sentinel';
    const spoofCatRes = await callWorker(env, '/v1/catalog?grade=12', {
        method: 'GET',
        headers: { 'X-API-Key': zeroKeyRes.json.api_key, 'X-Dtech-Indev': '1' },
    });
    assert.equal(spoofCatRes.status, 200);
    assert.equal(lastUpstreamIndevHeader, null);

    upstreamHandler = prevUp18k;

    console.log('[PASS] 18. Security & revenue protection suite (bypass, regen, locks, arbitrage, expiry, verify, admin & limits)');
}

console.log('\nAll 18 worker billing, auth, security & Yoco test suites PASSED!');
