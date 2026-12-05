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
const FREE_KEY_TTL_DAYS = 2;
const FREE_KEY_TTL_SECONDS = FREE_KEY_TTL_DAYS * 86400;
const CLAIM_TTL_SECONDS = 172800;
const CLAIM_PIN_MAX_FAILURES = 5;
const CLAIM_PORTAL_URL = 'https://quiz-api.dtech-services.co.za/claim';
const DEMO_MAX_COUNT = 5;
const DEMO_RPM = 5;
const DEMO_DAILY_QUOTA = 30;
const ACCOUNT_ID_ALPHABET = '23456789ABCDEFGHJKLMNPQRSTUVWXYZ';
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
        billing_mode: 'monthly',
        period_quota: 500,
        monthly_quota: 500,
        max_count: 25,
        rpm: 10,
        ttl_days: FREE_KEY_TTL_DAYS,
        price_zar: 0,
        price_usd: 0,
    },
    weekly: {
        label: 'Weekly Pass',
        billing_mode: 'weekly',
        period_quota: 3000,
        monthly_quota: 3000,
        max_count: 100,
        rpm: 40,
        price_zar: 99,
        price_usd: 5.5,
    },
    indie: {
        label: 'Indie / Tutor',
        billing_mode: 'monthly',
        period_quota: 15000,
        monthly_quota: 15000,
        max_count: 200,
        rpm: 60,
        price_zar: 299,
        price_usd: 16,
    },
    school: {
        label: 'School / Platform',
        billing_mode: 'monthly',
        period_quota: 150000,
        monthly_quota: 150000,
        max_count: 500,
        rpm: 180,
        price_zar: 1499,
        price_usd: 80,
    },
    enterprise: {
        label: 'Enterprise',
        billing_mode: 'monthly',
        period_quota: 500000,
        monthly_quota: 500000,
        max_count: 500,
        rpm: 600,
        price_zar: 4500,
        price_usd: 240,
    },
    credits: {
        label: 'Prepaid Credits',
        billing_mode: 'credits',
        period_quota: 0,
        monthly_quota: 0,
        max_count: 250,
        rpm: 90,
        price_zar: null,
        price_usd: null,
    },
    payg: {
        label: 'Pay-As-You-Go',
        billing_mode: 'payg',
        period_quota: -1,
        monthly_quota: -1,
        max_count: 300,
        rpm: 120,
        price_zar: null,
        price_usd: null,
    },
    unlimited: {
        label: 'Unlimited Internal',
        billing_mode: 'monthly',
        period_quota: -1,
        monthly_quota: -1,
        max_count: 500,
        rpm: 600,
        price_zar: 0,
        price_usd: 0,
    },
};

export const CREDIT_PACKS = {
    starter: {
        label: 'Starter Pack',
        credits: 2500,
        price_zar: 150,
        price_usd: 8,
        per_q_zar: 0.06,
    },
    builder: {
        label: 'Builder Pack',
        credits: 10000,
        price_zar: 450,
        price_usd: 24,
        per_q_zar: 0.045,
    },
    growth: {
        label: 'Growth Pack',
        credits: 35000,
        price_zar: 1250,
        price_usd: 68,
        per_q_zar: 0.036,
    },
    bulk: {
        label: 'Bulk Pack',
        credits: 100000,
        price_zar: 3000,
        price_usd: 165,
        per_q_zar: 0.03,
    },
};

export const PAYG_PRICING = {
    tier1_limit: 25000,
    tier1_rate_zar: 0.08,
    tier2_rate_zar: 0.05,
    tier1_rate_usd: 0.0045,
    tier2_rate_usd: 0.00275,
};

/**
 * SQLite-backed Durable Object providing strictly atomic RPM rate-limiting,
 * monthly/weekly quota reservation & reconciliation, prepaid credit wallets,
 * Pay-As-You-Go metering, and per-IP admin brute-force lockouts.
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
            CREATE TABLE IF NOT EXISTS credit_wallet (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                balance INTEGER NOT NULL,
                lifetime_added INTEGER NOT NULL DEFAULT 0,
                lifetime_used INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT
            );
            CREATE TABLE IF NOT EXISTS claim_state (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                claimed INTEGER NOT NULL DEFAULT 0,
                pin_fails INTEGER NOT NULL DEFAULT 0
            );
        `);
        this._initialized = true;
    }

    _getOrSeedUsage(periodKey, seedUsed = 0) {
        const rows = this.sql
            .exec('SELECT used FROM monthly_quota WHERE month_key = ?', periodKey)
            .toArray();
        if (rows.length > 0) {
            return Number(rows[0].used || 0);
        }
        const initial = Math.max(0, Math.floor(Number(seedUsed || 0)));
        this.sql.exec(
            'INSERT INTO monthly_quota (month_key, used) VALUES (?, ?)',
            periodKey,
            initial
        );
        return initial;
    }

    _getCreditWallet() {
        const rows = this.sql
            .exec('SELECT balance, lifetime_added, lifetime_used, updated_at FROM credit_wallet WHERE id = 1')
            .toArray();
        if (rows.length === 0) {
            return { balance: 0, lifetime_added: 0, lifetime_used: 0, updated_at: null };
        }
        const r = rows[0];
        return {
            balance: Math.max(0, Number(r.balance || 0)),
            lifetime_added: Math.max(0, Number(r.lifetime_added || 0)),
            lifetime_used: Math.max(0, Number(r.lifetime_used || 0)),
            updated_at: r.updated_at || null,
        };
    }

    _upsertCreditWallet(balance, lifetimeAdded, lifetimeUsed) {
        const nowIso = new Date().toISOString();
        this.sql.exec(
            `INSERT INTO credit_wallet (id, balance, lifetime_added, lifetime_used, updated_at)
             VALUES (1, ?, ?, ?, ?)
             ON CONFLICT(id) DO UPDATE SET
               balance = excluded.balance,
               lifetime_added = excluded.lifetime_added,
               lifetime_used = excluded.lifetime_used,
               updated_at = excluded.updated_at`,
            Math.max(0, Math.floor(balance)),
            Math.max(0, Math.floor(lifetimeAdded)),
            Math.max(0, Math.floor(lifetimeUsed)),
            nowIso
        );
    }

    async fetch(request) {
        this._init();
        const url = new URL(request.url);
        const path = url.pathname;

        if (path === '/consume' && request.method === 'POST') {
            const body = await request.json();
            const minuteKey = String(body.minute_key || '');
            const rpmLimit = Math.max(1, Number(body.rpm || 1));
            const billingMode = String(body.billing_mode || 'monthly').toLowerCase();
            const periodKey = String(body.period_key || body.month_key || '');
            const periodQuota = Number(body.period_quota ?? body.monthly_quota ?? -1);
            const requestedCount = Math.max(0, Math.floor(Number(body.requested_count || 0)));
            const seedUsed = Number(body.seed_used || 0);
            const allowCreditOverage = body.allow_credit_overage !== false;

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

            const curUsed = periodKey ? this._getOrSeedUsage(periodKey, seedUsed) : 0;
            const wallet = this._getCreditWallet();

            if (requestedCount === 0) {
                const nextRpm = curRpm + 1;
                this.sql.exec(
                    'INSERT INTO rpm_windows (minute_key, count) VALUES (?, ?) ON CONFLICT(minute_key) DO UPDATE SET count = excluded.count',
                    minuteKey,
                    nextRpm
                );
                return Response.json({
                    allowed: true,
                    rpm_limit: rpmLimit,
                    rpm_remaining: Math.max(0, rpmLimit - nextRpm),
                    used: curUsed,
                    credits_balance: wallet.balance,
                    charged_quota: 0,
                    charged_credits: 0,
                });
            }

            let chargedQuota = 0;
            let chargedCredits = 0;

            if (billingMode === 'credits') {
                if (wallet.balance < requestedCount) {
                    return Response.json({
                        allowed: false,
                        reason: 'insufficient_credits',
                        rpm_limit: rpmLimit,
                        rpm_remaining: Math.max(0, rpmLimit - curRpm),
                        credits_balance: wallet.balance,
                        required: requestedCount,
                        used: curUsed,
                    });
                }
                chargedQuota = requestedCount;
                chargedCredits = requestedCount;
            } else if (billingMode === 'payg') {
                if (periodQuota >= 0 && curUsed + requestedCount > periodQuota) {
                    return Response.json({
                        allowed: false,
                        reason: 'payg_cap_exceeded',
                        rpm_limit: rpmLimit,
                        rpm_remaining: Math.max(0, rpmLimit - curRpm),
                        used: curUsed,
                        remaining: Math.max(0, periodQuota - curUsed),
                        credits_balance: wallet.balance,
                    });
                }
                chargedQuota = requestedCount;
                chargedCredits = 0;
            } else {
                // 'monthly' or 'weekly'
                if (periodQuota < 0 || curUsed + requestedCount <= periodQuota) {
                    chargedQuota = requestedCount;
                    chargedCredits = 0;
                } else {
                    const remQuota = Math.max(0, periodQuota - curUsed);
                    const overflow = requestedCount - remQuota;
                    if (allowCreditOverage && wallet.balance >= overflow) {
                        chargedQuota = remQuota;
                        chargedCredits = overflow;
                    } else {
                        return Response.json({
                            allowed: false,
                            reason: 'quota_exceeded',
                            rpm_limit: rpmLimit,
                            rpm_remaining: Math.max(0, rpmLimit - curRpm),
                            used: curUsed,
                            remaining: remQuota,
                            credits_balance: wallet.balance,
                        });
                    }
                }
            }

            const nextRpm = curRpm + 1;
            this.sql.exec(
                'INSERT INTO rpm_windows (minute_key, count) VALUES (?, ?) ON CONFLICT(minute_key) DO UPDATE SET count = excluded.count',
                minuteKey,
                nextRpm
            );

            let nextUsed = curUsed;
            if (periodKey && chargedQuota > 0) {
                nextUsed = curUsed + chargedQuota;
                this.sql.exec(
                    'INSERT INTO monthly_quota (month_key, used) VALUES (?, ?) ON CONFLICT(month_key) DO UPDATE SET used = excluded.used',
                    periodKey,
                    nextUsed
                );
            }

            let nextBalance = wallet.balance;
            if (chargedCredits > 0) {
                nextBalance = Math.max(0, wallet.balance - chargedCredits);
                this._upsertCreditWallet(
                    nextBalance,
                    wallet.lifetime_added,
                    wallet.lifetime_used + chargedCredits
                );
            }

            return Response.json({
                allowed: true,
                rpm_limit: rpmLimit,
                rpm_remaining: Math.max(0, rpmLimit - nextRpm),
                used: nextUsed,
                credits_balance: nextBalance,
                charged_quota: chargedQuota,
                charged_credits: chargedCredits,
            });
        }

        if (path === '/reconcile' && request.method === 'POST') {
            const body = await request.json();
            const periodKey = String(body.period_key || body.month_key || '');
            const quotaDelta = Math.trunc(Number(body.quota_delta ?? body.delta ?? 0));
            const creditRefund = Math.trunc(Number(body.credit_refund ?? 0));

            let finalUsed = periodKey ? this._getOrSeedUsage(periodKey, 0) : 0;
            if (periodKey && quotaDelta !== 0) {
                finalUsed = Math.max(0, finalUsed + quotaDelta);
                this.sql.exec(
                    'INSERT INTO monthly_quota (month_key, used) VALUES (?, ?) ON CONFLICT(month_key) DO UPDATE SET used = excluded.used',
                    periodKey,
                    finalUsed
                );
            }

            const wallet = this._getCreditWallet();
            let finalBalance = wallet.balance;
            let finalLifetimeUsed = wallet.lifetime_used;
            if (creditRefund !== 0) {
                finalBalance = Math.max(0, wallet.balance + creditRefund);
                finalLifetimeUsed = Math.max(0, wallet.lifetime_used - creditRefund);
                this._upsertCreditWallet(finalBalance, wallet.lifetime_added, finalLifetimeUsed);
            }

            return Response.json({
                used: finalUsed,
                credits_balance: finalBalance,
                credits_lifetime_added: wallet.lifetime_added,
                credits_lifetime_used: finalLifetimeUsed,
            });
        }

        if (path === '/credits/adjust' && request.method === 'POST') {
            const body = await request.json();
            const mode = String(body.mode || 'add').toLowerCase();
            const delta = Math.trunc(Number(body.delta || 0));
            const wallet = this._getCreditWallet();

            let nextBalance = wallet.balance;
            let nextLifetimeAdded = wallet.lifetime_added;
            if (mode === 'set') {
                nextBalance = Math.max(0, delta);
                if (nextBalance > wallet.balance) {
                    nextLifetimeAdded += nextBalance - wallet.balance;
                }
            } else {
                nextBalance = Math.max(0, wallet.balance + delta);
                if (delta > 0) {
                    nextLifetimeAdded += delta;
                }
            }

            this._upsertCreditWallet(nextBalance, nextLifetimeAdded, wallet.lifetime_used);
            return Response.json({
                credits_balance: nextBalance,
                credits_lifetime_added: nextLifetimeAdded,
                credits_lifetime_used: wallet.lifetime_used,
            });
        }

        if ((path === '/usage' || path === '/state') && request.method === 'GET') {
            const periodKey = String(url.searchParams.get('period_key') || url.searchParams.get('month_key') || '');
            const seedUsed = Number(url.searchParams.get('seed_used') || 0);
            const used = periodKey ? this._getOrSeedUsage(periodKey, seedUsed) : 0;
            const wallet = this._getCreditWallet();
            return Response.json({
                used,
                credits_balance: wallet.balance,
                credits_lifetime_added: wallet.lifetime_added,
                credits_lifetime_used: wallet.lifetime_used,
            });
        }

        if (path === '/reset' && request.method === 'POST') {
            const body = await request.json();
            const periodKey = String(body.period_key || body.month_key || '');
            if (periodKey) {
                this.sql.exec('DELETE FROM monthly_quota WHERE month_key = ?', periodKey);
            } else {
                this.sql.exec('DELETE FROM monthly_quota');
                this.sql.exec('DELETE FROM rpm_windows');
            }
            if (body.reset_credits === true) {
                this.sql.exec('DELETE FROM credit_wallet');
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

        if (path === '/claim-burn' && request.method === 'POST') {
            const rows = this.sql.exec('SELECT claimed FROM claim_state WHERE id = 1').toArray();
            if (rows.length > 0 && Number(rows[0].claimed) === 1) {
                return Response.json({ burned: false });
            }
            this.sql.exec(
                'INSERT INTO claim_state (id, claimed, pin_fails) VALUES (1, 1, 0) ON CONFLICT(id) DO UPDATE SET claimed = 1'
            );
            return Response.json({ burned: true });
        }

        if (path === '/claim-pin-fail' && request.method === 'POST') {
            let body = {};
            try { body = await request.json(); } catch (_) {}
            const maxFails = Math.max(1, Number(body.max_failures || CLAIM_PIN_MAX_FAILURES));
            const rows = this.sql.exec('SELECT claimed, pin_fails FROM claim_state WHERE id = 1').toArray();
            if (rows.length > 0 && Number(rows[0].claimed) === 1) {
                return Response.json({ locked: true, fails: Number(rows[0].pin_fails || maxFails), remaining_attempts: 0 });
            }
            const nextFails = (rows.length > 0 ? Number(rows[0].pin_fails || 0) : 0) + 1;
            const locked = nextFails >= maxFails;
            this.sql.exec(
                'INSERT INTO claim_state (id, claimed, pin_fails) VALUES (1, ?, ?) ON CONFLICT(id) DO UPDATE SET claimed = excluded.claimed, pin_fails = excluded.pin_fails',
                locked ? 1 : 0,
                nextFails
            );
            return Response.json({ locked, fails: nextFails, remaining_attempts: Math.max(0, maxFails - nextFails) });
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
            : 'X-DTech-Gateway, X-DTech-Cache, X-Plan, X-Billing-Mode, X-Quota-Period, X-Quota-Limit, X-Quota-Used, X-Quota-Remaining, X-Credits-Balance, X-Credits-Charged, X-RateLimit-Limit, X-RateLimit-Remaining, Retry-After',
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

function getDayKey(now = new Date()) {
    return now.toISOString().slice(0, 10);
}

export function getIsoWeekKey(now = new Date()) {
    const d = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate()));
    const dayNum = d.getUTCDay() || 7;
    d.setUTCDate(d.getUTCDate() + 4 - dayNum);
    const yearStart = new Date(Date.UTC(d.getUTCFullYear(), 0, 1));
    const weekNo = Math.ceil((((d - yearStart) / 86400000) + 1) / 7);
    return `${d.getUTCFullYear()}-W${String(weekNo).padStart(2, '0')}`;
}

function getPeriodKeyForMode(billingMode, now = new Date()) {
    return billingMode === 'weekly' ? getIsoWeekKey(now) : getMonthKey(now);
}

export function calculatePaygCost(used, customRateZar = null) {
    const q = Math.max(0, Math.floor(Number(used || 0)));
    if (customRateZar !== null && customRateZar !== undefined && Number(customRateZar) >= 0) {
        const rateZar = Number(customRateZar);
        const totalZar = Number((q * rateZar).toFixed(2));
        const ratio = PAYG_PRICING.tier1_rate_usd / PAYG_PRICING.tier1_rate_zar;
        return {
            questions_used: q,
            tier: 'custom',
            rate_zar: rateZar,
            tier1_questions: q,
            tier2_questions: 0,
            estimated_zar: totalZar,
            estimated_usd: Number((totalZar * ratio).toFixed(2)),
        };
    }
    const t1 = Math.min(q, PAYG_PRICING.tier1_limit);
    const t2 = Math.max(0, q - PAYG_PRICING.tier1_limit);
    const zar = t1 * PAYG_PRICING.tier1_rate_zar + t2 * PAYG_PRICING.tier2_rate_zar;
    const usd = t1 * PAYG_PRICING.tier1_rate_usd + t2 * PAYG_PRICING.tier2_rate_usd;
    return {
        questions_used: q,
        tier: t2 > 0 ? 'tiered_volume' : 'standard',
        tier1_limit: PAYG_PRICING.tier1_limit,
        tier1_rate_zar: PAYG_PRICING.tier1_rate_zar,
        tier2_rate_zar: PAYG_PRICING.tier2_rate_zar,
        tier1_questions: t1,
        tier2_questions: t2,
        estimated_zar: Number(zar.toFixed(2)),
        estimated_usd: Number(usd.toFixed(2)),
    };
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

function generateAccountId() {
    const buf = new Uint8Array(6);
    crypto.getRandomValues(buf);
    let out = 'DT-';
    for (let i = 0; i < buf.length; i++) {
        out += ACCOUNT_ID_ALPHABET[buf[i] % ACCOUNT_ID_ALPHABET.length];
    }
    return out;
}

function resolveAccountId(record, keyHash) {
    if (record && record.account_id) {
        return String(record.account_id);
    }
    return `DT-${String(keyHash || '').slice(0, 6).toUpperCase()}`;
}

function generateClaimToken() {
    const buf = new Uint8Array(32);
    crypto.getRandomValues(buf);
    return Array.from(buf)
        .map((b) => b.toString(16).padStart(2, '0'))
        .join('');
}

function generateClaimPin() {
    const buf = new Uint32Array(1);
    crypto.getRandomValues(buf);
    return String(buf[0] % 1000000).padStart(6, '0');
}

function bytesToBase64(bytes) {
    let bin = '';
    for (let i = 0; i < bytes.length; i++) {
        bin += String.fromCharCode(bytes[i]);
    }
    return btoa(bin);
}

function base64ToBytes(b64) {
    const bin = atob(String(b64 || ''));
    const out = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) {
        out[i] = bin.charCodeAt(i);
    }
    return out;
}

async function deriveClaimAesKey(claimToken) {
    const rawHash = await sha256Bytes(`dtech-claim-v1:${claimToken}`);
    return crypto.subtle.importKey('raw', rawHash, { name: 'AES-GCM' }, false, ['encrypt', 'decrypt']);
}

async function encryptClaimKey(apiKey, claimToken) {
    const key = await deriveClaimAesKey(claimToken);
    const iv = new Uint8Array(12);
    crypto.getRandomValues(iv);
    const ctBuf = await crypto.subtle.encrypt(
        { name: 'AES-GCM', iv },
        key,
        new TextEncoder().encode(String(apiKey))
    );
    return {
        ciphertext_b64: bytesToBase64(new Uint8Array(ctBuf)),
        iv_b64: bytesToBase64(iv),
    };
}

async function decryptClaimKey(ciphertextB64, ivB64, claimToken) {
    const key = await deriveClaimAesKey(claimToken);
    const iv = base64ToBytes(ivB64);
    const ct = base64ToBytes(ciphertextB64);
    const ptBuf = await crypto.subtle.decrypt({ name: 'AES-GCM', iv }, key, ct);
    return new TextDecoder().decode(ptBuf);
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
    const planSlug = record.plan in PLAN_TIERS ? record.plan : 'free';
    const tier = PLAN_TIERS[planSlug];
    const billingMode = tier.billing_mode || 'monthly';
    const rawCustom =
        record.custom_quota !== undefined && record.custom_quota !== null && record.custom_quota !== ''
            ? record.custom_quota
            : record.custom_monthly_quota;
    const periodQuota =
        rawCustom !== undefined && rawCustom !== null && rawCustom !== ''
            ? Number(rawCustom)
            : tier.period_quota;
    const allowCreditOverage =
        record.allow_credit_overage !== undefined && record.allow_credit_overage !== null
            ? Boolean(record.allow_credit_overage)
            : (billingMode === 'monthly' || billingMode === 'weekly');
    const paygRateZar =
        record.payg_rate_zar !== undefined && record.payg_rate_zar !== null && record.payg_rate_zar !== ''
            ? Number(record.payg_rate_zar)
            : null;
    return {
        plan: planSlug,
        label: tier.label,
        billing_mode: billingMode,
        period_quota: periodQuota,
        monthly_quota: periodQuota,
        max_count: tier.max_count,
        rpm: tier.rpm,
        allow_credit_overage: allowCreditOverage,
        payg_rate_zar: paygRateZar,
    };
}

function computeRemainingForTier(tier, used, creditsBalance) {
    if (tier.billing_mode === 'credits') {
        return Math.max(0, Number(creditsBalance || 0));
    }
    if (tier.period_quota < 0) {
        return -1;
    }
    return Math.max(0, tier.period_quota - Number(used || 0));
}

function buildKeyKvOptions(record) {
    if (record && record.plan === 'free' && record.expires_at) {
        const expMs = Date.parse(record.expires_at);
        if (!Number.isNaN(expMs)) {
            return { expirationTtl: Math.max(60, Math.ceil((expMs - Date.now()) / 1000)) };
        }
        return { expirationTtl: FREE_KEY_TTL_SECONDS };
    }
    return undefined;
}

function getClientIp(request) {
    return (
        request.headers.get('CF-Connecting-IP') ||
        (request.headers.get('X-Forwarded-For') || '').split(',')[0] ||
        'unknown'
    ).trim();
}

function requireDemoOrigin(request, env, corsHeaders) {
    const origin = (request.headers.get('Origin') || '').trim();
    const allowedSet = getAllowedOrigins(env, false);
    if (!origin || !allowedSet.has(origin)) {
        return errorResponse(
            'Live demo endpoints are restricted to the D-TECH Playground. Request a Sandbox key for backend REST API access.',
            403,
            'demo_origin_required',
            {},
            {},
            corsHeaders
        );
    }
    return null;
}

async function serveCachedCatalog({ env, ctx, upstreamBase, search, reqId, corsHeaders, rpmLimit, rpmRemaining }) {
    const cache = typeof caches !== 'undefined' && caches.default ? caches.default : null;
    const cacheKey = new Request(`https://internal-cache.dtech/v1/catalog${search}`, { method: 'GET' });
    if (cache) {
        const cachedResp = await cache.match(cacheKey);
        if (cachedResp) {
            const hitHeaders = new Headers(cachedResp.headers);
            Object.entries(SECURITY_HEADERS).forEach(([k, v]) => hitHeaders.set(k, v));
            Object.entries(NO_STORE_HEADERS).forEach(([k, v]) => hitHeaders.set(k, v));
            Object.entries(corsHeaders).forEach(([k, v]) => hitHeaders.set(k, v));
            hitHeaders.set('X-DTech-Cache', 'HIT');
            if (rpmLimit !== null && rpmLimit !== undefined) {
                hitHeaders.set('X-RateLimit-Limit', String(rpmLimit));
                hitHeaders.set('X-RateLimit-Remaining', String(rpmRemaining));
            }
            return new Response(cachedResp.body, { status: cachedResp.status, headers: hitHeaders });
        }
    }

    try {
        const upstreamResp = await fetchWithTimeout(
            `${upstreamBase}/v1/catalog${search}`,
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
            ...corsHeaders,
        };
        if (rpmLimit !== null && rpmLimit !== undefined) {
            outHeaders['X-RateLimit-Limit'] = String(rpmLimit);
            outHeaders['X-RateLimit-Remaining'] = String(rpmRemaining);
        }
        return new Response(bodyText, { status: upstreamResp.status, headers: outHeaders });
    } catch (err) {
        if (err && err.isTimeout) {
            return errorResponse('Catalog upstream timed out.', 504, 'gateway_timeout', {}, {}, corsHeaders);
        }
        return errorResponse(`Failed to reach catalog upstream: ${err.message}`, 502, 'upstream_unreachable', {}, {}, corsHeaders);
    }
}

function getKeyLimiterStub(env, keyHash) {
    return env.RATE_LIMITER.get(env.RATE_LIMITER.idFromName(`key:${keyHash}`));
}

async function getAuthoritativeState(env, keyHash, periodKey, fallbackCredits = 0) {
    const kvSeedRaw = env && env.API_KEYS_KV ? await env.API_KEYS_KV.get(`usage:${keyHash}:${periodKey}`) : '0';
    const seedUsed = Number(kvSeedRaw || 0);
    if (env && env.RATE_LIMITER) {
        const stub = getKeyLimiterStub(env, keyHash);
        const resp = await stub.fetch(
            `https://do/usage?period_key=${encodeURIComponent(periodKey)}&seed_used=${encodeURIComponent(String(seedUsed))}`
        );
        const data = await resp.json();
        return {
            used: Number(data.used || 0),
            credits_balance: Number(data.credits_balance ?? fallbackCredits ?? 0),
            credits_lifetime_added: Number(data.credits_lifetime_added || 0),
            credits_lifetime_used: Number(data.credits_lifetime_used || 0),
        };
    }
    return {
        used: seedUsed,
        credits_balance: Number(fallbackCredits || 0),
        credits_lifetime_added: 0,
        credits_lifetime_used: 0,
    };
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
    const periodKey = getPeriodKeyForMode(auth.tier.billing_mode, now);
    const kvSeedRaw = await env.API_KEYS_KV.get(`usage:${auth.keyHash}:${periodKey}`);
    const seedUsed = Number(kvSeedRaw || 0);

    const stub = getKeyLimiterStub(env, auth.keyHash);
    const doResp = await stub.fetch('https://do/consume', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            minute_key: minKey,
            rpm: auth.tier.rpm,
            billing_mode: auth.tier.billing_mode,
            period_key: periodKey,
            month_key: periodKey,
            period_quota: auth.tier.period_quota,
            monthly_quota: auth.tier.period_quota,
            requested_count: requestedCount,
            seed_used: seedUsed,
            allow_credit_overage: auth.tier.allow_credit_overage,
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
        if (res.reason === 'insufficient_credits') {
            const bal = Number(res.credits_balance || 0);
            return {
                ok: false,
                response: errorResponse(
                    `Insufficient prepaid credits (${bal} remaining, ${requestedCount} required). Top up credits or switch plans.`,
                    429,
                    'insufficient_credits',
                    {
                        billing_mode: 'credits',
                        plan: auth.tier.plan,
                        credits_balance: bal,
                        required: requestedCount,
                    },
                    {
                        'X-Plan': auth.tier.plan,
                        'X-Billing-Mode': 'credits',
                        'X-Quota-Period': 'credits',
                        'X-Quota-Limit': String(auth.tier.period_quota),
                        'X-Quota-Used': String(Number(res.used || 0)),
                        'X-Quota-Remaining': String(bal),
                        'X-Credits-Balance': String(bal),
                    },
                    auth.corsHeaders
                ),
            };
        }
        if (res.reason === 'payg_cap_exceeded') {
            const rem = Number(res.remaining || 0);
            const curUsed = Number(res.used || 0);
            const bal = Number(res.credits_balance || 0);
            return {
                ok: false,
                response: errorResponse(
                    `Pay-As-You-Go safety cap exceeded (${curUsed}/${auth.tier.period_quota} questions used in ${periodKey}, ${rem} remaining).`,
                    429,
                    'payg_cap_exceeded',
                    {
                        billing_mode: 'payg',
                        period: periodKey,
                        plan: auth.tier.plan,
                        period_quota: auth.tier.period_quota,
                        used: curUsed,
                        remaining: rem,
                    },
                    {
                        'X-Plan': auth.tier.plan,
                        'X-Billing-Mode': 'payg',
                        'X-Quota-Period': periodKey,
                        'X-Quota-Limit': String(auth.tier.period_quota),
                        'X-Quota-Used': String(curUsed),
                        'X-Quota-Remaining': String(rem),
                        'X-Credits-Balance': String(bal),
                    },
                    auth.corsHeaders
                ),
            };
        }
        const rem = Number(res.remaining || 0);
        const curUsed = Number(res.used || 0);
        const bal = Number(res.credits_balance || 0);
        const periodWord = auth.tier.billing_mode === 'weekly' ? 'Weekly' : 'Monthly';
        return {
            ok: false,
            response: errorResponse(
                `${periodWord} quota exceeded (${curUsed}/${auth.tier.period_quota} questions used in ${periodKey}, ${rem} remaining, ${bal} overage credits available).`,
                429,
                'quota_exceeded',
                {
                    billing_mode: auth.tier.billing_mode,
                    period: periodKey,
                    plan: auth.tier.plan,
                    period_quota: auth.tier.period_quota,
                    monthly_quota: auth.tier.period_quota,
                    used: curUsed,
                    remaining: rem,
                    credits_balance: bal,
                },
                {
                    'X-Plan': auth.tier.plan,
                    'X-Billing-Mode': auth.tier.billing_mode,
                    'X-Quota-Period': periodKey,
                    'X-Quota-Limit': String(auth.tier.period_quota),
                    'X-Quota-Used': String(curUsed),
                    'X-Quota-Remaining': String(rem),
                    'X-Credits-Balance': String(bal),
                },
                auth.corsHeaders
            ),
        };
    }

    return {
        ok: true,
        periodKey,
        monthKey: periodKey,
        rpmRemaining: Number(res.rpm_remaining ?? 0),
        reservedUsed: Number(res.used ?? 0),
        creditsBalance: Number(res.credits_balance ?? 0),
        chargedQuota: Number(res.charged_quota ?? requestedCount),
        chargedCredits: Number(res.charged_credits ?? 0),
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
    const now = new Date();
    const monthKey = getMonthKey(now);
    const weekKey = getIsoWeekKey(now);

    if (path === '/v1/admin/plans' && request.method === 'GET') {
        return adminJson({
            plans: PLAN_TIERS,
            credit_packs: CREDIT_PACKS,
            payg_pricing: PAYG_PRICING,
        });
    }

    if (path === '/v1/admin/keys' && request.method === 'GET') {
        const listed = await listAllKeyRecords(env.API_KEYS_KV);
        const rows = await Promise.all(
            listed.map(async (entry) => {
                const keyHash = entry.name.slice(4);
                const rec = await env.API_KEYS_KV.get(entry.name, { type: 'json' });
                if (!rec) return null;
                const tier = resolveTierConfig(rec);
                const periodKey = getPeriodKeyForMode(tier.billing_mode, now);
                const state = await getAuthoritativeState(env, keyHash, periodKey, rec.credits_mirror || 0);
                const remaining = computeRemainingForTier(tier, state.used, state.credits_balance);
                const payg = tier.billing_mode === 'payg'
                    ? calculatePaygCost(state.used, tier.payg_rate_zar)
                    : null;
                return {
                    account_id: resolveAccountId(rec, keyHash),
                    key_hash: keyHash,
                    key_prefix: rec.key_prefix,
                    owner_name: rec.owner_name,
                    owner_email: rec.owner_email || null,
                    plan: tier.plan,
                    plan_label: tier.label,
                    billing_mode: tier.billing_mode,
                    active: rec.active !== false,
                    period_quota: tier.period_quota,
                    monthly_quota: tier.monthly_quota,
                    custom_quota: rec.custom_quota ?? rec.custom_monthly_quota ?? null,
                    custom_monthly_quota: rec.custom_monthly_quota ?? rec.custom_quota ?? null,
                    allow_credit_overage: tier.allow_credit_overage,
                    payg_rate_zar: tier.payg_rate_zar,
                    max_count_per_request: tier.max_count,
                    rate_limit_per_min: tier.rpm,
                    used: state.used,
                    remaining,
                    credits_balance: state.credits_balance,
                    credits_lifetime_added: state.credits_lifetime_added,
                    credits_lifetime_used: state.credits_lifetime_used,
                    last_credit_note: rec.last_credit_note || null,
                    payg,
                    period: periodKey,
                    created_at: rec.created_at,
                    expires_at: rec.expires_at || null,
                };
            })
        );
        const items = rows.filter(Boolean).sort((a, b) => String(b.created_at).localeCompare(String(a.created_at)));
        const totalCreditsOutstanding = items.reduce((acc, k) => acc + Number(k.credits_balance || 0), 0);
        const totalPaygEstZar = Number(
            items.reduce((acc, k) => acc + (k.payg ? Number(k.payg.estimated_zar || 0) : 0), 0).toFixed(2)
        );
        return adminJson({
            period: monthKey,
            week_period: weekKey,
            total: items.length,
            total_credits_outstanding: totalCreditsOutstanding,
            total_payg_est_zar: totalPaygEstZar,
            keys: items,
        });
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

        const rawCustomQuota =
            body.custom_quota !== undefined && body.custom_quota !== null && body.custom_quota !== ''
                ? body.custom_quota
                : body.custom_monthly_quota;
        let customQuota = null;
        if (rawCustomQuota !== undefined && rawCustomQuota !== null && rawCustomQuota !== '') {
            customQuota = Number(rawCustomQuota);
            if (!Number.isInteger(customQuota) || customQuota < -1) {
                return adminError("'custom_quota' must be an integer >= -1.", 400, 'invalid_quota');
            }
        }

        let initialCredits = 0;
        if (body.initial_credits !== undefined && body.initial_credits !== null && body.initial_credits !== '') {
            initialCredits = Number(body.initial_credits);
            if (!Number.isInteger(initialCredits) || initialCredits < 0) {
                return adminError("'initial_credits' must be an integer >= 0.", 400, 'invalid_credit_delta');
            }
        }

        let paygRateZar = null;
        if (body.payg_rate_zar !== undefined && body.payg_rate_zar !== null && body.payg_rate_zar !== '') {
            paygRateZar = Number(body.payg_rate_zar);
            if (!Number.isFinite(paygRateZar) || paygRateZar < 0) {
                return adminError("'payg_rate_zar' must be a number >= 0.", 400, 'invalid_payg_rate');
            }
        }

        const billingMode = PLAN_TIERS[plan].billing_mode || 'monthly';
        const allowCreditOverage =
            body.allow_credit_overage !== undefined
                ? Boolean(body.allow_credit_overage)
                : (billingMode === 'monthly' || billingMode === 'weekly');

        const apiKey = generateApiKey();
        const keyHash = await sha256Hex(apiKey);
        const accountId = generateAccountId();
        let expiresAt = body.expires_at ? String(body.expires_at).trim() : null;
        let autoExpires = false;
        if (plan === 'free' && !expiresAt) {
            expiresAt = new Date(Date.now() + FREE_KEY_TTL_SECONDS * 1000).toISOString();
            autoExpires = true;
        }
        const record = {
            account_id: accountId,
            key_hash: keyHash,
            key_prefix: `${apiKey.slice(0, 15)}...`,
            owner_name: ownerName,
            owner_email: body.owner_email ? String(body.owner_email).trim() : null,
            plan,
            custom_quota: customQuota,
            custom_monthly_quota: customQuota,
            allow_credit_overage: allowCreditOverage,
            payg_rate_zar: paygRateZar,
            credits_mirror: initialCredits,
            last_credit_note: initialCredits > 0 ? (body.credit_note ? String(body.credit_note).trim() : 'Initial grant') : null,
            active: true,
            auto_expires: autoExpires,
            created_at: new Date().toISOString(),
            expires_at: expiresAt,
        };

        await env.API_KEYS_KV.put(`key:${keyHash}`, JSON.stringify(record), buildKeyKvOptions(record));

        let creditsBalance = initialCredits;
        let creditsLifetimeAdded = initialCredits;
        let creditsLifetimeUsed = 0;
        if (initialCredits > 0 && env.RATE_LIMITER) {
            const stub = getKeyLimiterStub(env, keyHash);
            const cResp = await stub.fetch('https://do/credits/adjust', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ delta: initialCredits, mode: 'add' }),
            });
            const cData = await cResp.json();
            creditsBalance = Number(cData.credits_balance ?? initialCredits);
            creditsLifetimeAdded = Number(cData.credits_lifetime_added ?? initialCredits);
            creditsLifetimeUsed = Number(cData.credits_lifetime_used ?? 0);
        }

        const tier = resolveTierConfig(record);

        let claimUrl = null;
        let claimPin = null;
        let claimExpiresAt = null;
        if (body.create_claim_link !== false) {
            const claimToken = generateClaimToken();
            const claimHash = await sha256Hex(claimToken);
            const requiresPin = body.require_claim_pin === true;
            claimPin = requiresPin ? generateClaimPin() : null;
            const pinHash = claimPin ? await sha256Hex(`${claimToken}:${claimPin}`) : null;
            const encrypted = await encryptClaimKey(apiKey, claimToken);
            claimExpiresAt = new Date(Date.now() + CLAIM_TTL_SECONDS * 1000).toISOString();
            const claimRecord = {
                account_id: accountId,
                owner_name: ownerName,
                key_prefix: record.key_prefix,
                plan: tier.plan,
                plan_label: tier.label,
                billing_mode: tier.billing_mode,
                period_quota: tier.period_quota,
                credits_balance: creditsBalance,
                expires_at: record.expires_at,
                requires_pin: requiresPin,
                pin_hash: pinHash,
                ciphertext_b64: encrypted.ciphertext_b64,
                iv_b64: encrypted.iv_b64,
                claim_expires_at: claimExpiresAt,
            };
            await env.API_KEYS_KV.put(`claim:${claimHash}`, JSON.stringify(claimRecord), { expirationTtl: CLAIM_TTL_SECONDS });
            claimUrl = `${CLAIM_PORTAL_URL}?t=${claimToken}`;
        }

        return adminJson(
            {
                message: 'API key created. Store api_key securely — it will not be shown again.',
                api_key: apiKey,
                key_hash: keyHash,
                ...record,
                claim_url: claimUrl,
                claim_pin: claimPin,
                claim_expires_at: claimExpiresAt,
                plan_label: tier.label,
                billing_mode: tier.billing_mode,
                period_quota: tier.period_quota,
                monthly_quota: tier.monthly_quota,
                credits_balance: creditsBalance,
                credits_lifetime_added: creditsLifetimeAdded,
                credits_lifetime_used: creditsLifetimeUsed,
                max_count_per_request: tier.max_count,
                rate_limit_per_min: tier.rpm,
            },
            201
        );
    }

    if (path === '/v1/admin/keys/credits' && request.method === 'POST') {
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

        let packSlug = null;
        let adjustMode = 'add';
        let creditDelta = 0;
        if (body.pack !== undefined && body.pack !== null && body.pack !== '') {
            packSlug = String(body.pack).trim().toLowerCase();
            if (!(packSlug in CREDIT_PACKS)) {
                return adminError(
                    `Invalid credit pack '${packSlug}'. Choose one of: ${Object.keys(CREDIT_PACKS).join(', ')}.`,
                    400,
                    'invalid_credit_pack'
                );
            }
            creditDelta = CREDIT_PACKS[packSlug].credits;
            adjustMode = 'add';
        } else if (body.delta !== undefined && body.delta !== null && body.delta !== '') {
            const parsedDelta = Number(body.delta);
            if (!Number.isInteger(parsedDelta)) {
                return adminError("'delta' must be an integer.", 400, 'invalid_credit_delta');
            }
            adjustMode = String(body.mode || 'add').trim().toLowerCase() === 'set' ? 'set' : 'add';
            if (adjustMode === 'set' && parsedDelta < 0) {
                return adminError("'delta' must be >= 0 when mode is 'set'.", 400, 'invalid_credit_delta');
            }
            creditDelta = parsedDelta;
        } else {
            return adminError("Specify either 'pack' or integer 'delta'.", 400, 'missing_credit_amount');
        }

        if (!env.RATE_LIMITER) {
            return adminError('Rate limiter service unavailable for credit wallet updates.', 503, 'rate_limiter_unavailable');
        }
        const stub = getKeyLimiterStub(env, keyHash);
        const cResp = await stub.fetch('https://do/credits/adjust', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ delta: creditDelta, mode: adjustMode }),
        });
        const result = await cResp.json();

        existing.credits_mirror = Number(result.credits_balance || 0);
        if (body.note !== undefined) {
            existing.last_credit_note = String(body.note).trim() || null;
        } else if (packSlug) {
            existing.last_credit_note = `Top-up: ${CREDIT_PACKS[packSlug].label}`;
        }
        existing.updated_at = new Date().toISOString();
        await env.API_KEYS_KV.put(`key:${keyHash}`, JSON.stringify(existing), buildKeyKvOptions(existing));

        return adminJson({
            key_hash: keyHash,
            pack: packSlug,
            mode: adjustMode,
            delta: creditDelta,
            note: existing.last_credit_note || null,
            credits_balance: Number(result.credits_balance || 0),
            credits_lifetime_added: Number(result.credits_lifetime_added || 0),
            credits_lifetime_used: Number(result.credits_lifetime_used || 0),
        });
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

        const prevPlan = existing.plan;
        const wasAutoExpires = existing.auto_expires === true;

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
        const rawCustomQuota = body.custom_quota !== undefined ? body.custom_quota : body.custom_monthly_quota;
        if (rawCustomQuota !== undefined) {
            if (rawCustomQuota === null || rawCustomQuota === '') {
                existing.custom_quota = null;
                existing.custom_monthly_quota = null;
            } else {
                const parsedCustom = Number(rawCustomQuota);
                if (!Number.isInteger(parsedCustom) || parsedCustom < -1) {
                    return adminError("'custom_quota' must be an integer >= -1.", 400, 'invalid_quota');
                }
                existing.custom_quota = parsedCustom;
                existing.custom_monthly_quota = parsedCustom;
            }
        }
        if (body.allow_credit_overage !== undefined) {
            existing.allow_credit_overage = Boolean(body.allow_credit_overage);
        }
        if (body.payg_rate_zar !== undefined) {
            if (body.payg_rate_zar === null || body.payg_rate_zar === '') {
                existing.payg_rate_zar = null;
            } else {
                const parsedRate = Number(body.payg_rate_zar);
                if (!Number.isFinite(parsedRate) || parsedRate < 0) {
                    return adminError("'payg_rate_zar' must be a number >= 0.", 400, 'invalid_payg_rate');
                }
                existing.payg_rate_zar = parsedRate;
            }
        }
        if (body.expires_at !== undefined) {
            existing.expires_at = body.expires_at ? String(body.expires_at).trim() : null;
            existing.auto_expires = false;
        } else if (prevPlan === 'free' && existing.plan !== 'free' && wasAutoExpires) {
            existing.expires_at = null;
            existing.auto_expires = false;
        } else if (existing.plan === 'free' && !existing.expires_at) {
            existing.expires_at = new Date(Date.now() + FREE_KEY_TTL_SECONDS * 1000).toISOString();
            existing.auto_expires = true;
        }
        existing.updated_at = new Date().toISOString();
        await env.API_KEYS_KV.put(`key:${keyHash}`, JSON.stringify(existing), buildKeyKvOptions(existing));

        const tier = resolveTierConfig(existing);
        const periodKey = getPeriodKeyForMode(tier.billing_mode, now);

        if (body.reset_usage === true) {
            await env.API_KEYS_KV.delete(`usage:${keyHash}:${periodKey}`);
            if (env.RATE_LIMITER) {
                const stub = getKeyLimiterStub(env, keyHash);
                await stub.fetch('https://do/reset', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ period_key: periodKey }),
                });
            }
        }

        const state = await getAuthoritativeState(env, keyHash, periodKey, existing.credits_mirror || 0);
        const remaining = computeRemainingForTier(tier, state.used, state.credits_balance);
        const payg = tier.billing_mode === 'payg'
            ? calculatePaygCost(state.used, tier.payg_rate_zar)
            : null;
        return adminJson({
            key_hash: keyHash,
            account_id: resolveAccountId(existing, keyHash),
            ...existing,
            plan_label: tier.label,
            billing_mode: tier.billing_mode,
            period_quota: tier.period_quota,
            monthly_quota: tier.monthly_quota,
            used: state.used,
            remaining,
            credits_balance: state.credits_balance,
            credits_lifetime_added: state.credits_lifetime_added,
            credits_lifetime_used: state.credits_lifetime_used,
            payg,
            period: periodKey,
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
            env.API_KEYS_KV.delete(`usage:${keyHash}:${weekKey}`),
        ];
        if (env.RATE_LIMITER) {
            ops.push(
                getKeyLimiterStub(env, keyHash).fetch('https://do/reset', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ reset_credits: true }),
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
            const periodKey = getPeriodKeyForMode(auth.tier.billing_mode);
            const state = await getAuthoritativeState(env, auth.keyHash, periodKey, auth.record.credits_mirror || 0);
            const remaining = computeRemainingForTier(auth.tier, state.used, state.credits_balance);
            const payg = auth.tier.billing_mode === 'payg'
                ? calculatePaygCost(state.used, auth.tier.payg_rate_zar)
                : null;
            return jsonResponse(
                {
                    auth_required: true,
                    account_id: resolveAccountId(auth.record, auth.keyHash),
                    key_prefix: auth.record.key_prefix,
                    owner_name: auth.record.owner_name,
                    plan: auth.tier.plan,
                    plan_label: auth.tier.label,
                    billing_mode: auth.tier.billing_mode,
                    active: auth.record.active !== false,
                    expires_at: auth.record.expires_at || null,
                    period: periodKey,
                    period_quota: auth.tier.period_quota,
                    monthly_quota: auth.tier.monthly_quota,
                    used: state.used,
                    remaining,
                    credits_balance: state.credits_balance,
                    credits_lifetime_added: state.credits_lifetime_added,
                    credits_lifetime_used: state.credits_lifetime_used,
                    allow_credit_overage: auth.tier.allow_credit_overage,
                    payg,
                    max_count_per_request: auth.tier.max_count,
                    rate_limit_per_min: auth.tier.rpm,
                },
                200,
                NO_STORE_HEADERS,
                cors.headers
            );
        }

        // 2b. Encrypted Burn-After-Reading Claim Links (/v1/claim/info & /v1/claim)
        if ((path === '/v1/claim/info' || path === '/v1/claim') && request.method === 'POST') {
            if (!env || !env.API_KEYS_KV) {
                return errorResponse('Claim service is temporarily unavailable.', 503, 'claim_unavailable', {}, {}, cors.headers);
            }
            let body;
            try {
                body = await request.json();
            } catch (_) {
                return errorResponse('Invalid JSON body.', 400, 'invalid_json', {}, {}, cors.headers);
            }
            const token = String(body?.token || '').trim();
            if (!token || token.length < 16) {
                return errorResponse('Invalid claim token format.', 400, 'invalid_claim_token', {}, {}, cors.headers);
            }

            const claimHash = await sha256Hex(token);
            const kvKey = `claim:${claimHash}`;
            const claimRec = await env.API_KEYS_KV.get(kvKey, { type: 'json' });
            if (!claimRec || (claimRec.claim_expires_at && Date.now() > Date.parse(claimRec.claim_expires_at))) {
                if (claimRec) {
                    await env.API_KEYS_KV.delete(kvKey);
                }
                return errorResponse(
                    'This claim link is invalid, expired, or has already been revealed.',
                    404,
                    'claim_not_found_or_used',
                    {},
                    {},
                    cors.headers
                );
            }

            if (path === '/v1/claim/info') {
                return jsonResponse(
                    {
                        valid: true,
                        account_id: claimRec.account_id,
                        owner_name: claimRec.owner_name,
                        key_prefix: claimRec.key_prefix,
                        plan: claimRec.plan,
                        plan_label: claimRec.plan_label,
                        billing_mode: claimRec.billing_mode,
                        period_quota: claimRec.period_quota,
                        credits_balance: claimRec.credits_balance,
                        expires_at: claimRec.expires_at || null,
                        requires_pin: Boolean(claimRec.requires_pin),
                        claim_expires_at: claimRec.claim_expires_at,
                    },
                    200,
                    NO_STORE_HEADERS,
                    cors.headers
                );
            }

            const claimStub = env.RATE_LIMITER
                ? env.RATE_LIMITER.get(env.RATE_LIMITER.idFromName(`claim:${claimHash}`))
                : null;

            if (claimRec.requires_pin) {
                const providedPin = String(body?.pin || '').trim();
                const providedHash = providedPin ? await sha256Hex(`${token}:${providedPin}`) : '';
                const pinOk = Boolean(providedPin && claimRec.pin_hash && await timingSafeEqualAsync(providedHash, claimRec.pin_hash));
                if (!pinOk) {
                    if (claimStub) {
                        const failRes = await (
                            await claimStub.fetch('https://do/claim-pin-fail', {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({ max_failures: CLAIM_PIN_MAX_FAILURES }),
                            })
                        ).json();
                        if (failRes.locked) {
                            await env.API_KEYS_KV.delete(kvKey);
                            return errorResponse(
                                'Too many incorrect PIN attempts. This claim link has been destroyed for security.',
                                403,
                                'claim_locked',
                                {},
                                {},
                                cors.headers
                            );
                        }
                        return errorResponse(
                            `Incorrect PIN. ${failRes.remaining_attempts} attempt(s) remaining before this link self-destructs.`,
                            403,
                            'invalid_claim_pin',
                            { remaining_attempts: failRes.remaining_attempts },
                            {},
                            cors.headers
                        );
                    }
                    return errorResponse('Incorrect PIN.', 403, 'invalid_claim_pin', {}, {}, cors.headers);
                }
            }

            if (claimStub) {
                const burnRes = await (await claimStub.fetch('https://do/claim-burn', { method: 'POST' })).json();
                if (!burnRes.burned) {
                    await env.API_KEYS_KV.delete(kvKey);
                    return errorResponse(
                        'This claim link has already been used.',
                        404,
                        'claim_not_found_or_used',
                        {},
                        {},
                        cors.headers
                    );
                }
            }

            await env.API_KEYS_KV.delete(kvKey);

            let apiKey;
            try {
                apiKey = await decryptClaimKey(claimRec.ciphertext_b64, claimRec.iv_b64, token);
            } catch (_) {
                return errorResponse('Failed to decrypt claimed API key.', 500, 'claim_decrypt_failed', {}, {}, cors.headers);
            }

            return jsonResponse(
                {
                    api_key: apiKey,
                    account_id: claimRec.account_id,
                    owner_name: claimRec.owner_name,
                    key_prefix: claimRec.key_prefix,
                    plan: claimRec.plan,
                    plan_label: claimRec.plan_label,
                    billing_mode: claimRec.billing_mode,
                    period_quota: claimRec.period_quota,
                    credits_balance: claimRec.credits_balance,
                    expires_at: claimRec.expires_at || null,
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

        // 3b. Strict Origin-locked Instant Live Demo (/v1/demo/catalog & /v1/demo)
        if ((path === '/v1/demo/catalog' || path === '/v1/demo') && request.method === 'GET') {
            const originErr = requireDemoOrigin(request, env, cors.headers);
            if (originErr) {
                return originErr;
            }
            if (!env || !env.RATE_LIMITER) {
                return errorResponse('Rate limiter service is temporarily unavailable.', 503, 'rate_limiter_unavailable', {}, {}, cors.headers);
            }
            const ipHash = await sha256Hex(getClientIp(request));
            const demoStub = env.RATE_LIMITER.get(env.RATE_LIMITER.idFromName(`demo_ip:${ipHash}`));
            const now = new Date();
            const minKey = getMinuteKey(now);
            const dayKey = getDayKey(now);

            if (path === '/v1/demo/catalog') {
                const rlData = await (
                    await demoStub.fetch('https://do/consume', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            minute_key: minKey,
                            rpm: DEMO_RPM,
                            billing_mode: 'monthly',
                            period_key: dayKey,
                            month_key: dayKey,
                            period_quota: DEMO_DAILY_QUOTA,
                            monthly_quota: DEMO_DAILY_QUOTA,
                            requested_count: 0,
                            seed_used: 0,
                            allow_credit_overage: false,
                        }),
                    })
                ).json();
                if (!rlData.allowed) {
                    return errorResponse(
                        `Demo rate limit exceeded (${DEMO_RPM} requests/minute). Please retry shortly.`,
                        429,
                        'rate_limited',
                        { limit_per_minute: DEMO_RPM },
                        { 'Retry-After': '60', 'X-RateLimit-Limit': String(DEMO_RPM), 'X-RateLimit-Remaining': '0' },
                        cors.headers
                    );
                }
                return serveCachedCatalog({
                    env,
                    ctx,
                    upstreamBase,
                    search: url.search,
                    reqId,
                    corsHeaders: cors.headers,
                    rpmLimit: DEMO_RPM,
                    rpmRemaining: Number(rlData.rpm_remaining ?? 0),
                });
            }

            const params = Object.fromEntries(url.searchParams.entries());
            const paramErr = validateQuestionParams(params);
            if (paramErr) {
                return errorResponse(paramErr, 400, 'invalid_parameters', {}, {}, cors.headers);
            }
            const requestedCount = params.count !== undefined && params.count !== '' ? Number(params.count) : 3;
            if (requestedCount > DEMO_MAX_COUNT) {
                return errorResponse(
                    `Live demo is capped at ${DEMO_MAX_COUNT} questions per request. Request a free 48-hour Sandbox key for up to 25 per request.`,
                    400,
                    'demo_count_limit_exceeded',
                    { max_count_per_request: DEMO_MAX_COUNT },
                    {},
                    cors.headers
                );
            }

            const safeQs = new URLSearchParams({
                grade: String(params.grade),
                subject: String(params.subject),
                topic: String(params.topic || 'all'),
                difficulty: String(params.difficulty || 'mixed'),
                count: String(requestedCount),
                mode: String(params.mode || 'mcq'),
                diagrams: String(params.diagrams || 'svg'),
                fresh: 'false',
            });
            if (params.subtopic) {
                safeQs.set('subtopic', String(params.subtopic).slice(0, 80));
            }
            if (params.seed !== undefined && params.seed !== '' && Number.isInteger(Number(params.seed))) {
                safeQs.set('seed', String(Number(params.seed)));
            }

            const rlRes = await (
                await demoStub.fetch('https://do/consume', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        minute_key: minKey,
                        rpm: DEMO_RPM,
                        billing_mode: 'monthly',
                        period_key: dayKey,
                        month_key: dayKey,
                        period_quota: DEMO_DAILY_QUOTA,
                        monthly_quota: DEMO_DAILY_QUOTA,
                        requested_count: requestedCount,
                        seed_used: 0,
                        allow_credit_overage: false,
                    }),
                })
            ).json();

            if (!rlRes.allowed) {
                if (rlRes.reason === 'rate_limited') {
                    return errorResponse(
                        `Demo rate limit exceeded (${DEMO_RPM} requests/minute). Please retry shortly.`,
                        429,
                        'rate_limited',
                        { limit_per_minute: DEMO_RPM },
                        { 'Retry-After': '60', 'X-RateLimit-Limit': String(DEMO_RPM), 'X-RateLimit-Remaining': '0' },
                        cors.headers
                    );
                }
                const rem = Number(rlRes.remaining || 0);
                const curUsed = Number(rlRes.used || 0);
                return errorResponse(
                    `Daily Playground demo limit reached (${curUsed}/${DEMO_DAILY_QUOTA} questions used today, ${rem} remaining). Request a free 48-hour Sandbox key (500 Qs) or upgrade at quiz-api.dtech-services.co.za/pricing.`,
                    429,
                    'demo_quota_exceeded',
                    {
                        billing_mode: 'demo',
                        period: dayKey,
                        plan: 'demo',
                        daily_quota: DEMO_DAILY_QUOTA,
                        used: curUsed,
                        remaining: rem,
                    },
                    {
                        'X-Plan': 'demo',
                        'X-Billing-Mode': 'demo',
                        'X-Quota-Period': dayKey,
                        'X-Quota-Limit': String(DEMO_DAILY_QUOTA),
                        'X-Quota-Used': String(curUsed),
                        'X-Quota-Remaining': String(rem),
                    },
                    cors.headers
                );
            }

            const rpmRemaining = Number(rlRes.rpm_remaining ?? 0);
            let reservedUsed = Number(rlRes.used ?? requestedCount);
            const reconcileDemo = async (quotaDelta) => {
                if (quotaDelta === 0) return reservedUsed;
                const d = await (
                    await demoStub.fetch('https://do/reconcile', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ period_key: dayKey, month_key: dayKey, quota_delta: quotaDelta }),
                    })
                ).json();
                return Number(d.used || 0);
            };

            try {
                const upstreamResp = await fetchWithTimeout(
                    `${upstreamBase}/v1/questions?${safeQs.toString()}`,
                    {
                        method: 'GET',
                        headers: buildUpstreamHeaders(env, false, reqId),
                    },
                    UPSTREAM_QUESTIONS_TIMEOUT_MS
                );
                const outHeaders = new Headers(upstreamResp.headers);
                Object.entries(SECURITY_HEADERS).forEach(([k, v]) => outHeaders.set(k, v));
                Object.entries(NO_STORE_HEADERS).forEach(([k, v]) => outHeaders.set(k, v));
                Object.entries(cors.headers).forEach(([k, v]) => outHeaders.set(k, v));
                outHeaders.set('X-DTech-Cache', 'BYPASS');

                if (upstreamResp.ok) {
                    let billedCount = requestedCount;
                    try {
                        const parsed = await upstreamResp.clone().json();
                        if (parsed && parsed.meta && typeof parsed.meta.count === 'number') {
                            billedCount = parsed.meta.count;
                        }
                    } catch (_) {}

                    let finalUsed = reservedUsed;
                    if (billedCount < requestedCount) {
                        const shortfall = Math.max(0, requestedCount - Math.max(0, billedCount));
                        finalUsed = await reconcileDemo(-shortfall);
                    }
                    const rem = Math.max(0, DEMO_DAILY_QUOTA - finalUsed);
                    outHeaders.set('X-Plan', 'demo');
                    outHeaders.set('X-Billing-Mode', 'demo');
                    outHeaders.set('X-Quota-Period', dayKey);
                    outHeaders.set('X-Quota-Limit', String(DEMO_DAILY_QUOTA));
                    outHeaders.set('X-Quota-Used', String(finalUsed));
                    outHeaders.set('X-Quota-Remaining', String(rem));
                    outHeaders.set('X-RateLimit-Limit', String(DEMO_RPM));
                    outHeaders.set('X-RateLimit-Remaining', String(rpmRemaining));
                } else {
                    await reconcileDemo(-requestedCount);
                    outHeaders.set('X-Plan', 'demo');
                    outHeaders.set('X-Billing-Mode', 'demo');
                }
                return new Response(upstreamResp.body, { status: upstreamResp.status, headers: outHeaders });
            } catch (err) {
                await reconcileDemo(-requestedCount);
                if (err && err.isTimeout) {
                    return errorResponse('Question engine timed out. Demo quota was not charged.', 504, 'gateway_timeout', {}, {}, cors.headers);
                }
                return errorResponse(`Failed to reach question engine upstream: ${err.message}`, 502, 'upstream_unreachable', {}, {}, cors.headers);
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
            return serveCachedCatalog({
                env,
                ctx,
                upstreamBase,
                search: url.search,
                reqId,
                corsHeaders: cors.headers,
                rpmLimit: rl ? auth.tier.rpm : null,
                rpmRemaining: rl ? rl.rpmRemaining : null,
            });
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

        const reconcileUsage = async (quotaDelta, creditRefund = 0) => {
            if (!auth || !rlState || (quotaDelta === 0 && creditRefund === 0)) {
                return {
                    used: rlState ? rlState.reservedUsed : 0,
                    credits_balance: rlState ? rlState.creditsBalance : 0,
                };
            }
            const stub = getKeyLimiterStub(env, auth.keyHash);
            const r = await stub.fetch('https://do/reconcile', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    period_key: rlState.periodKey,
                    month_key: rlState.periodKey,
                    quota_delta: quotaDelta,
                    credit_refund: creditRefund,
                }),
            });
            const d = await r.json();
            return {
                used: Number(d.used || 0),
                credits_balance: Number(d.credits_balance ?? rlState.creditsBalance ?? 0),
            };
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
                let finalCreditsBalance = rlState.creditsBalance;
                let finalCreditsCharged = rlState.chargedCredits;

                if (billedCount < requestedCount) {
                    const shortfall = Math.max(0, requestedCount - Math.max(0, billedCount));
                    let quotaDelta = 0;
                    let creditRefund = 0;
                    if (auth.tier.billing_mode === 'credits') {
                        quotaDelta = -shortfall;
                        creditRefund = shortfall;
                    } else if (auth.tier.billing_mode === 'payg') {
                        quotaDelta = -shortfall;
                        creditRefund = 0;
                    } else {
                        // Refund overage credits first, then period quota
                        creditRefund = Math.min(shortfall, rlState.chargedCredits);
                        quotaDelta = -(shortfall - creditRefund);
                    }
                    const recState = await reconcileUsage(quotaDelta, creditRefund);
                    finalUsed = recState.used;
                    finalCreditsBalance = recState.credits_balance;
                    finalCreditsCharged = Math.max(0, rlState.chargedCredits - creditRefund);
                }

                // Async mirror to KV for admin backup observability
                const usageKey = `usage:${auth.keyHash}:${rlState.periodKey}`;
                const usageTtl = auth.tier.plan === 'free' ? FREE_KEY_TTL_SECONDS : 65 * 86400;
                const mirror = env.API_KEYS_KV.put(usageKey, String(finalUsed), { expirationTtl: usageTtl });
                if (ctx && typeof ctx.waitUntil === 'function') {
                    ctx.waitUntil(mirror);
                } else {
                    await mirror;
                }

                const rem = computeRemainingForTier(auth.tier, finalUsed, finalCreditsBalance);
                const hdrPeriod = auth.tier.billing_mode === 'credits' ? 'credits' : rlState.periodKey;
                outHeaders.set('X-Plan', auth.tier.plan);
                outHeaders.set('X-Billing-Mode', auth.tier.billing_mode);
                outHeaders.set('X-Quota-Period', hdrPeriod);
                outHeaders.set('X-Quota-Limit', String(auth.tier.period_quota));
                outHeaders.set('X-Quota-Used', String(finalUsed));
                outHeaders.set('X-Quota-Remaining', String(rem));
                outHeaders.set('X-Credits-Balance', String(finalCreditsBalance));
                outHeaders.set('X-Credits-Charged', String(finalCreditsCharged));
                outHeaders.set('X-RateLimit-Limit', String(auth.tier.rpm));
                outHeaders.set('X-RateLimit-Remaining', String(rlState.rpmRemaining));
            } else if (auth) {
                await reconcileUsage(-rlState.chargedQuota, rlState.chargedCredits);
                outHeaders.set('X-Plan', auth.tier.plan);
                outHeaders.set('X-Billing-Mode', auth.tier.billing_mode);
            }

            return new Response(upstreamResp.body, {
                status: upstreamResp.status,
                headers: outHeaders,
            });
        } catch (err) {
            if (auth && rlState) {
                await reconcileUsage(-rlState.chargedQuota, rlState.chargedCredits);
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
        // 2b. Encrypted Burn-After-Reading Claim Links (/v1/claim/info & /v1/claim)
        if ((path === '/v1/claim/info' || path === '/v1/claim') && request.method === 'POST') {
            if (!env || !env.API_KEYS_KV) {
                return errorResponse('Claim service is temporarily unavailable.', 503, 'claim_unavailable', {}, {}, cors.headers);
            }
            let body;
            try {
                body = await request.json();
            } catch (_) {
                return errorResponse('Invalid JSON body.', 400, 'invalid_json', {}, {}, cors.headers);
            }
            const token = String(body?.token || '').trim();
            if (!token || token.length < 16) {
                return errorResponse('Invalid claim token format.', 400, 'invalid_claim_token', {}, {}, cors.headers);
            }

            const claimHash = await sha256Hex(token);
            const kvKey = `claim:${claimHash}`;
            const claimRec = await env.API_KEYS_KV.get(kvKey, { type: 'json' });
            if (!claimRec || (claimRec.claim_expires_at && Date.now() > Date.parse(claimRec.claim_expires_at))) {
                if (claimRec) {
                    await env.API_KEYS_KV.delete(kvKey);
                }
                return errorResponse(
                    'This claim link is invalid, expired, or has already been revealed.',
                    404,
                    'claim_not_found_or_used',
                    {},
                    {},
                    cors.headers
                );
            }

            if (path === '/v1/claim/info') {
                return jsonResponse(
                    {
                        valid: true,
                        account_id: claimRec.account_id,
                        owner_name: claimRec.owner_name,
                        key_prefix: claimRec.key_prefix,
                        plan: claimRec.plan,
                        plan_label: claimRec.plan_label,
                        billing_mode: claimRec.billing_mode,
                        period_quota: claimRec.period_quota,
                        credits_balance: claimRec.credits_balance,
                        expires_at: claimRec.expires_at || null,
                        requires_pin: Boolean(claimRec.requires_pin),
                        claim_expires_at: claimRec.claim_expires_at,
                    },
                    200,
                    NO_STORE_HEADERS,
                    cors.headers
                );
            }

            const claimStub = env.RATE_LIMITER
                ? env.RATE_LIMITER.get(env.RATE_LIMITER.idFromName(`claim:${claimHash}`))
                : null;

            if (claimRec.requires_pin) {
                const providedPin = String(body?.pin || '').trim();
                const providedHash = providedPin ? await sha256Hex(`${token}:${providedPin}`) : '';
                const pinOk = Boolean(providedPin && claimRec.pin_hash && await timingSafeEqualAsync(providedHash, claimRec.pin_hash));
                if (!pinOk) {
                    if (claimStub) {
                        const failRes = await (
                            await claimStub.fetch('https://do/claim-pin-fail', {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({ max_failures: CLAIM_PIN_MAX_FAILURES }),
                            })
                        ).json();
                        if (failRes.locked) {
                            await env.API_KEYS_KV.delete(kvKey);
                            return errorResponse(
                                'Too many incorrect PIN attempts. This claim link has been destroyed for security.',
                                403,
                                'claim_locked',
                                {},
                                {},
                                cors.headers
                            );
                        }
                        return errorResponse(
                            `Incorrect PIN. ${failRes.remaining_attempts} attempt(s) remaining before this link self-destructs.`,
                            403,
                            'invalid_claim_pin',
                            { remaining_attempts: failRes.remaining_attempts },
                            {},
                            cors.headers
                        );
                    }
                    return errorResponse('Incorrect PIN.', 403, 'invalid_claim_pin', {}, {}, cors.headers);
                }
            }

            if (claimStub) {
                const burnRes = await (await claimStub.fetch('https://do/claim-burn', { method: 'POST' })).json();
                if (!burnRes.burned) {
                    await env.API_KEYS_KV.delete(kvKey);
                    return errorResponse(
                        'This claim link has already been used.',
                        404,
                        'claim_not_found_or_used',
                        {},
                        {},
                        cors.headers
                    );
                }
            }

            await env.API_KEYS_KV.delete(kvKey);

            let apiKey;
            try {
                apiKey = await decryptClaimKey(claimRec.ciphertext_b64, claimRec.iv_b64, token);
            } catch (_) {
                return errorResponse('Failed to decrypt claimed API key.', 500, 'claim_decrypt_failed', {}, {}, cors.headers);
            }

            return jsonResponse(
                {
                    api_key: apiKey,
                    account_id: claimRec.account_id,
                    owner_name: claimRec.owner_name,
                    key_prefix: claimRec.key_prefix,
                    plan: claimRec.plan,
                    plan_label: claimRec.plan_label,
                    billing_mode: claimRec.billing_mode,
                    period_quota: claimRec.period_quota,
                    credits_balance: claimRec.credits_balance,
                    expires_at: claimRec.expires_at || null,
                },
                200,
                NO_STORE_HEADERS,
                cors.headers
            );
        }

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
