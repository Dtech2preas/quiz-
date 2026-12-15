/**
 * DTech Diagram Engine (dtech_diagrams.js)
 * High-precision, zero-dependency, mobile-responsive parametric SVG diagram generator.
 * Tailored for South African DBE CAPS Curriculum (Grades 10–12).
 * Supports: Physics Mechanics, Electric Circuits, Doppler, Chemistry Cells & Profiles,
 * Genetics Pedigrees, Punnett Squares, Endocrine Loops, and Cartesian Graphs.
 */

(function(global) {
    'use strict';

    const DTechDiagrams = {
        /**
         * Render an SVG into a target DOM container
         * @param {Object} config - Diagram specification object
         * @param {HTMLElement|string} container - Container element or selector
         */
        render(config, container) {
            const el = typeof container === 'string' ? document.querySelector(container) : container;
            if (!el) return;
            const svgString = this.getSVG(config);
            if (svgString) {
                el.innerHTML = svgString;
                el.style.display = 'flex';
            } else {
                el.innerHTML = '';
                el.style.display = 'none';
            }
        },

        /**
         * Returns the raw SVG string for a diagram configuration
         * @param {Object} config - Diagram specification object
         * @returns {string} Clean SVG markup
         */
        getSVG(config) {
            if (!config || typeof config !== 'object' || !config.type) {
                return '';
            }

            const handler = this.types[config.type];
            if (typeof handler === 'function') {
                const flatCfg = (config.config && typeof config.config === 'object')
                    ? Object.assign({}, config.config, config)
                    : config;
                return handler.call(this, flatCfg);
            }
            return '';
        },

        // Palette & Defs
        getColors() {
            return {
                bg: 'var(--bg-card, #1e293b)',
                text: 'var(--text-main, #f8fafc)',
                muted: 'var(--text-muted, #94a3b8)',
                blue: 'var(--accent-blue, #3b82f6)',
                green: 'var(--accent-green, #10b981)',
                red: 'var(--accent-red, #ef4444)',
                yellow: 'var(--accent-yellow, #f59e0b)',
                cyan: 'var(--accent-cyan, #06b6d4)',
                border: 'var(--border-color, #334155)',
                plane: '#475569'
            };
        },

        getDefs() {
            const c = this.getColors();
            return `
            <defs>
                <marker id="dtech-arrow-blue" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                    <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="${c.blue}"/>
                </marker>
                <marker id="dtech-arrow-green" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                    <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="${c.green}"/>
                </marker>
                <marker id="dtech-arrow-red" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                    <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="${c.red}"/>
                </marker>
                <marker id="dtech-arrow-main" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                    <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="${c.text}"/>
                </marker>
                <marker id="dtech-arrow-yellow" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                    <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="${c.yellow}"/>
                </marker>
                <linearGradient id="dtech-spectrum-grad" x1="0%" y1="0%" x2="100%" y2="0%">
                    <stop offset="0%" stop-color="#3b82f6"/>
                    <stop offset="25%" stop-color="#06b6d4"/>
                    <stop offset="50%" stop-color="#10b981"/>
                    <stop offset="75%" stop-color="#f59e0b"/>
                    <stop offset="100%" stop-color="#ef4444"/>
                </linearGradient>
            </defs>`;
        },

        // Diagram Renderers
        types: {
            /**
             * 1. INCLINED PLANE (Newton's Laws & Friction)
             * Config: { angle: 30, mass: 4, friction: true, pulling_force: 25, pulling_dir: 'up' }
             */
            inclined_plane(cfg) {
                const c = this.getColors();
                const angle = cfg.angle || 30;
                const mass = cfg.mass || 5;
                const width = 360;
                const height = 220;

                // Triangle dimensions
                const x0 = 40;
                const y0 = 180;
                const base = 260;
                const rad = (angle * Math.PI) / 180;
                const rampH = Math.min(130, Math.tan(rad) * base);
                const xTop = x0 + base;
                const yTop = y0 - rampH;

                // Position block halfway along hypotenuse
                const hyp = Math.sqrt(base * base + rampH * rampH);
                const t = 0.52; // parameter along incline
                const bx = x0 + base * t;
                const by = y0 - rampH * t;
                const blockW = 44;
                const blockH = 28;

                // Vectors
                const fApp = cfg.pulling_force;
                const hasFric = cfg.friction !== false;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <!-- Incline Surface -->
                    <polygon points="${x0},${y0} ${xTop},${y0} ${xTop},${yTop}" fill="rgba(51, 65, 85, 0.4)" stroke="${c.border}" stroke-width="2"/>
                    <line x1="${x0}" y1="${y0}" x2="${xTop}" y2="${yTop}" stroke="${c.text}" stroke-width="3" stroke-linecap="round"/>
                    <line x1="${x0 - 15}" y1="${y0}" x2="${xTop + 15}" y2="${y0}" stroke="${c.muted}" stroke-width="2"/>

                    <!-- Angle Arc & Label -->
                    <path d="M ${x0 + 45} ${y0} A 45 45 0 0 0 ${x0 + 45 * Math.cos(rad)} ${y0 - 45 * Math.sin(rad)}" fill="none" stroke="${c.yellow}" stroke-width="2"/>
                    <text x="${x0 + 55}" y="${y0 - 10}" fill="${c.yellow}" font-size="13" font-weight="bold">${angle}°</text>

                    <!-- Block (Rotated along incline) -->
                    <g transform="translate(${bx}, ${by}) rotate(${-angle})">
                        <rect x="${-blockW / 2}" y="${-blockH}" width="${blockW}" height="${blockH}" rx="4" fill="${c.blue}" stroke="#60a5fa" stroke-width="2"/>
                        <text x="0" y="${-blockH / 2 + 5}" fill="#ffffff" font-size="12" font-weight="bold" text-anchor="middle">${mass} kg</text>

                        <!-- Normal Force (Perpendicular to plane) -->
                        <line x1="0" y1="${-blockH}" x2="0" y2="${-blockH - 45}" stroke="${c.green}" stroke-width="2.5" marker-end="url(#dtech-arrow-green)"/>
                        <text x="12" y="${-blockH - 40}" fill="${c.green}" font-size="11" font-weight="bold">F_N</text>

                        <!-- Parallel Forces -->
                        ${fApp ? `
                        <line x1="${blockW / 2}" y1="${-blockH / 2}" x2="${blockW / 2 + 50}" y2="${-blockH / 2}" stroke="${c.yellow}" stroke-width="2.5" marker-end="url(#dtech-arrow-yellow)"/>
                        <text x="${blockW / 2 + 15}" y="${-blockH / 2 - 8}" fill="${c.yellow}" font-size="11" font-weight="bold">${fApp} N</text>
                        ` : ''}

                        ${hasFric ? `
                        <line x1="${-blockW / 2}" y1="${-4}" x2="${-blockW / 2 - 40}" y2="${-4}" stroke="${c.red}" stroke-width="2" marker-end="url(#dtech-arrow-red)"/>
                        <text x="${-blockW / 2 - 35}" y="${-10}" fill="${c.red}" font-size="11" font-weight="bold">f_k</text>
                        ` : ''}
                    </g>

                    <!-- Gravity Vector (Straight down) -->
                    <line x1="${bx}" y1="${by - blockH / 2}" x2="${bx}" y2="${by + 48}" stroke="${c.red}" stroke-width="2.5" marker-end="url(#dtech-arrow-red)"/>
                    <text x="${bx + 8}" y="${by + 45}" fill="${c.red}" font-size="11" font-weight="bold">F_g = mg</text>
                </svg>`;
            },

            /**
             * 2. ELECTRIC CIRCUIT (Series / Parallel with Voltmeter and Ammeter)
             * Config: { battery: 12, internal_r: 1, r1: 4, r2: 6, config: 'parallel'|'series', ammeter: true, voltmeter: true }
             */
            circuit(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 220;
                const isParallel = cfg.config !== 'series';
                const vVal = cfg.battery || 12;
                const rInt = cfg.internal_r;
                const r1 = cfg.r1 || 4;
                const hasR2 = cfg.r2 !== undefined && cfg.r2 !== null && cfg.r2 !== '';
                const r2 = hasR2 ? cfg.r2 : 6;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <!-- Main Circuit Loop -->
                    <!-- Top Wire with Battery & Switch -->
                    <line x1="60" y1="50" x2="130" y2="50" stroke="${c.text}" stroke-width="2.5"/>
                    <!-- Battery Cells -->
                    <line x1="130" y1="36" x2="130" y2="64" stroke="${c.green}" stroke-width="3"/>
                    <line x1="138" y1="42" x2="138" y2="58" stroke="${c.text}" stroke-width="4.5"/>
                    <line x1="146" y1="36" x2="146" y2="64" stroke="${c.green}" stroke-width="3"/>
                    <line x1="154" y1="42" x2="154" y2="58" stroke="${c.text}" stroke-width="4.5"/>
                    <text x="142" y="26" fill="${c.green}" font-size="11" font-weight="bold" text-anchor="middle">${vVal} V${rInt ? ` (r=${rInt}Ω)` : ''}</text>

                    <!-- Top Wire Continuing to Switch -->
                    <line x1="154" y1="50" x2="220" y2="50" stroke="${c.text}" stroke-width="2.5"/>
                    <!-- Switch (Closed) -->
                    <circle cx="220" cy="50" r="3" fill="${c.text}"/>
                    <circle cx="250" cy="50" r="3" fill="${c.text}"/>
                    <line x1="220" y1="50" x2="250" y2="50" stroke="${c.text}" stroke-width="2.5"/>
                    <text x="235" y="40" fill="${c.muted}" font-size="10" text-anchor="middle">S</text>
                    <line x1="250" y1="50" x2="310" y2="50" stroke="${c.text}" stroke-width="2.5"/>

                    <!-- Right Side Drop -->
                    <line x1="310" y1="50" x2="310" y2="90" stroke="${c.text}" stroke-width="2.5"/>

                    ${isParallel ? `
                    <!-- Parallel Junction Top & Bottom -->
                    <circle cx="310" cy="90" r="3.5" fill="${c.blue}"/>
                    <circle cx="60" cy="90" r="3.5" fill="${c.blue}"/>
                    <!-- Branch 1 (Upper) -->
                    <line x1="60" y1="90" x2="140" y2="90" stroke="${c.text}" stroke-width="2"/>
                    <rect x="140" y="81" width="50" height="18" fill="${c.bg}" stroke="${c.blue}" stroke-width="2" rx="3"/>
                    <text x="165" y="94" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">R₁ = ${r1}Ω</text>
                    <line x1="190" y1="90" x2="310" y2="90" stroke="${c.text}" stroke-width="2"/>

                    <!-- Branch 2 (Lower) -->
                    <line x1="60" y1="90" x2="60" y2="150" stroke="${c.text}" stroke-width="2"/>
                    <line x1="310" y1="90" x2="310" y2="150" stroke="${c.text}" stroke-width="2"/>
                    <line x1="60" y1="150" x2="140" y2="150" stroke="${c.text}" stroke-width="2"/>
                    <rect x="140" y="141" width="50" height="18" fill="${c.bg}" stroke="${c.blue}" stroke-width="2" rx="3"/>
                    <text x="165" y="154" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">R₂ = ${r2}Ω</text>
                    <line x1="190" y1="150" x2="310" y2="150" stroke="${c.text}" stroke-width="2"/>

                    <!-- Return Path Bottom -->
                    <line x1="60" y1="90" x2="60" y2="185" stroke="${c.text}" stroke-width="2.5"/>
                    <line x1="310" y1="150" x2="310" y2="185" stroke="${c.text}" stroke-width="2.5"/>
                    <line x1="310" y1="185" x2="210" y2="185" stroke="${c.text}" stroke-width="2.5"/>
                    ` : hasR2 ? `
                    <!-- Series Resistors (R1 and R2) -->
                    <line x1="310" y1="90" x2="310" y2="185" stroke="${c.text}" stroke-width="2.5"/>
                    <line x1="310" y1="185" x2="250" y2="185" stroke="${c.text}" stroke-width="2.5"/>
                    <rect x="200" y="176" width="50" height="18" fill="${c.bg}" stroke="${c.blue}" stroke-width="2" rx="3"/>
                    <text x="225" y="189" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">R₁ = ${r1}Ω</text>
                    <line x1="200" y1="185" x2="160" y2="185" stroke="${c.text}" stroke-width="2.5"/>
                    <rect x="110" y="176" width="50" height="18" fill="${c.bg}" stroke="${c.blue}" stroke-width="2" rx="3"/>
                    <text x="135" y="189" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">R₂ = ${r2}Ω</text>
                    <line x1="110" y1="185" x2="60" y2="185" stroke="${c.text}" stroke-width="2.5"/>
                    ` : `
                    <!-- Single Series Resistor R -->
                    <line x1="310" y1="90" x2="310" y2="185" stroke="${c.text}" stroke-width="2.5"/>
                    <line x1="310" y1="185" x2="225" y2="185" stroke="${c.text}" stroke-width="2.5"/>
                    <rect x="165" y="176" width="60" height="18" fill="${c.bg}" stroke="${c.blue}" stroke-width="2" rx="3"/>
                    <text x="195" y="189" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">R = ${r1}Ω</text>
                    <line x1="165" y1="185" x2="60" y2="185" stroke="${c.text}" stroke-width="2.5"/>
                    `}

                    <!-- Ammeter in Series (Bottom Left) -->
                    <circle cx="95" cy="185" r="13" fill="${c.bg}" stroke="${c.yellow}" stroke-width="2"/>
                    <text x="95" y="190" fill="${c.yellow}" font-size="12" font-weight="bold" text-anchor="middle">A</text>
                    <line x1="60" y1="185" x2="82" y2="185" stroke="${c.text}" stroke-width="2.5"/>
                    <line x1="108" y1="185" x2="140" y2="185" stroke="${c.text}" stroke-width="2.5"/>

                    <!-- Left Return to Top -->
                    <line x1="60" y1="185" x2="60" y2="50" stroke="${c.text}" stroke-width="2.5"/>

                    <!-- Voltmeter across battery or branch -->
                    <line x1="115" y1="50" x2="115" y2="15" stroke="${c.muted}" stroke-width="1.5" stroke-dasharray="2,2"/>
                    <line x1="170" y1="50" x2="170" y2="15" stroke="${c.muted}" stroke-width="1.5" stroke-dasharray="2,2"/>
                    <line x1="115" y1="15" x2="130" y2="15" stroke="${c.muted}" stroke-width="1.5"/>
                    <line x1="155" y1="15" x2="170" y2="15" stroke="${c.muted}" stroke-width="1.5"/>
                    <circle cx="142" cy="15" r="11" fill="${c.bg}" stroke="${c.cyan}" stroke-width="2"/>
                    <text x="142" y="19" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="middle">V</text>
                </svg>`;
            },

            /**
             * 3. ATWOOD MACHINE / PULLEY SYSTEM
             * Config: { m1: 3, m2: 5, type: 'vertical'|'table' }
             */
            pulley_atwood(cfg) {
                const c = this.getColors();
                const m1 = cfg.m1 || 2;
                const m2 = cfg.m2 || 5;
                const width = 320;
                const height = 220;
                const isTable = cfg.type === 'table' || cfg.pulley_mode === 'table';

                if (isTable) {
                    const showFriction = Boolean(cfg.friction || /rough|friction/i.test(String(cfg.title || '')));
                    return `
                    <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                        ${this.getDefs()}
                        <!-- Horizontal Table Surface -->
                        <rect x="30" y="96" width="185" height="14" rx="2" fill="${c.plane}" stroke="${c.border}" stroke-width="1.5"/>
                        <line x1="48" y1="110" x2="48" y2="195" stroke="${c.border}" stroke-width="4"/>
                        <line x1="198" y1="110" x2="198" y2="195" stroke="${c.border}" stroke-width="4"/>
                        <text x="122" y="124" fill="${c.muted}" font-size="9" text-anchor="middle">${showFriction ? 'Rough Horizontal Table' : 'Frictionless Table'}</text>

                        <!-- Edge Pulley Wheel -->
                        <line x1="215" y1="96" x2="232" y2="79" stroke="${c.muted}" stroke-width="2.5"/>
                        <circle cx="232" cy="79" r="14" fill="${c.bg}" stroke="${c.cyan}" stroke-width="2.5"/>
                        <circle cx="232" cy="79" r="3" fill="${c.cyan}"/>

                        <!-- Block m1 on table -->
                        <rect x="75" y="60" width="52" height="36" rx="4" fill="${c.blue}" stroke="#60a5fa" stroke-width="2"/>
                        <text x="101" y="82" fill="#ffffff" font-size="11" font-weight="bold" text-anchor="middle">${m1} kg</text>

                        <!-- Horizontal Cord & Tension -->
                        <line x1="127" y1="65" x2="232" y2="65" stroke="${c.text}" stroke-width="2.2"/>
                        <line x1="150" y1="57" x2="176" y2="57" stroke="${c.green}" stroke-width="2" marker-end="url(#dtech-arrow-green)"/>
                        <text x="163" y="51" fill="${c.green}" font-size="10" font-weight="bold" text-anchor="middle">T</text>
                        ${showFriction ? `
                        <line x1="75" y1="90" x2="44" y2="90" stroke="${c.red}" stroke-width="2" marker-end="url(#dtech-arrow-red)"/>
                        <text x="58" y="84" fill="${c.red}" font-size="10" font-weight="bold" text-anchor="middle">fₖ</text>
                        ` : ''}

                        <!-- Vertical Cord & Hanging Mass m2 -->
                        <line x1="246" y1="79" x2="246" y2="136" stroke="${c.text}" stroke-width="2.2"/>
                        <line x1="254" y1="128" x2="254" y2="104" stroke="${c.green}" stroke-width="2" marker-end="url(#dtech-arrow-green)"/>
                        <text x="262" y="118" fill="${c.green}" font-size="10" font-weight="bold">T</text>
                        <rect x="224" y="136" width="44" height="42" rx="4" fill="${c.yellow}" stroke="#fbbf24" stroke-width="2"/>
                        <text x="246" y="161" fill="#000000" font-size="11" font-weight="bold" text-anchor="middle">${m2} kg</text>
                        <line x1="246" y1="178" x2="246" y2="206" stroke="${c.red}" stroke-width="2.2" marker-end="url(#dtech-arrow-red)"/>
                        <text x="255" y="203" fill="${c.red}" font-size="10">m₂g</text>
                    </svg>`;
                }

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <!-- Ceiling -->
                    <line x1="110" y1="20" x2="210" y2="20" stroke="${c.muted}" stroke-width="3"/>
                    <!-- Ceiling mount bracket -->
                    <line x1="160" y1="20" x2="160" y2="45" stroke="${c.text}" stroke-width="3"/>

                    <!-- Pulley Wheel -->
                    <circle cx="160" cy="55" r="20" fill="${c.bg}" stroke="${c.cyan}" stroke-width="3"/>
                    <circle cx="160" cy="55" r="4" fill="${c.cyan}"/>

                    <!-- Cords -->
                    <line x1="140" y1="55" x2="140" y2="110" stroke="${c.text}" stroke-width="2.5"/>
                    <line x1="180" y1="55" x2="180" y2="140" stroke="${c.text}" stroke-width="2.5"/>

                    <!-- Tension Arrows -->
                    <line x1="140" y1="105" x2="140" y2="80" stroke="${c.green}" stroke-width="2" marker-end="url(#dtech-arrow-green)"/>
                    <text x="126" y="92" fill="${c.green}" font-size="11" font-weight="bold">T</text>
                    <line x1="180" y1="135" x2="180" y2="110" stroke="${c.green}" stroke-width="2" marker-end="url(#dtech-arrow-green)"/>
                    <text x="187" y="122" fill="${c.green}" font-size="11" font-weight="bold">T</text>

                    <!-- Mass 1 (Left, lighter, higher) -->
                    <rect x="122" y="110" width="36" height="36" rx="4" fill="${c.blue}" stroke="#60a5fa" stroke-width="2"/>
                    <text x="140" y="132" fill="#ffffff" font-size="11" font-weight="bold" text-anchor="middle">${m1} kg</text>
                    <!-- Gravity 1 -->
                    <line x1="140" y1="146" x2="140" y2="175" stroke="${c.red}" stroke-width="2" marker-end="url(#dtech-arrow-red)"/>
                    <text x="148" y="170" fill="${c.red}" font-size="10">m₁g</text>

                    <!-- Mass 2 (Right, heavier, lower) -->
                    <rect x="158" y="140" width="44" height="44" rx="4" fill="${c.yellow}" stroke="#fbbf24" stroke-width="2"/>
                    <text x="180" y="166" fill="#000000" font-size="12" font-weight="bold" text-anchor="middle">${m2} kg</text>
                    <!-- Gravity 2 -->
                    <line x1="180" y1="184" x2="180" y2="214" stroke="${c.red}" stroke-width="2.5" marker-end="url(#dtech-arrow-red)"/>
                    <text x="188" y="210" fill="${c.red}" font-size="10">m₂g</text>
                </svg>`;
            },

            /**
             * 4. FREE BODY DIAGRAM (FBD)
             * Config: { fn: true, fg: true, fk: true, fapp: 40, angle: 30, mass: 8 }
             */
            free_body(cfg) {
                const c = this.getColors();
                const width = 300;
                const height = 220;
                const cx = 130;
                const cy = 115;
                const angle = cfg.angle || 0;
                const rad = (angle * Math.PI) / 180;
                const fLen = 85;
                const fx = cx + fLen * Math.cos(rad);
                const fy = cy - fLen * Math.sin(rad);

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <!-- Coordinate Axes (Dashed) -->
                    <line x1="20" y1="${cy}" x2="270" y2="${cy}" stroke="${c.border}" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <line x1="${cx}" y1="20" x2="${cx}" y2="205" stroke="${c.border}" stroke-width="1.5" stroke-dasharray="3,3"/>

                    <!-- Central Point of Mass -->
                    <circle cx="${cx}" cy="${cy}" r="6" fill="${c.blue}" stroke="#ffffff" stroke-width="2"/>
                    ${cfg.mass ? `<text x="${cx - 10}" y="${cy - 10}" fill="${c.muted}" font-size="10">${cfg.mass} kg</text>` : ''}

                    <!-- Normal Force (Up) -->
                    <line x1="${cx}" y1="${cy}" x2="${cx}" y2="35" stroke="${c.green}" stroke-width="2.5" marker-end="url(#dtech-arrow-green)"/>
                    <text x="${cx + 8}" y="35" fill="${c.green}" font-size="12" font-weight="bold">F_N</text>

                    <!-- Gravity Force (Down) -->
                    <line x1="${cx}" y1="${cy}" x2="${cx}" y2="190" stroke="${c.red}" stroke-width="2.5" marker-end="url(#dtech-arrow-red)"/>
                    <text x="${cx + 8}" y="190" fill="${c.red}" font-size="12" font-weight="bold">F_g = mg</text>

                    <!-- Applied Force (At Angle theta if specified) -->
                    <line x1="${cx}" y1="${cy}" x2="${fx}" y2="${fy}" stroke="${c.yellow}" stroke-width="2.5" marker-end="url(#dtech-arrow-yellow)"/>
                    <text x="${fx + 5}" y="${fy}" fill="${c.yellow}" font-size="11" font-weight="bold">F_app${cfg.fapp ? ` = ${cfg.fapp}N` : ''}</text>
                    ${angle > 0 ? `
                    <path d="M ${cx + 35} ${cy} A 35 35 0 0 0 ${cx + 35 * Math.cos(rad)} ${cy - 35 * Math.sin(rad)}" fill="none" stroke="${c.yellow}" stroke-width="1.5"/>
                    <text x="${cx + 42}" y="${cy - 8}" fill="${c.yellow}" font-size="10">${angle}°</text>
                    ` : ''}

                    <!-- Frictional Force (Left) -->
                    <line x1="${cx}" y1="${cy}" x2="45" y2="${cy}" stroke="${c.cyan}" stroke-width="2.5" marker-end="url(#dtech-arrow-main)"/>
                    <text x="35" y="${cy - 8}" fill="${c.cyan}" font-size="12" font-weight="bold">f_k</text>
                </svg>`;
            },

            /**
             * 5. DOPPLER EFFECT (Wavefront Compression)
             * Config: { source_speed: 'v_s', dir: 'right' }
             */
            doppler_wave(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 180;
                const cy = 90;
                const hideHints = cfg.hide_hints === true;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <!-- Sound Wavefront Circles (Shifted centers towards right) -->
                    <circle cx="160" cy="${cy}" r="75" fill="none" stroke="${c.blue}" stroke-width="1.5" opacity="0.4"/>
                    <circle cx="180" cy="${cy}" r="55" fill="none" stroke="${c.blue}" stroke-width="1.8" opacity="0.6"/>
                    <circle cx="195" cy="${cy}" r="35" fill="none" stroke="${c.blue}" stroke-width="2" opacity="0.8"/>
                    <circle cx="205" cy="${cy}" r="18" fill="none" stroke="${c.blue}" stroke-width="2.5"/>

                    <!-- Moving Source (S) -->
                    <circle cx="212" cy="${cy}" r="7" fill="${c.red}"/>
                    <text x="212" y="${cy - 12}" fill="${c.red}" font-size="11" font-weight="bold" text-anchor="middle">Source (v_s)</text>
                    <line x1="212" y1="${cy}" x2="238" y2="${cy}" stroke="${c.yellow}" stroke-width="2.5" marker-end="url(#dtech-arrow-yellow)"/>

                    <!-- Listener A (Approaching side) -->
                    <circle cx="310" cy="${cy}" r="8" fill="${c.green}"/>
                    <text x="310" y="${cy + 22}" fill="${c.green}" font-size="11" font-weight="bold" text-anchor="middle">Listener A</text>
                    ${hideHints ? '' : `<text x="310" y="${cy + 36}" fill="${c.yellow}" font-size="10" text-anchor="middle">(Higher f_L)</text>`}

                    <!-- Listener B (Receding side) -->
                    <circle cx="50" cy="${cy}" r="8" fill="${c.cyan}"/>
                    <text x="50" y="${cy + 22}" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="middle">Listener B</text>
                    ${hideHints ? '' : `<text x="50" y="${cy + 36}" fill="${c.muted}" font-size="10" text-anchor="middle">(Lower f_L)</text>`}
                </svg>`;
            },

            /**
             * 6. GALVANIC ELECTROCHEMICAL CELL
             * Config: { anode: 'Zn', cathode: 'Cu', voltage: 1.10 }
             */
            galvanic_cell(cfg) {
                const c = this.getColors();
                const anode = cfg.anode || 'Zn';
                const cathode = cfg.cathode || 'Cu';
                const anodeIon = cfg.anode_ion || `${anode}²⁺ (aq)`;
                const cathodeIon = cfg.cathode_ion || `${cathode}²⁺ (aq)`;
                const v = cfg.voltage || '1.10';
                const hideRoles = cfg.hide_roles === true;
                const width = 360;
                const height = 210;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <!-- Beaker 1 (Anode / Oxidation) -->
                    <rect x="50" y="80" width="90" height="90" rx="4" fill="rgba(59, 130, 246, 0.15)" stroke="${c.border}" stroke-width="2"/>
                    <rect x="75" y="55" width="16" height="85" fill="#94a3b8" stroke="#cbd5e1" stroke-width="1.5"/>
                    <text x="83" y="45" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${anode}</text>
                    <text x="95" y="155" fill="${c.blue}" font-size="10" text-anchor="middle">${anodeIon}</text>
                    <text x="95" y="195" fill="${c.red}" font-size="11" font-weight="bold" text-anchor="middle">${hideRoles ? 'Half-Cell A' : 'Anode (-)'}</text>

                    <!-- Beaker 2 (Cathode / Reduction) -->
                    <rect x="220" y="80" width="90" height="90" rx="4" fill="rgba(16, 185, 129, 0.15)" stroke="${c.border}" stroke-width="2"/>
                    <rect x="269" y="55" width="16" height="85" fill="#d97706" stroke="#f59e0b" stroke-width="1.5"/>
                    <text x="277" y="45" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${cathode}</text>
                    <text x="265" y="155" fill="${c.green}" font-size="10" text-anchor="middle">${cathodeIon}</text>
                    <text x="265" y="195" fill="${c.green}" font-size="11" font-weight="bold" text-anchor="middle">${hideRoles ? 'Half-Cell B' : 'Cathode (+)'}</text>

                    <!-- U-Tube Salt Bridge -->
                    <path d="M 115 125 L 115 70 Q 115 60 125 60 L 235 60 Q 245 60 245 70 L 245 125" fill="none" stroke="${c.yellow}" stroke-width="12" stroke-linecap="round" opacity="0.85"/>
                    <text x="180" y="52" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">Salt Bridge (KNO₃)</text>

                    <!-- External Circuit & Voltmeter -->
                    <path d="M 83 55 L 83 25 L 160 25" fill="none" stroke="${c.text}" stroke-width="2"/>
                    <path d="M 277 55 L 277 25 L 200 25" fill="none" stroke="${c.text}" stroke-width="2"/>
                    <!-- Voltmeter -->
                    <circle cx="180" cy="25" r="14" fill="${c.bg}" stroke="${c.cyan}" stroke-width="2"/>
                    <text x="180" y="29" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="middle">${cfg.show_voltage ? `${v} V` : 'V'}</text>

                    ${hideRoles ? '' : `
                    <!-- Electron Flow Arrow -->
                    <line x1="110" y1="16" x2="140" y2="16" stroke="${c.yellow}" stroke-width="2" marker-end="url(#dtech-arrow-yellow)"/>
                    <text x="125" y="10" fill="${c.yellow}" font-size="9" text-anchor="middle">e⁻ flow</text>
                    `}
                </svg>`;
            },

            /**
             * 7. REACTION ENERGY PROFILE
             * Config: { type_reaction: 'exothermic'|'endothermic', ea: 80, delta_h: -40, catalyzed: true }
             */
            energy_profile(cfg) {
                const c = this.getColors();
                const isExo = cfg.type_reaction !== 'endothermic';
                const hasCat = cfg.catalyzed !== false;
                const width = 340;
                const height = 210;

                const yReact = 120;
                const yPeak = 45;
                const yCatPeak = 70;
                const yProd = isExo ? 160 : 80;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <!-- Axes -->
                    <line x1="45" y1="190" x2="310" y2="190" stroke="${c.text}" stroke-width="2" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="45" y1="190" x2="45" y2="20" stroke="${c.text}" stroke-width="2" marker-end="url(#dtech-arrow-main)"/>
                    <text x="175" y="206" fill="${c.muted}" font-size="11" text-anchor="middle">Reaction Coordinate</text>
                    <text x="25" y="100" fill="${c.muted}" font-size="11" transform="rotate(-90, 25, 100)" text-anchor="middle">Potential Energy (kJ)</text>

                    <!-- Reactants Line -->
                    <line x1="45" y1="${yReact}" x2="95" y2="${yReact}" stroke="${c.blue}" stroke-width="3"/>
                    <text x="70" y="${yReact - 8}" fill="${c.blue}" font-size="11" font-weight="bold" text-anchor="middle">Reactants</text>

                    <!-- Uncatalyzed Curve -->
                    <path d="M 95 ${yReact} C 120 ${yReact}, 140 ${yPeak}, 175 ${yPeak} C 210 ${yPeak}, 230 ${yProd}, 260 ${yProd}" fill="none" stroke="${c.red}" stroke-width="2.5"/>

                    ${hasCat ? `
                    <!-- Catalyzed Curve (Dashed Green) -->
                    <path d="M 95 ${yReact} C 120 ${yReact}, 140 ${yCatPeak}, 175 ${yCatPeak} C 210 ${yCatPeak}, 230 ${yProd}, 260 ${yProd}" fill="none" stroke="${c.green}" stroke-width="2" stroke-dasharray="4,4"/>
                    <text x="175" y="${yCatPeak - 6}" fill="${c.green}" font-size="10" font-weight="bold" text-anchor="middle">With Catalyst</text>
                    ` : ''}

                    <!-- Products Line -->
                    <line x1="260" y1="${yProd}" x2="305" y2="${yProd}" stroke="${c.cyan}" stroke-width="3"/>
                    <text x="282" y="${yProd - 8}" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="middle">Products</text>

                    <!-- Ea Double Arrow -->
                    <line x1="120" y1="${yReact}" x2="120" y2="${yPeak}" stroke="${c.yellow}" stroke-width="1.8" marker-end="url(#dtech-arrow-yellow)" marker-start="url(#dtech-arrow-yellow)"/>
                    <text x="130" y="${(yReact + yPeak) / 2 + 4}" fill="${c.yellow}" font-size="10" font-weight="bold">E_a</text>

                    <!-- Delta H Arrow -->
                    <line x1="240" y1="${yReact}" x2="240" y2="${yProd}" stroke="${c.text}" stroke-width="1.8" stroke-dasharray="2,2"/>
                    <line x1="240" y1="${yReact}" x2="240" y2="${yProd}" stroke="${isExo ? c.red : c.green}" stroke-width="2" marker-end="${isExo ? 'url(#dtech-arrow-red)' : 'url(#dtech-arrow-green)'}"/>
                    <text x="252" y="${(yReact + yProd) / 2 + 4}" fill="${isExo ? c.red : c.green}" font-size="11" font-weight="bold">${cfg.delta_h_label || 'ΔH'}</text>
                </svg>`;
            },

            /**
             * 8. GENETICS PEDIGREE CHART
             * Config: { generations: 3, affected: ['I-1', 'II-2', 'III-1'], trait_name: 'Huntington' }
             */
            pedigree(cfg) {
                const c = this.getColors();
                const aff = new Set(cfg.affected || ['I-1', 'II-2']);
                const width = 340;
                const height = 210;

                const isAff = (id) => aff.has(id);

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    <!-- Generation I -->
                    <text x="35" y="48" fill="${c.muted}" font-size="12" font-weight="bold">I</text>
                    <!-- I-1 (Male Square) -->
                    <rect x="90" y="32" width="26" height="26" fill="${isAff('I-1') ? c.red : c.bg}" stroke="${c.text}" stroke-width="2"/>
                    <text x="103" y="24" fill="${c.muted}" font-size="10" text-anchor="middle">1</text>
                    <!-- Marriage Line -->
                    <line x1="116" y1="45" x2="190" y2="45" stroke="${c.text}" stroke-width="2"/>
                    <!-- I-2 (Female Circle) -->
                    <circle cx="203" cy="45" r="13" fill="${isAff('I-2') ? c.red : c.bg}" stroke="${c.text}" stroke-width="2"/>
                    <text x="203" y="24" fill="${c.muted}" font-size="10" text-anchor="middle">2</text>

                    <!-- Descent Line to Gen II -->
                    <line x1="153" y1="45" x2="153" y2="75" stroke="${c.text}" stroke-width="2"/>
                    <line x1="90" y1="75" x2="250" y2="75" stroke="${c.text}" stroke-width="2"/>

                    <!-- Generation II -->
                    <text x="35" y="118" fill="${c.muted}" font-size="12" font-weight="bold">II</text>
                    <!-- II-1 (Female) -->
                    <line x1="90" y1="75" x2="90" y2="102" stroke="${c.text}" stroke-width="2"/>
                    <circle cx="90" cy="115" r="13" fill="${isAff('II-1') ? c.red : c.bg}" stroke="${c.text}" stroke-width="2"/>
                    <text x="90" y="138" fill="${c.muted}" font-size="10" text-anchor="middle">1</text>

                    <!-- II-2 (Male Affected) -->
                    <line x1="170" y1="75" x2="170" y2="102" stroke="${c.text}" stroke-width="2"/>
                    <rect x="157" y="102" width="26" height="26" fill="${isAff('II-2') ? c.red : c.bg}" stroke="${c.text}" stroke-width="2"/>
                    <text x="170" y="138" fill="${c.muted}" font-size="10" text-anchor="middle">2</text>
                    <!-- II-2 marries II-3 -->
                    <line x1="183" y1="115" x2="225" y2="115" stroke="${c.text}" stroke-width="2"/>
                    <circle cx="238" cy="115" r="13" fill="${isAff('II-3') ? c.red : c.bg}" stroke="${c.text}" stroke-width="2"/>
                    <text x="238" y="138" fill="${c.muted}" font-size="10" text-anchor="middle">3</text>

                    <!-- II-4 (Female) -->
                    <line x1="250" y1="75" x2="250" y2="102" stroke="${c.text}" stroke-width="2"/>
                    <circle cx="250" cy="115" r="13" fill="${isAff('II-4') ? c.red : c.bg}" stroke="${c.text}" stroke-width="2"/>
                    <text x="250" y="138" fill="${c.muted}" font-size="10" text-anchor="middle">4</text>

                    <!-- Generation III -->
                    <text x="35" y="185" fill="${c.muted}" font-size="12" font-weight="bold">III</text>
                    <line x1="210" y1="115" x2="210" y2="155" stroke="${c.text}" stroke-width="2"/>
                    <line x1="175" y1="155" x2="245" y2="155" stroke="${c.text}" stroke-width="2"/>

                    <!-- III-1 (Male) -->
                    <line x1="175" y1="155" x2="175" y2="172" stroke="${c.text}" stroke-width="2"/>
                    <rect x="162" y="172" width="26" height="26" fill="${isAff('III-1') ? c.red : c.bg}" stroke="${c.text}" stroke-width="2"/>
                    <text x="175" y="206" fill="${c.muted}" font-size="10" text-anchor="middle">1</text>

                    <!-- III-2 (Female) -->
                    <line x1="245" y1="155" x2="245" y2="172" stroke="${c.text}" stroke-width="2"/>
                    <circle cx="245" cy="185" r="13" fill="${isAff('III-2') ? c.red : c.bg}" stroke="${c.text}" stroke-width="2"/>
                    <text x="245" y="206" fill="${c.muted}" font-size="10" text-anchor="middle">2</text>

                    <!-- Legend -->
                    <rect x="270" y="15" width="12" height="12" fill="${c.bg}" stroke="${c.text}" stroke-width="1.5"/>
                    <text x="288" y="25" fill="${c.text}" font-size="10">Male</text>
                    <circle cx="276" cy="38" r="6" fill="${c.bg}" stroke="${c.text}" stroke-width="1.5"/>
                    <text x="288" y="42" fill="${c.text}" font-size="10">Female</text>
                    <rect x="270" y="52" width="12" height="12" fill="${c.red}" stroke="${c.text}" stroke-width="1.5"/>
                    <text x="288" y="62" fill="${c.red}" font-size="10">Affected</text>
                </svg>`;
            },

            /**
             * 9. ENDOCRINE NEGATIVE FEEDBACK LOOP
             * Config: { stimulus: 'High Blood Glucose', gland: 'Beta Cells (Pancreas)', hormone: 'Insulin', target: 'Liver & Cells', effect: 'Glucose -> Glycogen' }
             */
            endocrine_feedback(cfg) {
                const c = this.getColors();
                const stim = cfg.stimulus || 'High Blood Glucose';
                const gland = cfg.gland || 'Pancreas (Beta Cells)';
                const horm = cfg.hormone || 'Insulin Secretion';
                const target = cfg.target || 'Liver &amp; Muscle Cells';
                const effect = cfg.effect || 'Absorb Glucose / Synthesize Glycogen';
                const width = 360;
                const height = 210;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <!-- Box 1: Stimulus (Top Left) -->
                    <rect x="20" y="20" width="140" height="36" rx="6" fill="${c.bg}" stroke="${c.yellow}" stroke-width="2"/>
                    <text x="90" y="42" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="middle">${stim}</text>

                    <line x1="160" y1="38" x2="200" y2="38" stroke="${c.text}" stroke-width="2" marker-end="url(#dtech-arrow-main)"/>

                    <!-- Box 2: Gland Sensor (Top Right) -->
                    <rect x="200" y="20" width="140" height="36" rx="6" fill="${c.bg}" stroke="${c.cyan}" stroke-width="2"/>
                    <text x="270" y="42" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="middle">${gland}</text>

                    <line x1="270" y1="56" x2="270" y2="88" stroke="${c.text}" stroke-width="2" marker-end="url(#dtech-arrow-main)"/>

                    <!-- Box 3: Hormone Secretion (Middle Right) -->
                    <rect x="200" y="88" width="140" height="36" rx="6" fill="${c.bg}" stroke="${c.green}" stroke-width="2"/>
                    <text x="270" y="110" fill="${c.green}" font-size="11" font-weight="bold" text-anchor="middle">${horm}</text>

                    <line x1="270" y1="124" x2="270" y2="155" stroke="${c.text}" stroke-width="2" marker-end="url(#dtech-arrow-main)"/>

                    <!-- Box 4: Effector Response (Bottom Right) -->
                    <rect x="180" y="155" width="165" height="42" rx="6" fill="${c.bg}" stroke="${c.blue}" stroke-width="2"/>
                    <text x="262" y="173" fill="${c.blue}" font-size="10" font-weight="bold" text-anchor="middle">${target}</text>
                    <text x="262" y="188" fill="${c.text}" font-size="9" text-anchor="middle">${effect}</text>

                    <!-- Negative Feedback Return Loop (Leftward & Up) -->
                    <path d="M 180 176 L 90 176 L 90 64" fill="none" stroke="${c.red}" stroke-width="2" stroke-dasharray="4,4" marker-end="url(#dtech-arrow-red)"/>
                    <text x="80" y="125" fill="${c.red}" font-size="10" font-weight="bold" transform="rotate(-90, 80, 125)" text-anchor="middle">Negative Feedback (Inhibition)</text>
                </svg>`;
            },

            /**
             * 10. CARTESIAN GRAPH (Functions, Kinematics, Parabolas)
             * Config: { graph_type: 'parabola'|'hyperbola', turning_point: '(2; -4)', y_intercept: '-3', title: 'f(x) = x² - 4x' }
             */
            cartesian_graph(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const cx = 160;
                const cy = 108;
                const tp = cfg.turning_point || '(2; -4)';
                const title = cfg.title || 'f(x)';
                const tpLabel = cfg.show_coords ? `TP ${tp}` : (cfg.tp_label || 'Turning Point P');
                const aSign = Number(cfg.a_sign) < 0 ? -1 : 1;

                if (aSign < 0) {
                    const vxNum = Number(cfg.vertex_x);
                    const vyNum = Number(cfg.vertex_y);
                    const vxs = Number.isFinite(vxNum) ? (vxNum < 0 ? 115 : (vxNum > 0 ? 205 : cx)) : 190;
                    const vys = Number.isFinite(vyNum) ? (vyNum > 0 ? 58 : (vyNum < 0 ? 140 : cy)) : 58;
                    const yEnd = Math.min(190, vys + 108);
                    const ctrlY = 2 * vys - yEnd;
                    return `
                    <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                        ${this.getDefs()}
                        <line x1="20" y1="${cy}" x2="320" y2="${cy}" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                        <line x1="${cx}" y1="195" x2="${cx}" y2="20" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                        <text x="315" y="${cy - 8}" fill="${c.text}" font-size="11" font-weight="bold">x</text>
                        <text x="${cx + 8}" y="25" fill="${c.text}" font-size="11" font-weight="bold">y</text>
                        <text x="${cx - 12}" y="${cy + 15}" fill="${c.muted}" font-size="11">0</text>
                        <text x="235" y="28" fill="${c.cyan}" font-size="11" font-weight="bold">${title}</text>
                        <path d="M ${vxs - 75} ${yEnd} Q ${vxs} ${ctrlY} ${vxs + 75} ${yEnd}" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
                        <circle cx="${vxs}" cy="${vys}" r="4.5" fill="${c.yellow}"/>
                        <text x="${vxs}" y="${Math.max(38, vys - 10)}" fill="${c.yellow}" font-size="10.5" font-weight="bold" text-anchor="middle">${tpLabel}</text>
                    </svg>`;
                }

                const vxNum = Number(cfg.vertex_x);
                const vyNum = Number(cfg.vertex_y);
                const hasV = Number.isFinite(vxNum) || Number.isFinite(vyNum);
                const vxs = hasV ? (vxNum < 0 ? 115 : (vxNum > 0 ? 205 : cx)) : 194;
                const vys = hasV ? (vyNum < 0 ? 155 : (vyNum > 0 ? 78 : cy)) : 155;
                const yTop = 36;
                const ctrlY = 2 * vys - yTop;
                const halfW = 85;
                const xInt1 = vxs - 55;
                const xInt2 = vxs + 55;
                const yIntDot = vxs === cx ? vys : Math.min(185, vys + 18);

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <!-- Axes -->
                    <line x1="20" y1="${cy}" x2="320" y2="${cy}" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="${cx}" y1="195" x2="${cx}" y2="20" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <text x="315" y="${cy - 8}" fill="${c.text}" font-size="11" font-weight="bold">x</text>
                    <text x="${cx + 8}" y="25" fill="${c.text}" font-size="11" font-weight="bold">y</text>
                    <text x="${cx - 12}" y="${cy + 15}" fill="${c.muted}" font-size="11">0</text>

                    <!-- Title -->
                    <text x="240" y="35" fill="${c.cyan}" font-size="12" font-weight="bold">${title}</text>

                    <!-- Parabola Curve -->
                    <path d="M ${vxs - halfW} ${yTop} Q ${vxs} ${ctrlY} ${vxs + halfW} ${yTop}" fill="none" stroke="${c.blue}" stroke-width="2.5"/>

                    <!-- Turning Point (Minimum) -->
                    <circle cx="${vxs}" cy="${vys}" r="4.5" fill="${c.yellow}"/>
                    <text x="${vxs}" y="${vys + 20}" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="middle">${tpLabel}</text>

                    <!-- Intercepts -->
                    ${vys < cy ? '' : `<circle cx="${xInt1}" cy="${cy}" r="3.5" fill="${c.green}"/><circle cx="${xInt2}" cy="${cy}" r="3.5" fill="${c.green}"/>`}
                    <circle cx="${cx}" cy="${yIntDot}" r="3.5" fill="${c.red}"/>
                </svg>`;
            },
            /**
             * 11. PUNNETT SQUARE (Monohybrid & Dihybrid Crosses)
             * Config: { p1: ['I^A', 'i'], p2: ['I^B', 'i'], cross_label: 'Father (IAi) × Mother (IBi)', phenotype: 'Blood Groups: AB, A, B, O' }
             */
            punnett_square(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 230;
                const p1 = cfg.p1 || ['B', 'b'];
                const p2 = cfg.p2 || ['B', 'b'];
                const label = cfg.cross_label || `${p1.join('')} × ${p2.join('')}`;
                const showOffspring = cfg.hide_offspring !== true;

                const c00 = showOffspring ? `${p1[0]}${p2[0]}` : '?';
                const c01 = showOffspring ? `${p1[1]}${p2[0]}` : '?';
                const c10 = showOffspring ? `${p1[0]}${p2[1]}` : '?';
                const c11 = showOffspring ? `${p1[1]}${p2[1]}` : '?';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="22" fill="${c.cyan}" font-size="12" font-weight="bold" text-anchor="middle">Punnett Square: ${label}</text>
                    
                    <!-- Gametes Parent 1 (Top / Male) -->
                    <text x="160" y="50" fill="${c.yellow}" font-size="12" font-weight="bold" text-anchor="middle">${p1[0]}</text>
                    <text x="250" y="50" fill="${c.yellow}" font-size="12" font-weight="bold" text-anchor="middle">${p1[1]}</text>
                    <text x="70" y="50" fill="${c.muted}" font-size="10" text-anchor="middle">Gametes ♂</text>

                    <!-- Gametes Parent 2 (Left / Female) -->
                    <text x="85" y="100" fill="${c.green}" font-size="12" font-weight="bold" text-anchor="middle">${p2[0]}</text>
                    <text x="85" y="160" fill="${c.green}" font-size="12" font-weight="bold" text-anchor="middle">${p2[1]}</text>
                    <text x="85" y="190" fill="${c.muted}" font-size="9" text-anchor="middle">Gametes ♀</text>

                    <!-- 2x2 Offspring Grid -->
                    <rect x="115" y="65" width="90" height="60" rx="4" fill="rgba(59, 130, 246, 0.15)" stroke="${c.border}" stroke-width="1.5"/>
                    <text x="160" y="102" fill="${c.text}" font-size="13" font-weight="bold" text-anchor="middle">${c00}</text>

                    <rect x="205" y="65" width="90" height="60" rx="4" fill="rgba(59, 130, 246, 0.1)" stroke="${c.border}" stroke-width="1.5"/>
                    <text x="250" y="102" fill="${c.text}" font-size="13" font-weight="bold" text-anchor="middle">${c01}</text>

                    <rect x="115" y="125" width="90" height="60" rx="4" fill="rgba(59, 130, 246, 0.1)" stroke="${c.border}" stroke-width="1.5"/>
                    <text x="160" y="162" fill="${c.text}" font-size="13" font-weight="bold" text-anchor="middle">${c10}</text>

                    <rect x="205" y="125" width="90" height="60" rx="4" fill="rgba(59, 130, 246, 0.2)" stroke="${c.border}" stroke-width="1.5"/>
                    <text x="250" y="162" fill="${c.text}" font-size="13" font-weight="bold" text-anchor="middle">${c11}</text>

                    ${cfg.show_phenotype && cfg.phenotype ? `<text x="170" y="215" fill="${c.muted}" font-size="10" text-anchor="middle">${cfg.phenotype}</text>` : ''}
                </svg>`;
            },

            /**
             * 12. REDSHIFT / BLUESHIFT SPECTRAL ABSORPTION LINES
             * Config: { shift: 'red'|'blue' }
             */
            red_blue_shift(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 190;
                const isRed = cfg.shift !== 'blue';
                const shiftDx = isRed ? 22 : -22;
                const hideLabel = cfg.hide_label === true;
                const shiftLabel = hideLabel ? 'Spectral Absorption Lines' : `Spectral Lines: ${isRed ? 'Redshift (Receding Galaxy, λ increases)' : 'Blueshift (Approaching, λ decreases)'}`;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="180" y="20" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${shiftLabel}</text>
                    
                    <!-- Laboratory Reference Spectrum -->
                    <text x="40" y="42" fill="${c.muted}" font-size="10">Laboratory Standard (Stationary):</text>
                    <rect x="40" y="48" width="280" height="32" rx="4" fill="url(#dtech-spectrum-grad)" stroke="${c.border}" stroke-width="1.5"/>
                    <line x1="90" y1="48" x2="90" y2="80" stroke="#000000" stroke-width="2.5"/>
                    <line x1="150" y1="48" x2="150" y2="80" stroke="#000000" stroke-width="2.5"/>
                    <line x1="215" y1="48" x2="215" y2="80" stroke="#000000" stroke-width="2.5"/>
                    <line x1="270" y1="48" x2="270" y2="80" stroke="#000000" stroke-width="2.5"/>
                    
                    <!-- Observed Star / Galaxy Spectrum -->
                    <text x="40" y="108" fill="${c.muted}" font-size="10">Observed Star/Galaxy Spectrum:</text>
                    <rect x="40" y="114" width="280" height="32" rx="4" fill="url(#dtech-spectrum-grad)" stroke="${c.border}" stroke-width="1.5"/>
                    <line x1="${90 + shiftDx}" y1="114" x2="${90 + shiftDx}" y2="146" stroke="#000000" stroke-width="2.5"/>
                    <line x1="${150 + shiftDx}" y1="114" x2="${150 + shiftDx}" y2="146" stroke="#000000" stroke-width="2.5"/>
                    <line x1="${215 + shiftDx}" y1="114" x2="${215 + shiftDx}" y2="146" stroke="#000000" stroke-width="2.5"/>
                    <line x1="${270 + shiftDx}" y1="114" x2="${270 + shiftDx}" y2="146" stroke="#000000" stroke-width="2.5"/>

                    <!-- Shift Arrow -->
                    <line x1="215" y1="97" x2="${215 + shiftDx}" y2="97" stroke="${isRed ? c.red : c.blue}" stroke-width="2" marker-end="${isRed ? 'url(#dtech-arrow-red)' : 'url(#dtech-arrow-blue)'}"/>
                    
                    <text x="45" y="165" fill="#60a5fa" font-size="10">Blue (400 nm)</text>
                    <text x="315" y="165" fill="#ef4444" font-size="10" text-anchor="end">Red (700 nm)</text>
                    ${hideLabel ? '' : `<text x="180" y="180" fill="${isRed ? c.red : c.blue}" font-size="10" font-weight="bold" text-anchor="middle">${isRed ? 'Shifted towards longer wavelength (Red)' : 'Shifted towards shorter wavelength (Blue)'}</text>`}
                </svg>`;
            },

            /**
             * 13. VERTICAL PROJECTILE MOTION (Velocity-Time Graph)
             * Config: { v0: 20, t_top: 2.04 }
             */
            kinematics_graph(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const v0 = cfg.v0 || 20;
                const tTop = cfg.t_top || (v0 / 9.8).toFixed(1);
                const tTotal = (tTop * 2).toFixed(1);
                const tApexLabel = cfg.show_time_values ? `${tTop} s (Apex)` : 't_apex (v = 0)';
                const tTotalLabel = cfg.show_time_values ? `${tTotal} s` : 't_total';
                const slopeLabel = cfg.show_accel_value ? 'Slope = a = -9.8 m/s²' : 'Slope = a (gravity)';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <line x1="45" y1="110" x2="315" y2="110" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="55" y1="195" x2="55" y2="25" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <text x="310" y="102" fill="${c.text}" font-size="11" font-weight="bold">t (s)</text>
                    <text x="65" y="30" fill="${c.text}" font-size="11" font-weight="bold">v (m/s)</text>
                    <text x="45" y="122" fill="${c.muted}" font-size="10">0</text>

                    <!-- Initial velocity +v0 -->
                    <circle cx="55" cy="50" r="3.5" fill="${c.green}"/>
                    <text x="42" y="54" fill="${c.green}" font-size="11" font-weight="bold" text-anchor="end">+${v0}</text>

                    <!-- Velocity-time curve -->
                    <line x1="55" y1="50" x2="265" y2="170" stroke="${c.blue}" stroke-width="2.5"/>

                    <!-- Apex (v = 0) -->
                    <circle cx="160" cy="110" r="4" fill="${c.yellow}"/>
                    <line x1="160" y1="110" x2="160" y2="125" stroke="${c.yellow}" stroke-width="1"/>
                    <text x="160" y="138" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">${tApexLabel}</text>

                    <!-- Return to ground -v0 -->
                    <circle cx="265" cy="170" r="3.5" fill="${c.red}"/>
                    <line x1="265" y1="110" x2="265" y2="170" stroke="${c.muted}" stroke-width="1" stroke-dasharray="2,2"/>
                    <text x="265" y="102" fill="${c.muted}" font-size="10" text-anchor="middle">${tTotalLabel}</text>
                    <text x="42" y="174" fill="${c.red}" font-size="11" font-weight="bold" text-anchor="end">-${v0}</text>
                    <line x1="55" y1="170" x2="265" y2="170" stroke="${c.muted}" stroke-width="1" stroke-dasharray="2,2"/>

                    <text x="210" y="60" fill="${c.cyan}" font-size="10" font-weight="bold">${slopeLabel}</text>
                </svg>`;
            },

            /**
             * 14. TWO CONNECTED BODIES ON HORIZONTAL SURFACE
             * Config: { m1: 3, m2: 5, force: 30 }
             */
            two_body_horizontal(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 180;
                const m1 = cfg.m1 || 3;
                const m2 = cfg.m2 || 5;
                const f = cfg.force || 30;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <line x1="25" y1="130" x2="335" y2="130" stroke="${c.text}" stroke-width="2.5"/>
                    <line x1="25" y1="135" x2="335" y2="135" stroke="${c.muted}" stroke-width="1" stroke-dasharray="4,4"/>

                    <!-- Block 1 (Left) -->
                    <rect x="55" y="82" width="55" height="48" rx="4" fill="${c.blue}" stroke="#60a5fa" stroke-width="2"/>
                    <text x="82" y="111" fill="#ffffff" font-size="12" font-weight="bold" text-anchor="middle">${m1} kg</text>

                    <!-- Connecting String with Tension -->
                    <line x1="110" y1="106" x2="180" y2="106" stroke="${c.text}" stroke-width="2.5"/>
                    <line x1="120" y1="106" x2="138" y2="106" stroke="${c.green}" stroke-width="2" marker-end="url(#dtech-arrow-green)"/>
                    <line x1="170" y1="106" x2="152" y2="106" stroke="${c.green}" stroke-width="2" marker-end="url(#dtech-arrow-green)"/>
                    <text x="145" y="98" fill="${c.green}" font-size="11" font-weight="bold" text-anchor="middle">T</text>

                    <!-- Block 2 (Right) -->
                    <rect x="180" y="74" width="65" height="56" rx="4" fill="${c.yellow}" stroke="#fbbf24" stroke-width="2"/>
                    <text x="212" y="107" fill="#000000" font-size="13" font-weight="bold" text-anchor="middle">${m2} kg</text>

                    <!-- Pulling Force -->
                    <line x1="245" y1="102" x2="315" y2="102" stroke="${c.yellow}" stroke-width="3" marker-end="url(#dtech-arrow-yellow)"/>
                    <text x="280" y="90" fill="${c.yellow}" font-size="12" font-weight="bold" text-anchor="middle">F = ${f} N</text>

                    <!-- Normal & Weight -->
                    <line x1="82" y1="82" x2="82" y2="45" stroke="${c.green}" stroke-width="2" marker-end="url(#dtech-arrow-green)"/>
                    <line x1="82" y1="130" x2="82" y2="165" stroke="${c.red}" stroke-width="2" marker-end="url(#dtech-arrow-red)"/>
                </svg>`;
            },

            /**
             * 15. COULOMB'S LAW (Point Charges)
             * Config: { q1: '+4 µC', q2: '-2 µC', distance: '0.3 m' }
             */
            coulomb_charges(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 180;
                const q1 = String(cfg.q1 || '+4 µC');
                const q2 = String(cfg.q2 || '-2 µC');
                const dist = cfg.distance || '0.3 m';
                const isAttract = cfg.force_dir !== 'repel' && (!q1.startsWith('+') || !q2.startsWith('+')) && (!q1.startsWith('-') || !q2.startsWith('-'));

                const q1Color = q1.includes('-') ? c.blue : c.red;
                const q2Color = q2.includes('-') ? c.blue : c.red;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <circle cx="80" cy="80" r="24" fill="${q1Color}" opacity="0.2" stroke="${q1Color}" stroke-width="2.5"/>
                    <text x="80" y="86" fill="${c.text}" font-size="14" font-weight="bold" text-anchor="middle">${q1.includes('-') ? '−' : '+'}</text>
                    <text x="80" y="46" fill="${q1Color}" font-size="11" font-weight="bold" text-anchor="middle">q₁ = ${q1}</text>

                    <circle cx="260" cy="80" r="24" fill="${q2Color}" opacity="0.2" stroke="${q2Color}" stroke-width="2.5"/>
                    <text x="260" y="86" fill="${c.text}" font-size="14" font-weight="bold" text-anchor="middle">${q2.includes('-') ? '−' : '+'}</text>
                    <text x="260" y="46" fill="${q2Color}" font-size="11" font-weight="bold" text-anchor="middle">q₂ = ${q2}</text>

                    ${isAttract ? `
                    <line x1="105" y1="80" x2="150" y2="80" stroke="${c.yellow}" stroke-width="2.5" marker-end="url(#dtech-arrow-yellow)"/>
                    <text x="125" y="72" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">F₁₂</text>
                    <line x1="235" y1="80" x2="190" y2="80" stroke="${c.yellow}" stroke-width="2.5" marker-end="url(#dtech-arrow-yellow)"/>
                    <text x="215" y="72" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">F₂₁</text>
                    ` : `
                    <line x1="55" y1="80" x2="20" y2="80" stroke="${c.yellow}" stroke-width="2.5" marker-end="url(#dtech-arrow-yellow)"/>
                    <text x="35" y="72" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">F₁₂</text>
                    <line x1="285" y1="80" x2="320" y2="80" stroke="${c.yellow}" stroke-width="2.5" marker-end="url(#dtech-arrow-yellow)"/>
                    <text x="305" y="72" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">F₂₁</text>
                    `}

                    <line x1="80" y1="120" x2="260" y2="120" stroke="${c.muted}" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <line x1="80" y1="112" x2="80" y2="128" stroke="${c.muted}" stroke-width="1.5"/>
                    <line x1="260" y1="112" x2="260" y2="128" stroke="${c.muted}" stroke-width="1.5"/>
                    <text x="170" y="140" fill="${c.muted}" font-size="11" font-weight="bold" text-anchor="middle">r = ${dist}</text>
                    <text x="170" y="162" fill="${c.cyan}" font-size="10" text-anchor="middle">Coulomb's Law: F = k|q₁q₂| / r²</text>
                </svg>`;
            },

            /**
             * 16. BATTERY INTERNAL RESISTANCE (V vs I Graph)
             * Config: { emf: 12, r: 1.5 }
             */
            internal_resistance_graph(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const emf = cfg.emf || 12;
                const r = cfg.r || 1.5;
                const hideHints = cfg.hide_hints === true;
                const emfLabel = cfg.show_emf_value ? `E = ${emf}V` : 'Emf (ε)';
                const slopeLabel = hideHints ? 'Gradient' : (cfg.show_r_value ? `Slope = -r (${r} Ω)` : 'Slope = -r');

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <line x1="45" y1="180" x2="315" y2="180" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="55" y1="190" x2="55" y2="25" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <text x="310" y="198" fill="${c.text}" font-size="11" font-weight="bold">I (A)</text>
                    <text x="65" y="30" fill="${c.text}" font-size="11" font-weight="bold">V (Volts)</text>

                    <!-- Emf Intercept -->
                    <circle cx="55" cy="45" r="4" fill="${c.yellow}"/>
                    <text x="42" y="49" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="end">${emfLabel}</text>

                    <!-- Terminal Voltage Line -->
                    <line x1="55" y1="45" x2="265" y2="165" stroke="${c.blue}" stroke-width="2.5"/>

                    <!-- Slope / r Indicator -->
                    <polygon points="140,94 200,94 200,128" fill="rgba(59, 130, 246, 0.15)" stroke="${c.muted}" stroke-width="1" stroke-dasharray="2,2"/>
                    <text x="215" y="115" fill="${c.cyan}" font-size="11" font-weight="bold">${slopeLabel}</text>

                    ${hideHints ? '' : `<text x="180" y="45" fill="${c.green}" font-size="11" font-weight="bold">V_load = E - Ir</text>`}
                </svg>`;
            },

            /**
             * 17. PHOTOELECTRIC EFFECT (Ek vs Frequency Graph)
             * Config: { metal: 'Cesium', f0: '4.8 × 10¹⁴' }
             */
            photoelectric_graph(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const metal = cfg.metal || 'Potassium';
                const f0 = cfg.f0 || '5.5';
                const hideHints = cfg.hide_hints === true;
                const yLabel = hideHints ? 'y-intercept' : '-W₀';
                const f0Label = hideHints ? 'x-intercept' : (cfg.show_f0_value ? `f₀ (${f0})` : 'f₀ (Threshold)');

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <line x1="40" y1="140" x2="315" y2="140" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="90" y1="195" x2="90" y2="25" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="310" y1="132" x2="310" y2="132" stroke="none"/>
                    <text x="310" y="132" fill="${c.text}" font-size="11" font-weight="bold">f (Hz)</text>
                    <text x="100" y="30" fill="${c.text}" font-size="11" font-weight="bold">E<tspan dy="3" font-size="8">k(max)</tspan><tspan dy="-3"> (J)</tspan></text>

                    <!-- Work function -W0 -->
                    <line x1="90" y1="140" x2="90" y2="185" stroke="${c.muted}" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <circle cx="90" cy="185" r="3.5" fill="${c.red}"/>
                    <text x="80" y="188" fill="${c.red}" font-size="11" font-weight="bold" text-anchor="end">${yLabel}</text>
                    <line x1="90" y1="185" x2="165" y2="140" stroke="${c.muted}" stroke-width="1.5" stroke-dasharray="3,3"/>

                    <!-- Threshold freq f0 -->
                    <circle cx="165" cy="140" r="4" fill="${c.yellow}"/>
                    <text x="165" y="158" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="middle">${f0Label}</text>

                    <!-- Line with slope h -->
                    <line x1="165" y1="140" x2="285" y2="45" stroke="${c.blue}" stroke-width="2.5"/>
                    ${hideHints ? '' : `<text x="240" y="40" fill="${c.cyan}" font-size="11" font-weight="bold">Slope = h (Planck)</text>`}
                    <text x="240" y="55" fill="${c.muted}" font-size="10">${metal}</text>
                </svg>`;
            },

            /**
             * 18. ACID-BASE TITRATION CURVE
             * Config: { eq_ph: '7.0', eq_vol: 25 }
             */
            titration_curve(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const eqPh = cfg.eq_ph || '7.0';
                const eqVol = cfg.eq_vol || 25;
                const volLabel = cfg.show_eq_values ? `${eqVol} cm³` : 'V_equiv';
                const eqLabel = cfg.show_eq_values ? `Equivalence Pt (pH=${eqPh})` : 'Equivalence Point';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <line x1="45" y1="180" x2="315" y2="180" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="55" y1="190" x2="55" y2="20" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <text x="310" y="195" fill="${c.text}" font-size="11" font-weight="bold">V_base (cm³)</text>
                    <text x="65" y="25" fill="${c.text}" font-size="11" font-weight="bold">pH</text>

                    <text x="45" y="183" fill="${c.muted}" font-size="10" text-anchor="end">0</text>
                    <line x1="50" y1="105" x2="55" y2="105" stroke="${c.muted}" stroke-width="1"/>
                    <text x="45" y="108" fill="${c.muted}" font-size="10" text-anchor="end">7</text>
                    <line x1="50" y1="35" x2="55" y2="35" stroke="${c.muted}" stroke-width="1"/>
                    <text x="45" y="38" fill="${c.muted}" font-size="10" text-anchor="end">14</text>
                    <line x1="55" y1="105" x2="300" y2="105" stroke="${c.muted}" stroke-width="1" stroke-dasharray="3,3" opacity="0.5"/>

                    <!-- Sigmoidal Curve -->
                    <path d="M 55 168 C 100 165, 145 155, 165 140 C 172 130, 175 80, 185 70 C 205 55, 250 48, 295 45" fill="none" stroke="${c.green}" stroke-width="2.5"/>

                    <!-- Equivalence Point -->
                    <circle cx="175" cy="105" r="4.5" fill="${c.yellow}"/>
                    <line x1="175" y1="105" x2="175" y2="180" stroke="${c.yellow}" stroke-width="1" stroke-dasharray="2,2"/>
                    <text x="175" y="195" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">${volLabel}</text>
                    <text x="190" y="102" fill="${c.yellow}" font-size="11" font-weight="bold">${eqLabel}</text>
                </svg>`;
            },

            /**
             * 19. ELECTROLYTIC CELL (Electroplating & Refining)
             * Config: { anode: 'Copper (Cu)', cathode: 'Object to plate', electrolyte: 'CuSO₄ (aq)' }
             */
            electrolytic_cell(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 210;
                const anode = cfg.anode || 'Copper (Cu)';
                const cathode = cfg.cathode || 'Object to plate';
                const electrolyte = cfg.electrolyte || 'CuSO₄ (aq)';
                const ionLabel = cfg.ion_label || 'Cu²⁺ migration';
                const hideRoles = cfg.hide_roles === true;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <rect x="60" y="75" width="240" height="105" rx="4" fill="rgba(59, 130, 246, 0.15)" stroke="${c.border}" stroke-width="2"/>
                    <text x="180" y="170" fill="${c.blue}" font-size="11" font-weight="bold" text-anchor="middle">${electrolyte}</text>

                    <!-- Anode (+) -->
                    <rect x="95" y="50" width="18" height="95" fill="#d97706" stroke="#f59e0b" stroke-width="1.5"/>
                    <text x="104" y="42" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="middle">${hideRoles ? 'Electrode X (+)' : 'Anode (+)'}</text>
                    <text x="104" y="195" fill="${c.muted}" font-size="10" text-anchor="middle">${anode}</text>

                    <!-- Cathode (-) -->
                    <rect x="245" y="50" width="18" height="95" fill="#94a3b8" stroke="#cbd5e1" stroke-width="1.5"/>
                    <text x="254" y="42" fill="${c.green}" font-size="11" font-weight="bold" text-anchor="middle">${hideRoles ? 'Electrode Y (-)' : 'Cathode (-)'}</text>
                    <text x="254" y="195" fill="${c.muted}" font-size="10" text-anchor="middle">${cathode}</text>

                    <!-- Circuit to DC Power -->
                    <line x1="104" y1="50" x2="104" y2="22" stroke="${c.text}" stroke-width="2"/>
                    <line x1="254" y1="50" x2="254" y2="22" stroke="${c.text}" stroke-width="2"/>
                    <line x1="104" y1="22" x2="165" y2="22" stroke="${c.text}" stroke-width="2"/>
                    <line x1="195" y1="22" x2="254" y2="22" stroke="${c.text}" stroke-width="2"/>

                    <line x1="165" y1="12" x2="165" y2="32" stroke="${c.yellow}" stroke-width="3"/>
                    <line x1="173" y1="16" x2="173" y2="28" stroke="${c.text}" stroke-width="4"/>
                    <line x1="187" y1="12" x2="187" y2="32" stroke="${c.yellow}" stroke-width="3"/>
                    <line x1="195" y1="16" x2="195" y2="28" stroke="${c.text}" stroke-width="4"/>
                    <text x="180" y="42" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">DC Power</text>

                    <line x1="135" y1="115" x2="215" y2="115" stroke="${c.cyan}" stroke-width="2" stroke-dasharray="3,3" marker-end="url(#dtech-arrow-main)"/>
                    <text x="175" y="108" fill="${c.cyan}" font-size="10" text-anchor="middle">${ionLabel}</text>
                </svg>`;
            },

            /**
             * 20. HYPERBOLA GRAPH (Asymptotes & Branches)
             * Config: { p: 2, q: 1, title: 'f(x) = 3/(x - 2) + 1' }
             */
            hyperbola_graph(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const p = cfg.p !== undefined ? cfg.p : 2;
                const q = cfg.q !== undefined ? cfg.q : 1;
                const aNeg = cfg.a !== undefined && Number(cfg.a) < 0;
                const title = cfg.title || `y = a/(x - ${p}) + ${q}`;
                const xLabel = cfg.show_asymptote_values === false ? 'x = p' : `x = ${p}`;
                const yLabel = cfg.show_asymptote_values === false ? 'y = q' : `y = ${q}`;

                const cx = 155;
                const cy = 110;
                const asymX = cx + Math.min(45, Math.max(-45, Number(p) * 10));
                const asymY = cy - Math.min(40, Math.max(-40, Number(q) * 10));

                const branch1 = aNeg
                    ? `M ${asymX - 10} ${asymY - 52} Q ${asymX - 20} ${asymY - 18} ${asymX - 58} ${asymY - 10}`
                    : `M ${asymX + 10} ${asymY - 52} Q ${asymX + 20} ${asymY - 18} ${asymX + 58} ${asymY - 10}`;
                const branch2 = aNeg
                    ? `M ${asymX + 10} ${asymY + 52} Q ${asymX + 20} ${asymY + 18} ${asymX + 58} ${asymY + 10}`
                    : `M ${asymX - 10} ${asymY + 52} Q ${asymX - 20} ${asymY + 18} ${asymX - 58} ${asymY + 10}`;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <line x1="20" y1="${cy}" x2="320" y2="${cy}" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="${cx}" y1="195" x2="${cx}" y2="20" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <text x="315" y="${cy - 8}" fill="${c.text}" font-size="11" font-weight="bold">x</text>
                    <text x="${cx + 8}" y="25" fill="${c.text}" font-size="11" font-weight="bold">y</text>
                    <text x="${cx - 12}" y="${cy + 15}" fill="${c.muted}" font-size="11">0</text>

                    <!-- Asymptotes -->
                    <line x1="${asymX}" y1="20" x2="${asymX}" y2="195" stroke="${c.yellow}" stroke-width="1.5" stroke-dasharray="4,4"/>
                    <text x="${asymX + 4}" y="35" fill="${c.yellow}" font-size="10" font-weight="bold">${xLabel}</text>

                    <line x1="20" y1="${asymY}" x2="320" y2="${asymY}" stroke="${c.yellow}" stroke-width="1.5" stroke-dasharray="4,4"/>
                    <text x="278" y="${asymY - 6}" fill="${c.yellow}" font-size="10" font-weight="bold">${yLabel}</text>

                    <!-- Branches -->
                    <path d="${branch1}" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
                    <path d="${branch2}" fill="none" stroke="${c.blue}" stroke-width="2.5"/>

                    <text x="235" y="22" fill="${c.cyan}" font-size="11" font-weight="bold">${title}</text>
                </svg>`;
            },

            /**
             * 21. MENSTRUAL CYCLE (28-Day Hormonal & Uterine Cycle)
             * Config: { highlight_hormone: 'LH'|'FSH'|'Estrogen'|'Progesterone'|'all', highlight_day: 14 }
             */
            menstrual_cycle(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 220;
                const highDay = cfg.highlight_day || 14;
                const highHormone = cfg.highlight_hormone || 'all';
                const hideHormones = cfg.hide_hormone_names === true;
                const dayToX = (d) => 50 + d * 10;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="180" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">28-Day Menstrual Cycle: Hormones &amp; Endometrium</text>

                    <!-- Phase Bands -->
                    <!-- Menstruation (Days 1-5) -->
                    <rect x="50" y="30" width="50" height="150" fill="rgba(239, 68, 68, 0.12)"/>
                    <text x="75" y="42" fill="${c.red}" font-size="9" font-weight="bold" text-anchor="middle">Menstruation</text>

                    <!-- Follicular Phase (Days 6-13) -->
                    <rect x="100" y="30" width="80" height="150" fill="rgba(59, 130, 246, 0.08)"/>
                    <text x="140" y="42" fill="${c.blue}" font-size="9" font-weight="bold" text-anchor="middle">Follicular Phase</text>

                    <!-- Ovulation Day 14 Line -->
                    <line x1="${dayToX(14)}" y1="30" x2="${dayToX(14)}" y2="180" stroke="${c.yellow}" stroke-width="2" stroke-dasharray="3,3"/>
                    <circle cx="${dayToX(14)}" cy="55" r="4" fill="${c.yellow}"/>
                    <text x="${dayToX(14)}" y="44" fill="${c.yellow}" font-size="9" font-weight="bold" text-anchor="middle">${hideHormones ? 'Day 14' : 'Ovulation (Day 14)'}</text>

                    <!-- Luteal Phase (Days 15-28) -->
                    <rect x="190" y="30" width="140" height="150" fill="rgba(16, 185, 129, 0.08)"/>
                    <text x="260" y="42" fill="${c.green}" font-size="9" font-weight="bold" text-anchor="middle">Luteal / Secretory Phase</text>

                    <!-- Hormone Curves -->
                    <!-- LH: Sharp surge at Day 14 -->
                    <path d="M 50 115 Q 150 115 180 110 Q 188 60 190 55 Q 192 60 200 110 Q 260 118 330 118" fill="none" stroke="${c.yellow}" stroke-width="${highHormone === 'LH' ? 3.5 : 2}"/>
                    <text x="202" y="65" fill="${c.yellow}" font-size="10" font-weight="bold">${hideHormones ? 'Hormone A' : 'LH Surge'}</text>

                    <!-- FSH: Small bump at Day 14 -->
                    <path d="M 50 100 Q 110 95 180 90 Q 190 75 200 95 Q 260 110 330 110" fill="none" stroke="${c.blue}" stroke-width="${highHormone === 'FSH' ? 3.5 : 1.8}"/>
                    <text x="65" y="94" fill="${c.blue}" font-size="9" font-weight="bold">${hideHormones ? 'Hormone B' : 'FSH'}</text>

                    <!-- Estrogen: Peak Day 12-13, drops, small rise Day 21 -->
                    <path d="M 50 120 Q 120 120 165 75 Q 185 110 210 105 Q 260 92 330 125" fill="none" stroke="${c.green}" stroke-width="${highHormone === 'Estrogen' ? 3.5 : 2}"/>
                    <text x="145" y="70" fill="${c.green}" font-size="9" font-weight="bold">${hideHormones ? 'Hormone C' : 'Estrogen'}</text>

                    <!-- Progesterone: Low until Day 14, peaks Day 21 -->
                    <path d="M 50 128 L 180 128 Q 210 125 250 75 Q 290 85 330 128" fill="none" stroke="${c.red}" stroke-width="${highHormone === 'Progesterone' ? 3.5 : 2.2}"/>
                    <text x="250" y="70" fill="${c.red}" font-size="9" font-weight="bold">${hideHormones ? 'Hormone D' : 'Progesterone'}</text>

                    <!-- Endometrium Thickness Layer -->
                    <path d="M 50 175 Q 75 180 100 180 Q 140 176 190 168 Q 260 156 330 175 L 330 182 L 50 182 Z" fill="rgba(239, 68, 68, 0.25)" stroke="${c.red}" stroke-width="1.5"/>
                    <text x="100" y="176" fill="${c.muted}" font-size="8">Endometrium</text>

                    <!-- Time Axis Days -->
                    <line x1="50" y1="182" x2="330" y2="182" stroke="${c.text}" stroke-width="2"/>
                    <text x="50" y="196" fill="${c.muted}" font-size="9" text-anchor="middle">Day 1</text>
                    <text x="100" y="196" fill="${c.muted}" font-size="9" text-anchor="middle">5</text>
                    <text x="${dayToX(14)}" y="196" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">14</text>
                    <text x="260" y="196" fill="${c.muted}" font-size="9" text-anchor="middle">21</text>
                    <text x="330" y="196" fill="${c.muted}" font-size="9" text-anchor="middle">28</text>
                    <text x="190" y="210" fill="${c.muted}" font-size="10" text-anchor="middle">Time (Days of Cycle)</text>
                </svg>`;
            },

            /**
             * 22. AC/DC GENERATOR & MOTOR (Armature Loop & Commutators)
             * Config: { type: 'ac'|'dc', show_rotation: true, loop_label: 'ABCD' }
             */
            generator_motor(cfg) {
                const c = this.getColors();
                const isDC = cfg.motor_type === 'dc' || cfg.type_engine === 'dc' || cfg.type === 'dc';
                const hideTitle = cfg.hide_title === true;
                const titleText = hideTitle ? 'Electromagnetic Machine' : (isDC ? 'DC Motor / Dynamo (Split-Ring Commutator)' : 'AC Generator (Slip Rings)');
                const ringLabel = hideTitle ? 'Component X' : (isDC ? 'Split-Ring Commutator' : 'Slip Rings');
                const meterLabel = hideTitle ? 'M' : (isDC ? 'DC' : 'G');
                const width = 360;
                const height = 220;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="180" y="20" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${titleText}</text>

                    <!-- North Magnetic Pole (Red) -->
                    <rect x="25" y="55" width="45" height="90" rx="4" fill="#dc2626" stroke="#ef4444" stroke-width="2"/>
                    <text x="47" y="110" fill="#ffffff" font-size="24" font-weight="bold" text-anchor="middle">N</text>

                    <!-- South Magnetic Pole (Blue) -->
                    <rect x="290" y="55" width="45" height="90" rx="4" fill="#2563eb" stroke="#3b82f6" stroke-width="2"/>
                    <text x="312" y="110" fill="#ffffff" font-size="24" font-weight="bold" text-anchor="middle">S</text>

                    <!-- Magnetic Field Lines (B) -->
                    <line x1="72" y1="75" x2="288" y2="75" stroke="${c.green}" stroke-width="1.5" stroke-dasharray="3,3" marker-end="url(#dtech-arrow-green)"/>
                    <line x1="72" y1="100" x2="288" y2="100" stroke="${c.green}" stroke-width="1.5" stroke-dasharray="3,3" marker-end="url(#dtech-arrow-green)"/>
                    <line x1="72" y1="125" x2="288" y2="125" stroke="${c.green}" stroke-width="1.5" stroke-dasharray="3,3" marker-end="url(#dtech-arrow-green)"/>
                    <text x="180" y="68" fill="${c.green}" font-size="10" font-weight="bold" text-anchor="middle">Magnetic Field (B)</text>

                    <!-- Armature Rectangular Coil (Perspective ABCD) -->
                    <polygon points="120,68 230,80 210,135 100,123" fill="rgba(245, 158, 11, 0.12)" stroke="${c.yellow}" stroke-width="2.5"/>
                    <text x="115" y="64" fill="${c.yellow}" font-size="11" font-weight="bold">A</text>
                    <text x="235" y="78" fill="${c.yellow}" font-size="11" font-weight="bold">B</text>
                    <text x="215" y="148" fill="${c.yellow}" font-size="11" font-weight="bold">C</text>
                    <text x="95" y="135" fill="${c.yellow}" font-size="11" font-weight="bold">D</text>

                    <!-- Central Axle of Rotation -->
                    <line x1="165" y1="40" x2="165" y2="165" stroke="${c.muted}" stroke-width="2" stroke-dasharray="4,4"/>
                    <!-- Rotation Arrow -->
                    <path d="M 152 48 A 15 10 0 1 1 178 48" fill="none" stroke="${c.cyan}" stroke-width="2" marker-end="url(#dtech-arrow-main)"/>
                    <text x="188" y="46" fill="${c.cyan}" font-size="10" font-weight="bold">ω</text>

                    ${isDC ? `
                    <!-- Split-Ring Commutator -->
                    <path d="M 156 160 A 9 9 0 0 1 174 160" fill="none" stroke="${c.yellow}" stroke-width="4"/>
                    <path d="M 156 165 A 9 9 0 0 0 174 165" fill="none" stroke="${c.yellow}" stroke-width="4"/>
                    <text x="220" y="166" fill="${c.yellow}" font-size="10" font-weight="bold">${ringLabel}</text>
                    ` : `
                    <!-- Slip Rings (Two Separate Rings) -->
                    <ellipse cx="165" cy="155" rx="8" ry="4" fill="none" stroke="${c.yellow}" stroke-width="3"/>
                    <ellipse cx="165" cy="165" rx="8" ry="4" fill="none" stroke="${c.yellow}" stroke-width="3"/>
                    <text x="220" y="162" fill="${c.yellow}" font-size="10" font-weight="bold">${ringLabel}</text>
                    `}

                    <!-- Carbon Brushes -->
                    <rect x="150" y="152" width="4" height="15" fill="#475569"/>
                    <rect x="176" y="152" width="4" height="15" fill="#475569"/>
                    <text x="110" y="164" fill="${c.muted}" font-size="9">Carbon Brushes</text>

                    <!-- External Circuit with Meter / Resistor -->
                    <path d="M 150 160 L 120 160 L 120 195 L 155 195" fill="none" stroke="${c.text}" stroke-width="1.8"/>
                    <path d="M 180 160 L 210 160 L 210 195 L 175 195" fill="none" stroke="${c.text}" stroke-width="1.8"/>
                    <circle cx="165" cy="195" r="11" fill="${c.bg}" stroke="${c.cyan}" stroke-width="2"/>
                    <text x="165" y="199" fill="${c.cyan}" font-size="10" font-weight="bold" text-anchor="middle">${meterLabel}</text>
                </svg>`;
            },

            /**
             * 23. AC SINE WAVE VOLTAGE / CURRENT GRAPH
             * Config: { vmax: 311, show_rms: true, title: 'AC Voltage vs Time' }
             */
            ac_wave_graph(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const vmax = cfg.vmax || 311;
                const title = cfg.title || 'AC Voltage vs Time';
                const vmaxLabel = cfg.vmax_label || '+V_max';
                const vminLabel = cfg.vmin_label || '-V_max';
                const periodLabel = cfg.period_label || 'T';
                const halfPeriodLabel = cfg.half_period_label || 'T/2';
                const hideRms = cfg.hide_rms_formula === true;
                const cy = 110;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <line x1="30" y1="${cy}" x2="315" y2="${cy}" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="45" y1="195" x2="45" y2="25" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <text x="310" y="${cy - 8}" fill="${c.text}" font-size="11" font-weight="bold">t (s)</text>
                    <text x="55" y="30" fill="${c.text}" font-size="11" font-weight="bold">V (Volts)</text>
                    <text x="35" y="${cy + 15}" fill="${c.muted}" font-size="10">0</text>

                    <!-- Title -->
                    <text x="210" y="25" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>

                    <!-- Peak Voltage Lines -->
                    <line x1="45" y1="45" x2="110" y2="45" stroke="${c.muted}" stroke-width="1" stroke-dasharray="2,2"/>
                    <text x="40" y="49" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="end">${vmaxLabel}</text>
                    <circle cx="110" cy="45" r="3.5" fill="${c.yellow}"/>

                    <line x1="45" y1="175" x2="240" y2="175" stroke="${c.muted}" stroke-width="1" stroke-dasharray="2,2"/>
                    <text x="40" y="179" fill="${c.red}" font-size="10" font-weight="bold" text-anchor="end">${vminLabel}</text>
                    <circle cx="240" cy="175" r="3.5" fill="${c.red}"/>

                    <!-- Vrms Reference Line -->
                    ${hideRms ? '' : `
                    <line x1="45" y1="64" x2="290" y2="64" stroke="${c.green}" stroke-width="1.2" stroke-dasharray="3,3"/>
                    <text x="295" y="67" fill="${c.green}" font-size="9" font-weight="bold">V_rms = V_max / √2</text>
                    `}

                    <!-- Sine Wave Curve -->
                    <path d="M 45 ${cy} C 75 45, 80 45, 110 45 C 140 45, 145 ${cy}, 175 ${cy} C 205 ${cy}, 210 175, 240 175 C 270 175, 275 ${cy}, 305 ${cy}" fill="none" stroke="${c.blue}" stroke-width="2.5"/>

                    <!-- Period T markers -->
                    <text x="175" y="${cy + 15}" fill="${c.muted}" font-size="10" text-anchor="middle">${halfPeriodLabel}</text>
                    <text x="305" y="${cy + 15}" fill="${c.muted}" font-size="10" text-anchor="middle">${periodLabel}</text>
                </svg>`;
            },

            /**
             * 24. MOMENTUM & IMPULSE (Collisions: Before & After)
             * Config: { m1: 1500, v1: 20, m2: 1000, v2: 0, vf: '?', type: 'inelastic' }
             */
            momentum_collision(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 220;
                const m1 = cfg.m1 || 1500;
                const m2 = cfg.m2 || 1000;
                const v1 = cfg.v1 !== undefined ? cfg.v1 : 20;
                const v2 = cfg.v2 !== undefined ? cfg.v2 : 0;
                const vfLabel = cfg.vf !== undefined ? cfg.vf : 'v_f = ?';
                const isInelastic = cfg.collision_type !== 'elastic' && cfg.type !== 'elastic';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <!-- Stage 1: Before Collision -->
                    <text x="25" y="24" fill="${c.cyan}" font-size="11" font-weight="bold">BEFORE COLLISION:</text>
                    <line x1="25" y1="88" x2="335" y2="88" stroke="${c.muted}" stroke-width="2"/>

                    <!-- Trolley 1 -->
                    <rect x="50" y="48" width="55" height="35" rx="3" fill="${c.blue}" stroke="#60a5fa" stroke-width="1.8"/>
                    <circle cx="62" cy="85" r="4" fill="${c.text}"/>
                    <circle cx="92" cy="85" r="4" fill="${c.text}"/>
                    <text x="77" y="70" fill="#ffffff" font-size="11" font-weight="bold" text-anchor="middle">${m1} kg</text>
                    <!-- Velocity arrow 1 -->
                    <line x1="110" y1="65" x2="160" y2="65" stroke="${c.yellow}" stroke-width="2.5" marker-end="url(#dtech-arrow-yellow)"/>
                    <text x="135" y="56" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">v₁ = ${v1} m/s</text>

                    <!-- Trolley 2 -->
                    <rect x="210" y="48" width="55" height="35" rx="3" fill="${c.green}" stroke="#34d399" stroke-width="1.8"/>
                    <circle cx="222" cy="85" r="4" fill="${c.text}"/>
                    <circle cx="252" cy="85" r="4" fill="${c.text}"/>
                    <text x="237" y="70" fill="#ffffff" font-size="11" font-weight="bold" text-anchor="middle">${m2} kg</text>
                    ${v2 === 0 ? `
                    <text x="237" y="42" fill="${c.muted}" font-size="10" text-anchor="middle">At rest (v₂ = 0)</text>
                    ` : `
                    <line x1="270" y1="65" x2="305" y2="65" stroke="${c.green}" stroke-width="2" marker-end="url(#dtech-arrow-green)"/>
                    <text x="287" y="56" fill="${c.green}" font-size="10" text-anchor="middle">${v2} m/s</text>
                    `}

                    <!-- Divider -->
                    <line x1="25" y1="108" x2="335" y2="108" stroke="${c.border}" stroke-width="1" stroke-dasharray="4,4"/>

                    <!-- Stage 2: After Collision -->
                    <text x="25" y="130" fill="${c.yellow}" font-size="11" font-weight="bold">AFTER COLLISION (${isInelastic ? 'Inelastic: Bodies Stick Together' : 'Elastic: Separate'}):</text>
                    <line x1="25" y1="195" x2="335" y2="195" stroke="${c.muted}" stroke-width="2"/>

                    ${isInelastic ? `
                    <!-- Coupled Trolleys -->
                    <rect x="115" y="155" width="55" height="35" rx="3" fill="${c.blue}" stroke="#60a5fa" stroke-width="1.8"/>
                    <text x="142" y="177" fill="#ffffff" font-size="10" font-weight="bold" text-anchor="middle">${m1} kg</text>
                    <rect x="170" y="155" width="55" height="35" rx="3" fill="${c.green}" stroke="#34d399" stroke-width="1.8"/>
                    <text x="197" y="177" fill="#ffffff" font-size="10" font-weight="bold" text-anchor="middle">${m2} kg</text>
                    <circle cx="127" cy="192" r="4" fill="${c.text}"/>
                    <circle cx="157" cy="192" r="4" fill="${c.text}"/>
                    <circle cx="182" cy="192" r="4" fill="${c.text}"/>
                    <circle cx="212" cy="192" r="4" fill="${c.text}"/>
                    <!-- Combined final velocity -->
                    <line x1="230" y1="172" x2="285" y2="172" stroke="${c.yellow}" stroke-width="2.5" marker-end="url(#dtech-arrow-yellow)"/>
                    <text x="257" y="162" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="middle">${vfLabel}</text>
                    ` : `
                    <rect x="75" y="155" width="55" height="35" rx="3" fill="${c.blue}" stroke="#60a5fa" stroke-width="1.8"/>
                    <rect x="195" y="155" width="55" height="35" rx="3" fill="${c.green}" stroke="#34d399" stroke-width="1.8"/>
                    <line x1="255" y1="172" x2="295" y2="172" stroke="${c.green}" stroke-width="2" marker-end="url(#dtech-arrow-green)"/>
                    <text x="275" y="162" fill="${c.green}" font-size="10" text-anchor="middle">${vfLabel}</text>
                    `}
                    <text x="180" y="214" fill="${c.cyan}" font-size="10" text-anchor="middle">Conservation of Linear Momentum: Σp_before = Σp_after</text>
                </svg>`;
            },

            /**
             * 25. MAXWELL-BOLTZMANN DISTRIBUTION (Reaction Rates)
             * Config: { compare_temp: true, catalyst: false, ea_label: 'E_a' }
             */
            maxwell_boltzmann(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const hasCatalyst = cfg.catalyst === true;
                const compareT = cfg.compare_temp !== false;
                const hideTempHints = cfg.hide_temp_hints === true;
                const eaX = hasCatalyst ? 200 : 230;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <line x1="40" y1="185" x2="315" y2="185" stroke="${c.text}" stroke-width="2" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="40" y1="185" x2="40" y2="25" stroke="${c.text}" stroke-width="2" marker-end="url(#dtech-arrow-main)"/>
                    <text x="310" y="198" fill="${c.text}" font-size="10" font-weight="bold">Kinetic Energy</text>
                    <text x="25" y="100" fill="${c.muted}" font-size="10" transform="rotate(-90, 25, 100)" text-anchor="middle">Number of Molecules</text>

                    <!-- Shaded Reaction Zone -->
                    <path d="M ${eaX} 185 Q 260 180 300 185 L 300 185 L ${eaX} 185 Z" fill="rgba(245, 158, 11, 0.25)"/>

                    <!-- Curve 1 -->
                    <path d="M 40 185 Q 90 35 125 45 Q 165 60 220 150 Q 260 180 300 185" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
                    <text x="125" y="40" fill="${c.blue}" font-size="10" font-weight="bold" text-anchor="middle">${hideTempHints ? 'Curve P' : 'T₁ (Lower temp)'}</text>

                    ${compareT ? `
                    <!-- Curve 2 -->
                    <path d="M 40 185 Q 110 75 155 80 Q 205 88 245 145 Q 275 175 305 185" fill="none" stroke="${c.red}" stroke-width="2.2" stroke-dasharray="4,2"/>
                    <text x="180" y="95" fill="${c.red}" font-size="10" font-weight="bold">${hideTempHints ? 'Curve Q' : 'T₂ (Higher temp)'}</text>
                    ` : ''}

                    <!-- Activation Energy Line Ea -->
                    <line x1="${eaX}" y1="35" x2="${eaX}" y2="185" stroke="${c.yellow}" stroke-width="2" stroke-dasharray="3,3"/>
                    <text x="${eaX}" y="30" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="middle">${cfg.ea_label || 'E_a'}</text>

                    ${hasCatalyst ? `
                    <line x1="240" y1="35" x2="240" y2="185" stroke="${c.muted}" stroke-width="1.5" stroke-dasharray="2,2"/>
                    <text x="240" y="30" fill="${c.muted}" font-size="10" text-anchor="middle">E_a (uncat)</text>
                    <text x="${eaX}" y="45" fill="${c.green}" font-size="9" text-anchor="middle">Catalyzed E_a</text>
                    ` : `
                    <text x="${eaX + 25}" y="140" fill="${c.yellow}" font-size="9">E ≥ E_a</text>
                    `}
                </svg>`;
            },

            /**
             * 26. TRIGONOMETRIC FUNCTION GRAPH
             * Config: { func: 'sin'|'cos', a: 1, k: 1, title: 'f(x) = sin(x)' }
             */
            trig_graph(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const isCos = cfg.func === 'cos';
                const amp = Number(cfg.a !== undefined ? cfg.a : 1);
                const absA = Math.abs(amp);
                const q = Number(cfg.q !== undefined ? cfg.q : 0);
                const maxY = q + absA;
                const minY = q - absA;
                const title = cfg.title || (isCos ? `y = ${amp === 1 ? '' : amp}cos(x)${q ? (q > 0 ? ' + ' + q : ' - ' + Math.abs(q)) : ''}` : `y = ${amp === 1 ? '' : amp}sin(x)${q ? (q > 0 ? ' + ' + q : ' - ' + Math.abs(q)) : ''}`);
                const cy = 110;
                const yMid = q === 0 ? cy : (q > 0 ? 85 : 135);
                const halfH = q === 0 ? 55 : 40;
                const yTop = yMid - halfH;
                const yBot = yMid + halfH;
                const yStart = amp >= 0 ? yTop : yBot;
                const yOpp = amp >= 0 ? yBot : yTop;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <line x1="30" y1="${cy}" x2="325" y2="${cy}" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="50" y1="195" x2="50" y2="25" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <text x="320" y="${cy - 8}" fill="${c.text}" font-size="11" font-weight="bold">x</text>
                    <text x="60" y="30" fill="${c.text}" font-size="11" font-weight="bold">y</text>
                    <text x="40" y="${cy + 15}" fill="${c.muted}" font-size="10">0°</text>

                    <!-- Degree Marks on X Axis -->
                    <text x="115" y="${cy + 15}" fill="${c.muted}" font-size="9" text-anchor="middle">90°</text>
                    <text x="180" y="${cy + 15}" fill="${c.muted}" font-size="9" text-anchor="middle">180°</text>
                    <text x="245" y="${cy + 15}" fill="${c.muted}" font-size="9" text-anchor="middle">270°</text>
                    <text x="310" y="${cy + 15}" fill="${c.muted}" font-size="9" text-anchor="middle">360°</text>

                    ${q !== 0 ? `<line x1="50" y1="${yMid}" x2="315" y2="${yMid}" stroke="${c.muted}" stroke-width="1" stroke-dasharray="3,3"/>` : ''}

                    <!-- Amplitude Markers -->
                    <line x1="45" y1="${yTop}" x2="55" y2="${yTop}" stroke="${c.text}" stroke-width="1.5"/>
                    <text x="40" y="${yTop + 4}" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="end">${maxY}</text>
                    <line x1="45" y1="${yBot}" x2="55" y2="${yBot}" stroke="${c.text}" stroke-width="1.5"/>
                    <text x="40" y="${yBot + 4}" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="end">${minY}</text>

                    <!-- Title -->
                    <text x="220" y="24" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>

                    ${isCos ? `
                    <path d="M 50 ${yStart} C 85 ${yStart}, 95 ${yMid}, 115 ${yMid} C 135 ${yMid}, 150 ${yOpp}, 180 ${yOpp} C 210 ${yOpp}, 225 ${yMid}, 245 ${yMid} C 265 ${yMid}, 280 ${yStart}, 310 ${yStart}" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
                    <circle cx="50" cy="${yStart}" r="4" fill="${c.yellow}"/>
                    <circle cx="180" cy="${yOpp}" r="4" fill="${c.yellow}"/>
                    <circle cx="310" cy="${yStart}" r="4" fill="${c.yellow}"/>
                    ` : `
                    <path d="M 50 ${yMid} C 75 ${yMid}, 90 ${yStart}, 115 ${yStart} C 140 ${yStart}, 155 ${yMid}, 180 ${yMid} C 205 ${yMid}, 220 ${yOpp}, 245 ${yOpp} C 270 ${yOpp}, 290 ${yMid}, 310 ${yMid}" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
                    <circle cx="115" cy="${yStart}" r="4" fill="${c.yellow}"/>
                    <circle cx="245" cy="${yOpp}" r="4" fill="${c.yellow}"/>
                    `}
                </svg>`;
            },

            /**
             * 27. ANALYTICAL GEOMETRY (Line Segments, Angles, Circles)
             * Config: { shape: 'segment'|'circle', p1: 'A(2; 5)', p2: 'B(8; -3)', midpoint: 'M' }
             */
            analytical_geometry(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const isCircle = cfg.shape === 'circle';
                const p1Label = cfg.p1 || 'A(2; 5)';
                const p2Label = cfg.p2 || 'B(8; 1)';
                const midLabel = cfg.midpoint || 'M';

                if (cfg.mode === 'compass_vector' || (cfg.vx !== undefined && cfg.vy !== undefined)) {
                    const vx = Number(cfg.vx || 0);
                    const vy = Number(cfg.vy || 0);
                    const ox = 170;
                    const oy = 108;
                    const maxVal = Math.max(Math.abs(vx), Math.abs(vy), 1);
                    const sx = ox + (vx / maxVal) * 95;
                    const sy = oy - (vy / maxVal) * 68;
                    const labelText = cfg.vector_label || `R(${vx}; ${vy})`;
                    const labelY = sy >= oy ? Math.min(198, sy + 16) : Math.max(22, sy - 10);
                    return `
                    <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                        ${this.getDefs()}
                        <line x1="35" y1="${oy}" x2="305" y2="${oy}" stroke="${c.muted}" stroke-width="1.5" stroke-dasharray="3,3"/>
                        <line x1="${ox}" y1="22" x2="${ox}" y2="195" stroke="${c.muted}" stroke-width="1.5" stroke-dasharray="3,3"/>
                        <text x="${ox}" y="15" fill="${c.text}" font-size="10" font-weight="bold" text-anchor="middle">N</text>
                        <text x="${ox}" y="206" fill="${c.text}" font-size="10" font-weight="bold" text-anchor="middle">S</text>
                        <text x="314" y="${oy + 4}" fill="${c.text}" font-size="10" font-weight="bold">E</text>
                        <text x="20" y="${oy + 4}" fill="${c.text}" font-size="10" font-weight="bold">W</text>
                        <line x1="${ox}" y1="${oy}" x2="${sx}" y2="${oy}" stroke="${c.blue}" stroke-width="1.6" stroke-dasharray="4,3"/>
                        <line x1="${sx}" y1="${oy}" x2="${sx}" y2="${sy}" stroke="${c.blue}" stroke-width="1.6" stroke-dasharray="4,3"/>
                        <line x1="${ox}" y1="${oy}" x2="${sx}" y2="${sy}" stroke="${c.yellow}" stroke-width="2.5" marker-end="url(#dtech-arrow-yellow)"/>
                        <circle cx="${ox}" cy="${oy}" r="3.5" fill="${c.text}"/>
                        <text x="${sx}" y="${labelY}" fill="${c.yellow}" font-size="10.5" font-weight="bold" text-anchor="middle">${labelText}</text>
                    </svg>`;
                }

                const parseCoords = (str) => {
                    const m = /\((-?\d+(?:\.\d+)?)\s*;\s*(-?\d+(?:\.\d+)?)\)/.exec(String(str || ''));
                    return m ? [Number(m[1]), Number(m[2])] : null;
                };
                const c1 = (cfg.x1 !== undefined && cfg.y1 !== undefined) ? [Number(cfg.x1), Number(cfg.y1)] : parseCoords(p1Label);
                const c2 = (cfg.x2 !== undefined && cfg.y2 !== undefined) ? [Number(cfg.x2), Number(cfg.y2)] : parseCoords(p2Label);
                const hasNumericSeg = !isCircle && c1 && c2 && Number.isFinite(c1[0]) && Number.isFinite(c1[1]) && Number.isFinite(c2[0]) && Number.isFinite(c2[1]);

                let ox = 75, oy = 150, sx1 = 105, sy1 = 60, sx2 = 265, sy2 = 140;
                if (hasNumericSeg) {
                    const hasNeg = c1[0] < 0 || c2[0] < 0 || c1[1] < 0 || c2[1] < 0;
                    ox = hasNeg ? 170 : 75;
                    oy = hasNeg ? 108 : 155;
                    const maxX = Math.max(Math.abs(c1[0]), Math.abs(c2[0]), 1);
                    const maxY = Math.max(Math.abs(c1[1]), Math.abs(c2[1]), 1);
                    const scaleX = hasNeg ? (110 / maxX) : (200 / maxX);
                    const scaleY = hasNeg ? (70 / maxY) : (105 / maxY);
                    sx1 = ox + c1[0] * scaleX;
                    sy1 = oy - c1[1] * scaleY;
                    sx2 = ox + c2[0] * scaleX;
                    sy2 = oy - c2[1] * scaleY;
                }
                const showMid = cfg.show_midpoint !== false;
                const showIncl = cfg.show_inclination === true || (cfg.show_inclination !== false && !hasNumericSeg);

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <line x1="25" y1="${oy}" x2="315" y2="${oy}" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="${ox}" y1="195" x2="${ox}" y2="25" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <text x="310" y="${oy - 8}" fill="${c.text}" font-size="11" font-weight="bold">x</text>
                    <text x="${ox + 8}" y="30" fill="${c.text}" font-size="11" font-weight="bold">y</text>
                    <text x="${ox - 12}" y="${oy + 14}" fill="${c.muted}" font-size="10">0</text>

                    ${isCircle ? `
                    <!-- Circle centered at (175, 110) -->
                    <circle cx="175" cy="110" r="50" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
                    <circle cx="175" cy="110" r="3.5" fill="${c.yellow}"/>
                    <text x="175" y="100" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">O(0; 0)</text>
                    <!-- Tangent Line at P -->
                    <circle cx="210" cy="75" r="4" fill="${c.red}"/>
                    <text x="220" y="70" fill="${c.red}" font-size="11" font-weight="bold">P(x₁; y₁)</text>
                    <!-- Radius to Tangent -->
                    <line x1="175" y1="110" x2="210" y2="75" stroke="${c.green}" stroke-width="1.8"/>
                    <!-- Tangent Line perpendicular -->
                    <line x1="170" y1="35" x2="250" y2="115" stroke="${c.yellow}" stroke-width="2"/>
                    <text x="245" y="130" fill="${c.yellow}" font-size="10">Tangent Line</text>
                    ` : `
                    <!-- Line Segment -->
                    <line x1="${sx1}" y1="${sy1}" x2="${sx2}" y2="${sy2}" stroke="${c.blue}" stroke-width="2.5"/>
                    <circle cx="${sx1}" cy="${sy1}" r="4.5" fill="${c.green}"/>
                    <text x="${sx1}" y="${sy1 >= oy ? Math.min(198, sy1 + 15) : Math.max(18, sy1 - 10)}" fill="${c.green}" font-size="10.5" font-weight="bold" text-anchor="middle">${p1Label}</text>

                    <circle cx="${sx2}" cy="${sy2}" r="4.5" fill="${c.green}"/>
                    <text x="${sx2}" y="${sy2 >= oy ? Math.min(198, sy2 + 15) : Math.max(18, sy2 - 10)}" fill="${c.green}" font-size="10.5" font-weight="bold" text-anchor="middle">${p2Label}</text>

                    ${showMid ? `
                    <circle cx="${(sx1 + sx2) / 2}" cy="${(sy1 + sy2) / 2}" r="4" fill="${c.yellow}"/>
                    <text x="${(sx1 + sx2) / 2 + 8}" y="${(sy1 + sy2) / 2 - 6}" fill="${c.yellow}" font-size="10" font-weight="bold">${midLabel}</text>
                    ` : ''}

                    ${showIncl ? `
                    <line x1="${sx1}" y1="${sy1}" x2="290" y2="${sy1}" stroke="${c.muted}" stroke-width="1" stroke-dasharray="3,3"/>
                    <text x="${Math.min(240, (sx1 + sx2) / 2)}" y="${sy1 - 6}" fill="${c.cyan}" font-size="10">Inclination angle θ</text>
                    ` : ''}
                    `}
                </svg>`;
            },

            /**
             * 28. HUMAN EYE ANATOMY (Accommodation & Vision Defect)
             * Config: { show_names: false }
             */
            eye_anatomy(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 220;
                const hideNames = cfg.show_names === false;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="180" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">Structure of the Human Eye</text>

                    <!-- Eyeball Outer Wall (Sclera) -->
                    <path d="M 100 65 A 85 85 0 1 1 100 155 Q 70 110 100 65" fill="rgba(30, 41, 59, 0.4)" stroke="${c.border}" stroke-width="2.5"/>

                    <!-- Cornea -->
                    <path d="M 100 65 Q 60 110 100 155" fill="none" stroke="${c.cyan}" stroke-width="2.5"/>
                    <text x="65" y="60" fill="${c.cyan}" font-size="10" font-weight="bold">${hideNames ? 'A' : 'A (Cornea)'}</text>
                    <line x1="75" y1="65" x2="88" y2="90" stroke="${c.cyan}" stroke-width="1"/>

                    <!-- Iris & Pupil -->
                    <line x1="105" y1="75" x2="115" y2="92" stroke="${c.yellow}" stroke-width="3"/>
                    <line x1="105" y1="145" x2="115" y2="128" stroke="${c.yellow}" stroke-width="3"/>
                    <text x="95" y="168" fill="${c.yellow}" font-size="10" font-weight="bold">${hideNames ? 'B' : 'B (Iris &amp; Pupil)'}</text>

                    <!-- Ciliary Body & Suspensory Ligaments -->
                    <circle cx="125" cy="80" r="5" fill="${c.red}"/>
                    <circle cx="125" cy="140" r="5" fill="${c.red}"/>
                    <line x1="125" y1="85" x2="132" y2="95" stroke="${c.muted}" stroke-width="1.5"/>
                    <line x1="125" y1="135" x2="132" y2="125" stroke="${c.muted}" stroke-width="1.5"/>
                    <text x="145" y="68" fill="${c.red}" font-size="10" font-weight="bold">${hideNames ? 'C' : 'C (Ciliary Body)'}</text>

                    <!-- Biconvex Lens -->
                    <ellipse cx="134" cy="110" rx="9" ry="18" fill="rgba(59, 130, 246, 0.3)" stroke="${c.blue}" stroke-width="2.2"/>
                    <text x="140" y="138" fill="${c.blue}" font-size="10" font-weight="bold">${hideNames ? 'D' : 'D (Lens)'}</text>

                    <!-- Retina -->
                    <path d="M 140 50 A 75 75 0 0 1 245 110 A 75 75 0 0 1 140 170" fill="none" stroke="${c.yellow}" stroke-width="2.5"/>
                    <text x="240" y="55" fill="${c.yellow}" font-size="10" font-weight="bold">${hideNames ? 'E' : 'E (Retina)'}</text>

                    <!-- Yellow Spot / Fovea -->
                    <circle cx="250" cy="110" r="4" fill="${c.green}"/>
                    <text x="258" y="108" fill="${c.green}" font-size="9" font-weight="bold">${hideNames ? 'G' : 'Fovea'}</text>

                    <!-- Optic Nerve -->
                    <path d="M 235 125 L 295 145 L 295 160 L 230 140" fill="${c.border}" stroke="${c.text}" stroke-width="1.5"/>
                    <text x="300" y="156" fill="${c.text}" font-size="10" font-weight="bold">${hideNames ? 'F' : 'F (Optic Nerve)'}</text>
                </svg>`;
            },

            /**
             * 29. HUMAN EAR ANATOMY (Hearing & Balance)
             * Config: { show_names: false }
             */
            ear_anatomy(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 220;
                const hideNames = cfg.show_names === false;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="180" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">Structure of the Human Ear</text>

                    <!-- Pinna -->
                    <path d="M 55 45 C 25 70, 25 145, 55 170 C 65 180, 75 165, 70 150 C 50 140, 50 80, 70 70 Z" fill="rgba(59, 130, 246, 0.15)" stroke="${c.blue}" stroke-width="2"/>
                    <text x="45" y="40" fill="${c.blue}" font-size="10" font-weight="bold">${hideNames ? 'A' : 'A (Pinna)'}</text>

                    <!-- Auditory Canal -->
                    <path d="M 70 95 L 145 95 M 70 120 L 145 120" stroke="${c.text}" stroke-width="2"/>
                    <text x="105" y="90" fill="${c.muted}" font-size="9" text-anchor="middle">${hideNames ? '' : 'Auditory Canal'}</text>

                    <!-- Tympanum -->
                    <line x1="145" y1="90" x2="152" y2="125" stroke="${c.red}" stroke-width="3"/>
                    <text x="125" y="142" fill="${c.red}" font-size="10" font-weight="bold">${hideNames ? 'B' : 'B (Tympanum)'}</text>

                    <!-- Ossicles -->
                    <path d="M 152 105 L 165 100 L 175 105 L 182 108" fill="none" stroke="${c.yellow}" stroke-width="3"/>
                    <text x="175" y="92" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">${hideNames ? 'C' : 'C (Ossicles)'}</text>

                    <!-- Semicircular Canals -->
                    <circle cx="215" cy="80" r="16" fill="none" stroke="${c.green}" stroke-width="2.5"/>
                    <circle cx="225" cy="72" r="14" fill="none" stroke="${c.green}" stroke-width="2.5"/>
                    <text x="250" y="68" fill="${c.green}" font-size="10" font-weight="bold">${hideNames ? 'D' : 'D (Semicircular Canals)'}</text>

                    <!-- Cochlea -->
                    <path d="M 215 110 C 235 110, 245 125, 235 140 C 225 150, 210 145, 210 135 C 210 125, 222 125, 222 132" fill="none" stroke="${c.cyan}" stroke-width="3"/>
                    <text x="255" y="136" fill="${c.cyan}" font-size="10" font-weight="bold">${hideNames ? 'E' : 'E (Cochlea)'}</text>

                    <!-- Auditory Nerve -->
                    <line x1="240" y1="125" x2="315" y2="125" stroke="${c.text}" stroke-width="3" stroke-dasharray="4,2"/>
                    <text x="315" y="120" fill="${c.text}" font-size="10" font-weight="bold">${hideNames ? 'F' : 'Auditory Nerve'}</text>

                    <!-- Eustachian Tube -->
                    <line x1="175" y1="125" x2="195" y2="175" stroke="${c.muted}" stroke-width="2.5"/>
                    <text x="210" y="180" fill="${c.muted}" font-size="9">${hideNames ? 'G' : 'Eustachian Tube'}</text>
                </svg>`;
            },

            /**
             * 30. DNA NUCLEOTIDE & BASE-PAIRING (Phosphate, Sugar, Base)
             * Config: { base1: 'A', base2: 'T', bonds: 2 }
             */
            dna_nucleotide(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const b1 = cfg.base1 || 'Adenine (A)';
                const b2 = cfg.base2 || 'Thymine (T)';
                const bonds = cfg.bonds || 2;
                const hideHints = cfg.hide_hints === true;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="20" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${hideHints ? 'DNA Molecular Segment' : 'DNA Nucleotide Pair &amp; Hydrogen Bonding'}</text>

                    <!-- Nucleotide 1 (Left) -->
                    <!-- Phosphate Group (P) -->
                    <circle cx="50" cy="65" r="16" fill="${c.yellow}" stroke="#fbbf24" stroke-width="2"/>
                    <text x="50" y="70" fill="#000000" font-size="12" font-weight="bold" text-anchor="middle">${hideHints ? 'X' : 'P'}</text>
                    <text x="50" y="42" fill="${c.yellow}" font-size="9" text-anchor="middle">${hideHints ? 'Part X' : 'Phosphate'}</text>

                    <!-- Deoxyribose Pentose Sugar (S) -->
                    <polygon points="90,85 110,65 130,85 122,112 98,112" fill="${c.blue}" stroke="#60a5fa" stroke-width="2"/>
                    <text x="110" y="94" fill="#ffffff" font-size="11" font-weight="bold" text-anchor="middle">${hideHints ? 'Y' : 'S'}</text>
                    <line x1="66" y1="65" x2="90" y2="80" stroke="${c.text}" stroke-width="2"/>
                    <text x="110" y="128" fill="${c.blue}" font-size="9" text-anchor="middle">${hideHints ? 'Part Y' : 'Deoxyribose'}</text>

                    <!-- Base 1 -->
                    <rect x="130" y="73" width="45" height="26" rx="3" fill="#dc2626" stroke="#ef4444" stroke-width="1.8"/>
                    <text x="152" y="90" fill="#ffffff" font-size="11" font-weight="bold" text-anchor="middle">${b1.charAt(0)}</text>

                    <!-- Hydrogen Bonds in Middle -->
                    ${bonds === 3 ? `
                    <line x1="178" y1="78" x2="198" y2="78" stroke="${c.cyan}" stroke-width="2" stroke-dasharray="3,2"/>
                    <line x1="178" y1="86" x2="198" y2="86" stroke="${c.cyan}" stroke-width="2" stroke-dasharray="3,2"/>
                    <line x1="178" y1="94" x2="198" y2="94" stroke="${c.cyan}" stroke-width="2" stroke-dasharray="3,2"/>
                    <text x="188" y="112" fill="${c.cyan}" font-size="8" text-anchor="middle">${hideHints ? 'Bond Z' : '3 H-bonds'}</text>
                    ` : `
                    <line x1="178" y1="81" x2="198" y2="81" stroke="${c.cyan}" stroke-width="2" stroke-dasharray="3,2"/>
                    <line x1="178" y1="91" x2="198" y2="91" stroke="${c.cyan}" stroke-width="2" stroke-dasharray="3,2"/>
                    <text x="188" y="112" fill="${c.cyan}" font-size="8" text-anchor="middle">${hideHints ? 'Bond Z' : '2 H-bonds'}</text>
                    `}

                    <!-- Base 2 (Right) -->
                    <rect x="201" y="73" width="45" height="26" rx="3" fill="#16a34a" stroke="#22c55e" stroke-width="1.8"/>
                    <text x="223" y="90" fill="#ffffff" font-size="11" font-weight="bold" text-anchor="middle">${b2.charAt(0)}</text>

                    <!-- Sugar 2 (Right) -->
                    <polygon points="286,85 266,65 246,85 254,112 278,112" fill="${c.blue}" stroke="#60a5fa" stroke-width="2"/>
                    <text x="266" y="94" fill="#ffffff" font-size="11" font-weight="bold" text-anchor="middle">${hideHints ? 'Y' : 'S'}</text>

                    <!-- Phosphate 2 (Right) -->
                    <circle cx="310" cy="115" r="16" fill="${c.yellow}" stroke="#fbbf24" stroke-width="2"/>
                    <text x="310" y="120" fill="#000000" font-size="12" font-weight="bold" text-anchor="middle">${hideHints ? 'X' : 'P'}</text>
                    <line x1="282" y1="105" x2="295" y2="112" stroke="${c.text}" stroke-width="2"/>

                    <!-- Footer Note -->
                    ${hideHints ? '' : `<text x="170" y="180" fill="${c.muted}" font-size="10" text-anchor="middle">Complementary Base Pairing Rule: A = T and G ≡ C</text>`}
                </svg>`;
            },

            /**
             * 31. REFLEX ARC (Spinal Cord & Neurons)
             * Config: { stimulus: 'Heat/Pinprick', effector: 'Biceps Muscle' }
             */
            reflex_arc(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 220;
                const hideLabels = cfg.hide_labels === true;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="180" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">Neural Pathway of a Reflex Arc</text>

                    <!-- Spinal Cord Cross Section -->
                    <rect x="185" y="45" width="145" height="135" rx="20" fill="rgba(51, 65, 85, 0.4)" stroke="${c.border}" stroke-width="2"/>
                    <path d="M 210 80 Q 235 95 245 110 Q 235 125 210 140 Q 225 110 210 80" fill="rgba(148, 163, 184, 0.5)"/>
                    <path d="M 305 80 Q 280 95 270 110 Q 280 125 305 140 Q 290 110 305 80" fill="rgba(148, 163, 184, 0.5)"/>
                    <line x1="245" y1="110" x2="270" y2="110" stroke="rgba(148, 163, 184, 0.5)" stroke-width="6"/>
                    <text x="257" y="64" fill="${c.muted}" font-size="9" text-anchor="middle">Spinal Cord</text>

                    <!-- Interneuron -->
                    <line x1="230" y1="88" x2="230" y2="132" stroke="${c.green}" stroke-width="2.5"/>
                    <circle cx="230" cy="110" r="3.5" fill="${c.green}"/>
                    <text x="255" y="128" fill="${c.green}" font-size="9" font-weight="bold">${hideLabels ? 'Part C' : 'Interneuron'}</text>

                    <!-- Receptor -->
                    <rect x="25" y="70" width="35" height="24" rx="4" fill="${c.red}" opacity="0.3" stroke="${c.red}" stroke-width="1.5"/>
                    <text x="42" y="85" fill="${c.red}" font-size="9" font-weight="bold" text-anchor="middle">${hideLabels ? 'Part A' : 'Receptor'}</text>

                    <!-- Sensory Neuron -->
                    <path d="M 60 82 Q 130 75 160 70 Q 170 65 185 88 L 228 88" fill="none" stroke="${c.blue}" stroke-width="2" marker-end="url(#dtech-arrow-blue)"/>
                    <circle cx="155" cy="68" r="6" fill="${c.blue}"/>
                    <text x="120" y="60" fill="${c.blue}" font-size="9" font-weight="bold">${hideLabels ? 'Part B' : 'Sensory Neuron'}</text>
                    <text x="155" y="52" fill="${c.muted}" font-size="8" text-anchor="middle">${hideLabels ? 'Swelling X' : 'Ganglion'}</text>

                    <!-- Motor Neuron -->
                    <path d="M 228 132 L 185 132 Q 140 145 75 145" fill="none" stroke="${c.yellow}" stroke-width="2" marker-end="url(#dtech-arrow-yellow)"/>
                    <text x="125" y="140" fill="${c.yellow}" font-size="9" font-weight="bold">${hideLabels ? 'Part D' : 'Motor Neuron'}</text>

                    <!-- Effector -->
                    <ellipse cx="45" cy="145" rx="20" ry="12" fill="${c.green}" opacity="0.4" stroke="${c.green}" stroke-width="1.8"/>
                    <text x="45" y="148" fill="${c.green}" font-size="9" font-weight="bold" text-anchor="middle">${hideLabels ? 'Part E' : 'Effector'}</text>

                    <text x="180" y="205" fill="${c.cyan}" font-size="9" text-anchor="middle">Receptor → Sensory Neuron → Interneuron → Motor Neuron → Effector</text>
                </svg>`;
            },

            /**
             * 32. WORK-ENERGY TRACK / ROLLER COASTER (Mechanical Energy Conservation)
             * Config: { h1: 20, h2: 12, mass: 50, track_label: 'Frictionless Track' }
             */
            work_energy_track(cfg) {
                const c = this.getColors();
                const width = 350;
                const height = 210;
                const h1 = cfg.h1 || 20;
                const h2 = cfg.h2 || 12;
                const m = cfg.mass || 50;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <line x1="20" y1="180" x2="330" y2="180" stroke="${c.text}" stroke-width="2"/>
                    <text x="325" y="195" fill="${c.muted}" font-size="10">Ground (h = 0)</text>

                    <!-- Track Curve -->
                    <path d="M 35 50 Q 80 50 120 120 Q 150 180 175 180 Q 210 180 240 130 Q 260 100 280 100 Q 305 100 325 150" fill="none" stroke="${c.blue}" stroke-width="3"/>

                    <!-- Point A (Peak) -->
                    <circle cx="50" cy="50" r="5" fill="${c.yellow}"/>
                    <rect x="42" y="38" width="16" height="12" rx="2" fill="${c.yellow}"/>
                    <text x="50" y="32" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="middle">A (${m} kg)</text>
                    <line x1="50" y1="50" x2="50" y2="180" stroke="${c.yellow}" stroke-width="1.2" stroke-dasharray="3,3"/>
                    <text x="60" y="115" fill="${c.yellow}" font-size="10" font-weight="bold">h₁ = ${h1}m</text>

                    <!-- Point B (Bottom) -->
                    <circle cx="175" cy="180" r="5" fill="${c.green}"/>
                    <text x="175" y="172" fill="${c.green}" font-size="11" font-weight="bold" text-anchor="middle">B (v_max)</text>

                    <!-- Point C (Second Crest) -->
                    <circle cx="280" cy="100" r="5" fill="${c.cyan}"/>
                    <text x="280" y="92" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="middle">C</text>
                    <line x1="280" y1="100" x2="280" y2="180" stroke="${c.cyan}" stroke-width="1.2" stroke-dasharray="3,3"/>
                    <text x="290" y="145" fill="${c.cyan}" font-size="10" font-weight="bold">h₂ = ${h2}m</text>

                    <text x="180" y="20" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="middle">Conservation of Mechanical Energy: E_mech = E_k + E_p</text>
                </svg>`;
            },
            /**
             * 33. HUMAN KARYOTYPE CHART
             * Config: { condition: 'normal'|'down_syndrome', sex: 'male'|'female' }
             */
            karyotype_chart(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 230;
                const isDown = cfg.condition === 'down_syndrome';
                const isMale = cfg.sex !== 'female';
                const title = cfg.title || 'Human Somatic Karyotype (Metaphase Spread)';

                // Render 4 rows of chromosome pairs: 1-6, 7-12, 13-18, 19-22 + Sex
                let pairsSvg = '';
                const rows = [
                    [1, 2, 3, 4, 5, 6],
                    [7, 8, 9, 10, 11, 12],
                    [13, 14, 15, 16, 17, 18],
                    [19, 20, 21, 22]
                ];

                rows.forEach((row, rIdx) => {
                    const y = 50 + rIdx * 40;
                    row.forEach((num, cIdx) => {
                        const x = 40 + cIdx * 50;
                        const is21 = num === 21 && isDown;
                        const col = is21 ? c.yellow : c.blue;
                        const chH = Math.max(14, 26 - num * 0.5);

                        // Left chromatid
                        pairsSvg += `<rect x="${x - 5}" y="${y}" width="3.5" height="${chH}" rx="1.5" fill="${col}"/>`;
                        // Right chromatid
                        pairsSvg += `<rect x="${x + 2}" y="${y}" width="3.5" height="${chH}" rx="1.5" fill="${col}"/>`;
                        if (is21) {
                            // Extra 3rd chromosome for Trisomy 21
                            pairsSvg += `<rect x="${x + 9}" y="${y}" width="3.5" height="${chH}" rx="1.5" fill="${col}"/>`;
                        }
                        pairsSvg += `<text x="${x + (is21 ? 4 : 0)}" y="${y + chH + 10}" fill="${c.muted}" font-size="8" text-anchor="middle">${num}</text>`;
                    });
                });

                // Sex Chromosomes (Pair 23) in row 4
                const sexX = 260;
                const sexY = 170;
                const hideSex = cfg.hide_sex_label === true;
                pairsSvg += `<rect x="${sexX}" y="${sexY}" width="4" height="24" rx="2" fill="${c.green}"/>`;
                if (isMale) {
                    pairsSvg += `<rect x="${sexX + 8}" y="${sexY + 10}" width="4" height="14" rx="2" fill="${c.yellow}"/>`;
                    pairsSvg += `<text x="${sexX + 6}" y="${sexY + 32}" fill="${c.green}" font-size="8" font-weight="bold" text-anchor="middle">${hideSex ? '23' : '23 (XY)'}</text>`;
                } else {
                    pairsSvg += `<rect x="${sexX + 8}" y="${sexY}" width="4" height="24" rx="2" fill="${c.green}"/>`;
                    pairsSvg += `<text x="${sexX + 6}" y="${sexY + 32}" fill="${c.green}" font-size="8" font-weight="bold" text-anchor="middle">${hideSex ? '23' : '23 (XX)'}</text>`;
                }

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="180" y="20" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                    ${pairsSvg}
                    <text x="180" y="222" fill="${c.cyan}" font-size="9" text-anchor="middle">Autosomes: Pairs 1–22 | Sex Chromosomes: Pair 23</text>
                </svg>`;
            },

            /**
             * 34. MEIOSIS PHASES & CROSSING OVER
             * Config: { stage: 'prophase_1'|'metaphase_1'|'anaphase_1' }
             */
            meiosis_stages(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 220;
                const stage = cfg.stage || 'prophase_1';
                const isMeta = stage === 'metaphase_1';
                const isAna = stage === 'anaphase_1';
                const hideStage = cfg.hide_stage_name === true;
                const titleText = hideStage ? 'Meiosis Stage Diagram' : `Meiosis: ${isMeta ? 'Metaphase I (Random Alignment)' : (isAna ? 'Anaphase I (Disjunction)' : 'Prophase I (Crossing Over)')}`;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="180" y="20" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${titleText}</text>

                    <!-- Cell Membrane -->
                    <circle cx="180" cy="120" r="85" fill="rgba(30, 41, 59, 0.4)" stroke="${c.border}" stroke-width="2"/>

                    ${isAna ? `
                    <!-- Centrosomes & Spindle Fibers -->
                    <circle cx="180" cy="45" r="4" fill="${c.yellow}"/>
                    <circle cx="180" cy="195" r="4" fill="${c.yellow}"/>
                    <line x1="180" y1="45" x2="150" y2="85" stroke="${c.muted}" stroke-width="1" stroke-dasharray="2,2"/>
                    <line x1="180" y1="45" x2="210" y2="85" stroke="${c.muted}" stroke-width="1" stroke-dasharray="2,2"/>
                    <line x1="180" y1="195" x2="150" y2="155" stroke="${c.muted}" stroke-width="1" stroke-dasharray="2,2"/>
                    <line x1="180" y1="195" x2="210" y2="155" stroke="${c.muted}" stroke-width="1" stroke-dasharray="2,2"/>

                    <!-- Homologous Chromosomes Moving to Opposite Poles -->
                    <!-- Top Pole -->
                    <path d="M 142 80 L 150 92 L 158 80 M 142 98 L 150 92 L 158 98" stroke="${c.blue}" stroke-width="3" fill="none"/>
                    <path d="M 202 80 L 210 92 L 218 80 M 202 98 L 210 92 L 218 98" stroke="${c.red}" stroke-width="3" fill="none"/>
                    <!-- Bottom Pole -->
                    <path d="M 142 160 L 150 148 L 158 160 M 142 142 L 150 148 L 158 142" stroke="${c.blue}" stroke-width="3" fill="none"/>
                    <path d="M 202 160 L 210 148 L 218 160 M 202 142 L 210 148 L 218 142" stroke="${c.red}" stroke-width="3" fill="none"/>
                    ${hideStage ? '' : `<text x="180" y="125" fill="${c.cyan}" font-size="10" text-anchor="middle">Whole chromosomes pull apart</text>`}
                    ` : (isMeta ? `
                    <!-- Equatorial Plate Line -->
                    <line x1="100" y1="120" x2="260" y2="120" stroke="${c.muted}" stroke-width="1" stroke-dasharray="3,3"/>
                    <text x="270" y="124" fill="${c.muted}" font-size="9">Equator</text>

                    <!-- Double row of homologous pairs -->
                    <rect x="150" y="90" width="8" height="24" rx="2" fill="${c.blue}"/>
                    <rect x="162" y="90" width="8" height="24" rx="2" fill="${c.red}"/>
                    <rect x="190" y="90" width="8" height="24" rx="2" fill="${c.red}"/>
                    <rect x="202" y="90" width="8" height="24" rx="2" fill="${c.blue}"/>
                    <!-- Spindle fibers to poles -->
                    <circle cx="180" cy="45" r="4" fill="${c.yellow}"/>
                    <circle cx="180" cy="195" r="4" fill="${c.yellow}"/>
                    <line x1="180" y1="45" x2="154" y2="90" stroke="${c.muted}" stroke-width="1" stroke-dasharray="2,2"/>
                    <line x1="180" y1="45" x2="194" y2="90" stroke="${c.muted}" stroke-width="1" stroke-dasharray="2,2"/>
                    <line x1="180" y1="195" x2="166" y2="114" stroke="${c.muted}" stroke-width="1" stroke-dasharray="2,2"/>
                    <line x1="180" y1="195" x2="206" y2="114" stroke="${c.muted}" stroke-width="1" stroke-dasharray="2,2"/>
                    ${hideStage ? '' : `<text x="180" y="150" fill="${c.yellow}" font-size="10" text-anchor="middle">Random Independent Assortment</text>`}
                    ` : `
                    <!-- Prophase I: Homologous Recombination (Chiasma) -->
                    <!-- Maternal Chromosome (Red) & Paternal (Blue) Touching -->
                    <path d="M 160 70 Q 170 120 185 120 Q 200 120 200 170" fill="none" stroke="${c.red}" stroke-width="4"/>
                    <path d="M 200 70 Q 190 120 175 120 Q 160 120 160 170" fill="none" stroke="${c.blue}" stroke-width="4"/>
                    <!-- Chiasma Crossing Point Marker -->
                    <circle cx="180" cy="120" r="5" fill="none" stroke="${c.yellow}" stroke-width="2"/>
                    ${hideStage ? '' : `<text x="235" y="124" fill="${c.yellow}" font-size="10" font-weight="bold">Chiasma (Crossing Over)</text>
                    <line x1="188" y1="120" x2="225" y2="120" stroke="${c.yellow}" stroke-width="1.2"/>
                    <text x="180" y="195" fill="${c.cyan}" font-size="9" text-anchor="middle">Exchange of genetic material between non-sister chromatids</text>`}
                    `)}
                </svg>`;
            },

            /**
             * 35. DIHYBRID CROSS (4x4 Punnett Grid: 16 Boxes)
             * Config: { p1: ['RY', 'Ry', 'rY', 'ry'], p2: ['RY', 'Ry', 'rY', 'ry'] }
             */
            dihybrid_cross(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 240;
                const p1 = cfg.p1 || ['RY', 'Ry', 'rY', 'ry'];
                const p2 = cfg.p2 || ['RY', 'Ry', 'rY', 'ry'];
                const gSize = 35;
                const startX = 110;
                const startY = 45;

                let gridSvg = '';
                // Headers top
                p1.forEach((gam, i) => {
                    gridSvg += `<text x="${startX + i * gSize + gSize/2}" y="${startY - 6}" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">${gam}</text>`;
                });
                // Headers left
                p2.forEach((gam, j) => {
                    gridSvg += `<text x="${startX - 10}" y="${startY + j * gSize + gSize/2 + 3}" fill="${c.green}" font-size="10" font-weight="bold" text-anchor="end">${gam}</text>`;
                });

                // 16 Cells
                for (let j = 0; j < 4; j++) {
                    for (let i = 0; i < 4; i++) {
                        const x = startX + i * gSize;
                        const y = startY + j * gSize;
                        const isDominant = (i === 0 || j === 0 || (i === 1 && j === 2) || (i === 2 && j === 1));
                        const bgCol = isDominant ? 'rgba(59, 130, 246, 0.18)' : 'rgba(16, 185, 129, 0.12)';
                        gridSvg += `<rect x="${x}" y="${y}" width="${gSize}" height="${gSize}" fill="${bgCol}" stroke="${c.border}" stroke-width="1"/>`;
                    }
                }

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="180" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">Dihybrid Cross: 16-Cell Punnett Grid</text>
                    ${gridSvg}
                    <text x="180" y="205" fill="${c.cyan}" font-size="10" font-weight="bold" text-anchor="middle">Mendelian Dihybrid Cross: Independent Assortment</text>
                    <text x="180" y="224" fill="${c.muted}" font-size="9" text-anchor="middle">Heterozygous F1 Gamete Combinations (16 boxes)</text>
                </svg>`;
            },

            /**
             * 36. MENDELIAN MONOHYBRID PEA PLANT CROSS
             * Config: { trait: 'Stem Height', p1: ['T', 't'], p2: ['T', 't'], dom_label: 'Tall (T)', rec_label: 'Short (t)' }
             */
            monohybrid_mendel(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const trait = cfg.trait || 'Plant Height';
                const p1 = cfg.p1 || ['T', 't'];
                const p2 = cfg.p2 || ['T', 't'];
                const hideOffspring = cfg.hide_offspring === true;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="20" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">Mendelian Monohybrid Cross: ${trait}</text>

                    <!-- Parent Gametes -->
                    <text x="160" y="48" fill="${c.yellow}" font-size="12" font-weight="bold" text-anchor="middle">${p1[0]}</text>
                    <text x="240" y="48" fill="${c.yellow}" font-size="12" font-weight="bold" text-anchor="middle">${p1[1]}</text>
                    <text x="90" y="95" fill="${c.green}" font-size="12" font-weight="bold" text-anchor="middle">${p2[0]}</text>
                    <text x="90" y="150" fill="${c.green}" font-size="12" font-weight="bold" text-anchor="middle">${p2[1]}</text>

                    <!-- 2x2 Offspring Grid -->
                    <rect x="120" y="60" width="80" height="55" rx="3" fill="rgba(59, 130, 246, 0.15)" stroke="${c.border}" stroke-width="1.5"/>
                    <text x="160" y="93" fill="${c.text}" font-size="13" font-weight="bold" text-anchor="middle">${hideOffspring ? '?' : p1[0] + p2[0]}</text>

                    <rect x="200" y="60" width="80" height="55" rx="3" fill="rgba(59, 130, 246, 0.15)" stroke="${c.border}" stroke-width="1.5"/>
                    <text x="240" y="93" fill="${c.text}" font-size="13" font-weight="bold" text-anchor="middle">${hideOffspring ? '?' : p1[1] + p2[0]}</text>

                    <rect x="120" y="115" width="80" height="55" rx="3" fill="rgba(59, 130, 246, 0.15)" stroke="${c.border}" stroke-width="1.5"/>
                    <text x="160" y="148" fill="${c.text}" font-size="13" font-weight="bold" text-anchor="middle">${hideOffspring ? '?' : p1[0] + p2[1]}</text>

                    <rect x="200" y="115" width="80" height="55" rx="3" fill="rgba(239, 68, 68, 0.15)" stroke="${c.border}" stroke-width="1.5"/>
                    <text x="240" y="148" fill="${c.text}" font-size="13" font-weight="bold" text-anchor="middle">${hideOffspring ? '?' : p1[1] + p2[1]}</text>

                    <text x="170" y="195" fill="${c.cyan}" font-size="10" font-weight="bold" text-anchor="middle">Parental Cross: (${p1[0]}${p1[1]} × ${p2[0]}${p2[1]})</text>
                </svg>`;
            },

            /**
             * 37. SEX DETERMINATION IN HUMANS (XX vs XY)
             * Config: {}
             */
            sex_determination(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const hideOffspring = cfg.hide_offspring === true;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="20" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">Sex Determination in Humans (Gonosomes)</text>

                    <!-- Father (XY) Top & Mother (XX) Left -->
                    <text x="160" y="46" fill="${c.blue}" font-size="13" font-weight="bold" text-anchor="middle">X</text>
                    <text x="240" y="46" fill="${c.yellow}" font-size="13" font-weight="bold" text-anchor="middle">Y</text>
                    <text x="75" y="46" fill="${c.muted}" font-size="10" text-anchor="middle">Father (♂)</text>

                    <text x="90" y="95" fill="${c.green}" font-size="13" font-weight="bold" text-anchor="middle">X</text>
                    <text x="90" y="150" fill="${c.green}" font-size="13" font-weight="bold" text-anchor="middle">X</text>
                    <text x="50" y="125" fill="${c.muted}" font-size="10" text-anchor="middle">Mother (♀)</text>

                    <!-- Cells -->
                    <rect x="120" y="60" width="80" height="55" rx="3" fill="rgba(16, 185, 129, 0.15)" stroke="${c.border}" stroke-width="1.5"/>
                    <text x="160" y="${hideOffspring ? 93 : 90}" fill="${c.green}" font-size="13" font-weight="bold" text-anchor="middle">${hideOffspring ? '?' : 'XX'}</text>
                    ${hideOffspring ? '' : `<text x="160" y="105" fill="${c.muted}" font-size="9" text-anchor="middle">Female</text>`}

                    <rect x="200" y="60" width="80" height="55" rx="3" fill="rgba(59, 130, 246, 0.15)" stroke="${c.border}" stroke-width="1.5"/>
                    <text x="240" y="${hideOffspring ? 93 : 90}" fill="${c.blue}" font-size="13" font-weight="bold" text-anchor="middle">${hideOffspring ? '?' : 'XY'}</text>
                    ${hideOffspring ? '' : `<text x="240" y="105" fill="${c.muted}" font-size="9" text-anchor="middle">Male</text>`}

                    <rect x="120" y="115" width="80" height="55" rx="3" fill="rgba(16, 185, 129, 0.15)" stroke="${c.border}" stroke-width="1.5"/>
                    <text x="160" y="${hideOffspring ? 148 : 145}" fill="${c.green}" font-size="13" font-weight="bold" text-anchor="middle">${hideOffspring ? '?' : 'XX'}</text>
                    ${hideOffspring ? '' : `<text x="160" y="160" fill="${c.muted}" font-size="9" text-anchor="middle">Female</text>`}

                    <rect x="200" y="115" width="80" height="55" rx="3" fill="rgba(59, 130, 246, 0.15)" stroke="${c.border}" stroke-width="1.5"/>
                    <text x="240" y="${hideOffspring ? 148 : 145}" fill="${c.blue}" font-size="13" font-weight="bold" text-anchor="middle">${hideOffspring ? '?' : 'XY'}</text>
                    ${hideOffspring ? '' : `<text x="240" y="160" fill="${c.muted}" font-size="9" text-anchor="middle">Male</text>`}

                    <text x="170" y="195" fill="${c.cyan}" font-size="10" font-weight="bold" text-anchor="middle">Parental Cross: Mother (XX) × Father (XY)</text>
                </svg>`;
            },

            /**
             * 38. INCOMPLETE DOMINANCE & CODOMINANCE
             * Config: { mode: 'incomplete'|'codominance' }
             */
            incomplete_codominance(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const isCo = cfg.mode === 'codominance';
                const hideF1 = cfg.hide_f1 === true;
                const title = cfg.hide_title === true ? 'Genetic Cross' : (isCo ? 'Codominance Cross' : 'Incomplete Dominance Cross');

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="20" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${title}</text>

                    ${isCo ? `
                    <!-- Codominance: Roan Cattle or AB Blood -->
                    <circle cx="80" cy="70" r="24" fill="#dc2626" opacity="0.3" stroke="#ef4444" stroke-width="2"/>
                    <text x="80" y="74" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">CᴿCᴿ</text>
                    <text x="80" y="106" fill="${c.red}" font-size="10" text-anchor="middle">Red Coat</text>

                    <text x="140" y="75" fill="${c.text}" font-size="16" text-anchor="middle">×</text>

                    <circle cx="200" cy="70" r="24" fill="#ffffff" opacity="0.8" stroke="${c.border}" stroke-width="2"/>
                    <text x="200" y="74" fill="#000000" font-size="11" font-weight="bold" text-anchor="middle">CᵂCᵂ</text>
                    <text x="200" y="106" fill="${c.muted}" font-size="10" text-anchor="middle">White Coat</text>

                    <line x1="140" y1="115" x2="140" y2="145" stroke="${c.yellow}" stroke-width="2" marker-end="url(#dtech-arrow-yellow)"/>

                    <rect x="75" y="152" width="130" height="36" rx="4" fill="rgba(245, 158, 11, 0.2)" stroke="${c.yellow}" stroke-width="2"/>
                    <text x="140" y="168" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${hideF1 ? 'F1 Offspring: ?' : 'F1: CᴿCᵂ (Roan)'}</text>
                    <text x="140" y="182" fill="${c.yellow}" font-size="9" text-anchor="middle">${hideF1 ? 'Determine F1 Phenotype' : 'Red and white hairs co-exist'}</text>
                    ` : `
                    <!-- Incomplete Dominance: Snapdragons -->
                    <circle cx="80" cy="70" r="24" fill="#dc2626" opacity="0.5" stroke="#ef4444" stroke-width="2"/>
                    <text x="80" y="74" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">RR</text>
                    <text x="80" y="106" fill="${c.red}" font-size="10" text-anchor="middle">Red Flower</text>

                    <text x="140" y="75" fill="${c.text}" font-size="16" text-anchor="middle">×</text>

                    <circle cx="200" cy="70" r="24" fill="#ffffff" opacity="0.9" stroke="${c.border}" stroke-width="2"/>
                    <text x="200" y="74" fill="#000000" font-size="11" font-weight="bold" text-anchor="middle">WW</text>
                    <text x="200" y="106" fill="${c.muted}" font-size="10" text-anchor="middle">White Flower</text>

                    <line x1="140" y1="115" x2="140" y2="145" stroke="${c.yellow}" stroke-width="2" marker-end="url(#dtech-arrow-yellow)"/>

                    <rect x="75" y="152" width="130" height="36" rx="4" fill="rgba(236, 72, 153, 0.2)" stroke="#ec4899" stroke-width="2"/>
                    <text x="140" y="168" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${hideF1 ? 'F1 Offspring: ?' : 'F1: RW (Pink)'}</text>
                    <text x="140" y="182" fill="#f472b6" font-size="9" text-anchor="middle">${hideF1 ? 'Determine F1 Phenotype' : 'Intermediate phenotype blend'}</text>
                    `}
                </svg>`;
            },

            /**
             * 39. ELECTRICAL TRANSFORMER (Step-Up & Step-Down)
             * Config: { type: 'step_up'|'step_down', vp: 240, vs: 12, np: 2000, ns: 100 }
             */
            transformer_circuit(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 210;
                const isStepUp = cfg.transformer_type === 'step_up' || cfg.type === 'step_up';
                const vp = cfg.vp !== undefined ? cfg.vp : (isStepUp ? 12 : 240);
                const vs = cfg.vs !== undefined ? cfg.vs : (isStepUp ? 240 : 12);
                const vsText = String(vs).trim() === '?' ? 'Vₛ = ?' : `Vₛ = ${vs}V`;
                const npLabel = cfg.np !== undefined ? `Primary (Nₚ = ${cfg.np})` : 'Primary (Nₚ)';
                const nsLabel = cfg.ns !== undefined ? `Secondary (Nₛ = ${cfg.ns})` : 'Secondary (Nₛ)';
                const title = isStepUp ? 'Step-Up Transformer (Vₛ &gt; Vₚ, Nₛ &gt; Nₚ)' : 'Step-Down Transformer (Vₛ &lt; Vₚ, Nₛ &lt; Nₚ)';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="180" y="20" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>

                    <!-- Laminated Soft Iron Core -->
                    <rect x="110" y="45" width="140" height="110" rx="6" fill="rgba(51, 65, 85, 0.5)" stroke="${c.border}" stroke-width="3"/>
                    <rect x="140" y="70" width="80" height="60" rx="3" fill="${c.bg}" stroke="${c.border}" stroke-width="2"/>
                    <text x="180" y="105" fill="${c.muted}" font-size="9" text-anchor="middle">Iron Core</text>

                    <!-- Magnetic Flux Loop in Core -->
                    <path d="M 125 58 L 235 58 L 235 142 L 125 142 Z" fill="none" stroke="${c.yellow}" stroke-width="1.5" stroke-dasharray="3,3"/>

                    <!-- Primary Coil (Left) -->
                    <line x1="45" y1="65" x2="110" y2="65" stroke="${c.blue}" stroke-width="2.5"/>
                    <line x1="45" y1="135" x2="110" y2="135" stroke="${c.blue}" stroke-width="2.5"/>
                    <text x="68" y="56" fill="${c.blue}" font-size="9.5" font-weight="bold" text-anchor="middle">${npLabel}</text>
                    <circle cx="45" cy="100" r="14" fill="${c.bg}" stroke="${c.cyan}" stroke-width="1.8"/>
                    <text x="45" y="104" fill="${c.cyan}" font-size="9" font-weight="bold" text-anchor="middle">~ ${vp}V</text>

                    <!-- Secondary Coil (Right) -->
                    <line x1="250" y1="65" x2="315" y2="65" stroke="${c.green}" stroke-width="2.5"/>
                    <line x1="250" y1="135" x2="315" y2="135" stroke="${c.green}" stroke-width="2.5"/>
                    <text x="292" y="56" fill="${c.green}" font-size="9.5" font-weight="bold" text-anchor="middle">${nsLabel}</text>
                    <rect x="305" y="85" width="20" height="30" fill="${c.bg}" stroke="${c.green}" stroke-width="2" rx="2"/>
                    <text x="315" y="104" fill="${c.green}" font-size="9" font-weight="bold" text-anchor="middle">Rₗ</text>
                    <text x="285" y="150" fill="${c.green}" font-size="10" font-weight="bold">${vsText}</text>

                    <text x="180" y="185" fill="${c.cyan}" font-size="10" text-anchor="middle">Transformer Formula: Vₛ / Vₚ = Nₛ / Nₚ</text>
                </svg>`;
            },

            /**
             * 40. OPTICAL LENS RAY DIAGRAM
             * Config: { lens_type: 'convex'|'concave', object_pos: 'beyond_2F'|'at_2F'|'between_F_and_2F'|'inside_F', show_image: boolean }
             */
            lens_ray_diagram(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 200;
                const isConvex = cfg.lens_type !== 'concave';
                const cy = 100;
                const pos = cfg.object_pos || 'beyond_2F';
                const showImage = cfg.show_image === true;

                // Object position (x coordinate)
                let ox = 45;
                let oy = 50;
                if (pos === 'at_2F') { ox = 60; oy = 50; }
                else if (pos === 'between_F_and_2F') { ox = 90; oy = 50; }
                else if (pos === 'inside_F') { ox = 150; oy = 60; }

                // Image coordinates
                let ix = 270, iy = 130, isReal = true;
                if (!isConvex) {
                    ix = 145; iy = 80; isReal = false;
                } else if (pos === 'at_2F') {
                    ix = 300; iy = 150;
                } else if (pos === 'between_F_and_2F') {
                    ix = 330; iy = 165;
                } else if (pos === 'inside_F') {
                    ix = 100; iy = 30; isReal = false;
                }

                // Ray 1 refracted endpoint
                let r1_end_x = 330;
                let r1_end_y = oy + (cy - oy) * (330 - 180) / (240 - 180);
                if (!isConvex) {
                    r1_end_x = 216;
                    r1_end_y = 20;
                }

                // Ray 2 endpoint (optical centre straight line)
                const r2_m = (cy - oy) / (180 - ox);
                const r2_end_x = 330;
                const r2_end_y = cy + (330 - 180) * r2_m;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="180" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${isConvex ? 'Convex (Converging) Lens' : 'Concave (Diverging) Lens'}</text>

                    <!-- Principal Axis -->
                    <line x1="20" y1="${cy}" x2="340" y2="${cy}" stroke="${c.text}" stroke-width="1.5"/>

                    <!-- Lens Centre Line -->
                    <line x1="180" y1="25" x2="180" y2="175" stroke="${c.cyan}" stroke-width="2.5"/>
                    <!-- Lens Shape Outline -->
                    ${isConvex ? `
                    <path d="M 180 25 Q 195 100 180 175 Q 165 100 180 25" fill="rgba(6, 182, 212, 0.15)" stroke="${c.cyan}" stroke-width="1.8"/>
                    ` : `
                    <path d="M 172 25 Q 185 100 172 175 L 188 175 Q 175 100 188 25 Z" fill="rgba(6, 182, 212, 0.15)" stroke="${c.cyan}" stroke-width="1.8"/>
                    `}

                    <!-- Focal Points F1, 2F1, F2, 2F2 -->
                    <circle cx="120" cy="${cy}" r="3" fill="${c.yellow}"/>
                    <text x="120" y="${cy + 15}" fill="${c.yellow}" font-size="9" text-anchor="middle">F₁</text>
                    <circle cx="60" cy="${cy}" r="3" fill="${c.yellow}"/>
                    <text x="60" y="${cy + 15}" fill="${c.yellow}" font-size="9" text-anchor="middle">2F₁</text>

                    <circle cx="240" cy="${cy}" r="3" fill="${c.yellow}"/>
                    <text x="240" y="${cy + 15}" fill="${c.yellow}" font-size="9" text-anchor="middle">F₂</text>
                    <circle cx="300" cy="${cy}" r="3" fill="${c.yellow}"/>
                    <text x="300" y="${cy + 15}" fill="${c.yellow}" font-size="9" text-anchor="middle">2F₂</text>

                    <!-- Object Arrow -->
                    <line x1="${ox}" y1="${cy}" x2="${ox}" y2="${oy}" stroke="${c.green}" stroke-width="2.5" marker-end="url(#dtech-arrow-green)"/>
                    <text x="${ox}" y="${oy - 8}" fill="${c.green}" font-size="10" font-weight="bold" text-anchor="middle">Object</text>

                    <!-- Ray 1: Parallel to axis, then refracts -->
                    <line x1="${ox}" y1="${oy}" x2="180" y2="${oy}" stroke="${c.red}" stroke-width="1.5"/>
                    <line x1="180" y1="${oy}" x2="${r1_end_x}" y2="${r1_end_y}" stroke="${c.red}" stroke-width="1.5"/>
                    ${!isConvex ? `<line x1="120" y1="${cy}" x2="180" y2="${oy}" stroke="${c.red}" stroke-width="1" stroke-dasharray="3,3"/>` : ''}

                    <!-- Ray 2: Through optical centre O unbent -->
                    <line x1="${ox}" y1="${oy}" x2="${r2_end_x}" y2="${r2_end_y}" stroke="${c.blue}" stroke-width="1.5"/>

                    <!-- Image Arrow (Rendered only if show_image is true) -->
                    ${showImage ? `
                    <line x1="${ix}" y1="${cy}" x2="${ix}" y2="${iy}" stroke="${c.yellow}" stroke-width="2.5" ${!isReal ? 'stroke-dasharray="4,3"' : ''} marker-end="url(#dtech-arrow-yellow)"/>
                    <text x="${ix}" y="${isReal ? iy + 16 : iy - 8}" fill="${c.yellow}" font-size="9" font-weight="bold" text-anchor="middle">${isReal ? 'Real Image' : 'Virtual Image'}</text>
                    ` : ''}
                </svg>`;
            },

            /**
             * 41. SIMPLE PENDULUM (SHM & Energy Conservation)
             * Config: { length: '1.2 m', mass: '0.5 kg' }
             */
            simple_pendulum(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 220;
                const len = cfg.length || '1.2 m';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">Simple Pendulum (Conservation of Energy)</text>

                    <!-- Ceiling Support -->
                    <line x1="120" y1="30" x2="220" y2="30" stroke="${c.muted}" stroke-width="3"/>
                    <circle cx="170" cy="30" r="4" fill="${c.text}"/>

                    <!-- Equilibrium Dotted String (B) -->
                    <line x1="170" y1="30" x2="170" y2="170" stroke="${c.muted}" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <circle cx="170" cy="170" r="12" fill="${c.green}" stroke="#10b981" stroke-width="2"/>
                    <text x="170" y="174" fill="#ffffff" font-size="10" font-weight="bold" text-anchor="middle">B</text>
                    <text x="170" y="198" fill="${c.green}" font-size="10" font-weight="bold" text-anchor="middle">v_max (E_k max)</text>

                    <!-- Extreme Left (A) -->
                    <line x1="170" y1="30" x2="105" y2="140" stroke="${c.text}" stroke-width="2"/>
                    <circle cx="105" cy="140" r="12" fill="${c.yellow}" stroke="#f59e0b" stroke-width="2"/>
                    <text x="105" y="144" fill="#000000" font-size="10" font-weight="bold" text-anchor="middle">A</text>
                    <text x="80" y="140" fill="${c.yellow}" font-size="9" text-anchor="end">h max</text>

                    <!-- Height indicator h -->
                    <line x1="105" y1="140" x2="170" y2="140" stroke="${c.yellow}" stroke-width="1" stroke-dasharray="2,2"/>
                    <line x1="105" y1="170" x2="170" y2="170" stroke="${c.muted}" stroke-width="1"/>
                    <text x="135" y="158" fill="${c.yellow}" font-size="9">h</text>

                    <text x="220" y="75" fill="${c.cyan}" font-size="10">L = ${len}</text>
                </svg>`;
            },

            /**
             * 42. MAGNETIC FIELD OF CURRENT-CARRYING CONDUCTOR
             * Config: { type: 'wire'|'solenoid' }
             */
            magnetic_field_wire(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const isSolenoid = cfg.wire_type === 'solenoid' || cfg.type === 'solenoid';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="20" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${isSolenoid ? 'Magnetic Field of a Solenoid' : 'Magnetic Field: Straight Conductor (Right-Hand Rule)'}</text>

                    ${isSolenoid ? `
                    <!-- Solenoid Coils -->
                    <rect x="70" y="70" width="200" height="70" rx="4" fill="none" stroke="${c.muted}" stroke-width="1" stroke-dasharray="2,2"/>
                    <!-- Loops -->
                    <ellipse cx="90" cy="105" rx="10" ry="32" fill="none" stroke="${c.yellow}" stroke-width="3"/>
                    <ellipse cx="130" cy="105" rx="10" ry="32" fill="none" stroke="${c.yellow}" stroke-width="3"/>
                    <ellipse cx="170" cy="105" rx="10" ry="32" fill="none" stroke="${c.yellow}" stroke-width="3"/>
                    <ellipse cx="210" cy="105" rx="10" ry="32" fill="none" stroke="${c.yellow}" stroke-width="3"/>
                    <ellipse cx="250" cy="105" rx="10" ry="32" fill="none" stroke="${c.yellow}" stroke-width="3"/>

                    <!-- Internal uniform B lines -->
                    <line x1="60" y1="105" x2="280" y2="105" stroke="${c.green}" stroke-width="2" marker-end="url(#dtech-arrow-green)"/>
                    <text x="50" y="108" fill="${c.red}" font-size="14" font-weight="bold" text-anchor="end">S</text>
                    <text x="290" y="108" fill="${c.blue}" font-size="14" font-weight="bold">N</text>
                    ` : `
                    <!-- Horizontal Plane Cardboard -->
                    <polygon points="60,110 120,70 280,70 220,110" fill="rgba(51, 65, 85, 0.4)" stroke="${c.border}" stroke-width="1.5"/>

                    <!-- Concentric Circular B Field Lines -->
                    <ellipse cx="170" cy="90" rx="35" ry="14" fill="none" stroke="${c.green}" stroke-width="2"/>
                    <ellipse cx="170" cy="90" rx="60" ry="24" fill="none" stroke="${c.green}" stroke-width="1.8"/>

                    <!-- Straight Wire with Current I Arrow Upwards -->
                    <line x1="170" y1="175" x2="170" y2="35" stroke="${c.yellow}" stroke-width="4"/>
                    <line x1="170" y1="50" x2="170" y2="32" stroke="${c.yellow}" stroke-width="4" marker-end="url(#dtech-arrow-yellow)"/>
                    <text x="185" y="42" fill="${c.yellow}" font-size="12" font-weight="bold">I (Current)</text>
                    <text x="245" y="92" fill="${c.green}" font-size="11" font-weight="bold">B Field Lines</text>
                    `}
                </svg>`;
            },

            /**
             * 43. ELECTRIC FIELD LINES
             * Config: { setup: 'dipole'|'like_charges'|'parallel_plates' }
             */
            electric_field_lines(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 200;
                const setup = cfg.setup || 'dipole';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="20" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">Electric Field Pattern (${setup === 'parallel_plates' ? 'Parallel Plates' : 'Point Charges'})</text>

                    ${setup === 'parallel_plates' ? `
                    <!-- Upper Positive Plate -->
                    <rect x="50" y="45" width="240" height="14" rx="2" fill="#dc2626"/>
                    <text x="170" y="56" fill="#ffffff" font-size="11" font-weight="bold" text-anchor="middle">+ + + + + + + + +</text>

                    <!-- Lower Negative Plate -->
                    <rect x="50" y="145" width="240" height="14" rx="2" fill="#2563eb"/>
                    <text x="170" y="156" fill="#ffffff" font-size="11" font-weight="bold" text-anchor="middle">− − − − − − − − −</text>

                    <!-- Uniform Downward Electric Field Lines -->
                    <line x1="80" y1="60" x2="80" y2="140" stroke="${c.yellow}" stroke-width="2" marker-end="url(#dtech-arrow-yellow)"/>
                    <line x1="125" y1="60" x2="125" y2="140" stroke="${c.yellow}" stroke-width="2" marker-end="url(#dtech-arrow-yellow)"/>
                    <line x1="170" y1="60" x2="170" y2="140" stroke="${c.yellow}" stroke-width="2" marker-end="url(#dtech-arrow-yellow)"/>
                    <line x1="215" y1="60" x2="215" y2="140" stroke="${c.yellow}" stroke-width="2" marker-end="url(#dtech-arrow-yellow)"/>
                    <line x1="260" y1="60" x2="260" y2="140" stroke="${c.yellow}" stroke-width="2" marker-end="url(#dtech-arrow-yellow)"/>
                    <text x="170" y="105" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="middle">Uniform Field E = V/d</text>
                    ` : `
                    <!-- Dipole: +q and -q -->
                    <circle cx="85" cy="105" r="18" fill="#dc2626" stroke="#ef4444" stroke-width="2"/>
                    <text x="85" y="111" fill="#ffffff" font-size="16" font-weight="bold" text-anchor="middle">+</text>

                    <circle cx="255" cy="105" r="18" fill="#2563eb" stroke="#3b82f6" stroke-width="2"/>
                    <text x="255" y="111" fill="#ffffff" font-size="16" font-weight="bold" text-anchor="middle">−</text>

                    <!-- Curved Field Lines from + to - -->
                    <line x1="104" y1="105" x2="236" y2="105" stroke="${c.yellow}" stroke-width="2" marker-end="url(#dtech-arrow-yellow)"/>
                    <path d="M 85 87 Q 170 45 255 87" fill="none" stroke="${c.yellow}" stroke-width="1.8"/>
                    <path d="M 85 123 Q 170 165 255 123" fill="none" stroke="${c.yellow}" stroke-width="1.8"/>
                    `}
                </svg>`;
            },

            /**
             * 44. FORCE-TIME GRAPH (Impulse = Area Under Curve)
             * Config: { fmax: 500, dt: '0.04' }
             */
            impulse_force_time(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const fmax = cfg.fmax || 500;
                const dt = cfg.dt || '0.04';
                const hideFormula = cfg.hide_formula === true;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <line x1="45" y1="175" x2="315" y2="175" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="55" y1="185" x2="55" y2="25" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <text x="310" y="190" fill="${c.text}" font-size="11" font-weight="bold">t (s)</text>
                    <text x="65" y="30" fill="${c.text}" font-size="11" font-weight="bold">F<tspan dy="3" font-size="8">net</tspan><tspan dy="-3"> (N)</tspan></text>

                    <!-- Triangular Shaded Impact Zone -->
                    <polygon points="90,175 170,55 250,175" fill="rgba(59, 130, 246, 0.25)" stroke="${c.blue}" stroke-width="2.5"/>
                    ${hideFormula ? '' : `<text x="170" y="130" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="middle">Area = Impulse (J)</text>`}

                    <!-- Fmax Marker -->
                    <line x1="55" y1="55" x2="170" y2="55" stroke="${c.yellow}" stroke-width="1.2" stroke-dasharray="3,3"/>
                    <text x="45" y="59" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="end">${fmax} N</text>

                    <!-- Contact Time dt -->
                    <line x1="90" y1="175" x2="90" y2="185" stroke="${c.muted}" stroke-width="1.5"/>
                    <line x1="250" y1="175" x2="250" y2="185" stroke="${c.muted}" stroke-width="1.5"/>
                    <text x="170" y="195" fill="${c.muted}" font-size="10" text-anchor="middle">Δt = ${dt} s</text>

                    ${hideFormula ? '' : `<text x="180" y="20" fill="${c.green}" font-size="10" font-weight="bold" text-anchor="middle">Impulse: J = F<tspan dy="2" font-size="7.5">net</tspan><tspan dy="-2">·Δt = Δp</tspan></text>`}
                </svg>`;
            },

            /**
             * 45. ORGANIC STRUCTURAL FORMULA
             * Config: { molecule: 'Propanoic acid'|'Ethanol'|'Propane', series: 'carboxylic_acid'|'alcohol'|'alkane' }
             */
            organic_structural(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 200;
                const name = cfg.molecule || 'Ethanoic acid';
                const series = (cfg.series || 'carboxylic_acid').toLowerCase();
                const hideLabels = cfg.hide_labels === true;
                const headerText = hideLabels ? 'Organic Structural Formula' : `${name} (${series})`;

                let bodySvg = '';
                if (series.includes('alcohol')) {
                    bodySvg = `
                    <text x="80" y="105" fill="${c.text}" font-size="16" font-weight="bold" text-anchor="middle">C</text>
                    <line x1="80" y1="88" x2="80" y2="65" stroke="${c.text}" stroke-width="2"/>
                    <text x="80" y="60" fill="${c.text}" font-size="14" text-anchor="middle">H</text>
                    <line x1="80" y1="112" x2="80" y2="135" stroke="${c.text}" stroke-width="2"/>
                    <text x="80" y="150" fill="${c.text}" font-size="14" text-anchor="middle">H</text>
                    <line x1="68" y1="100" x2="45" y2="100" stroke="${c.text}" stroke-width="2"/>
                    <text x="38" y="105" fill="${c.text}" font-size="14" text-anchor="end">H</text>

                    <line x1="92" y1="100" x2="150" y2="100" stroke="${c.text}" stroke-width="2"/>

                    <text x="165" y="105" fill="${c.text}" font-size="16" font-weight="bold" text-anchor="middle">C</text>
                    <line x1="165" y1="88" x2="165" y2="65" stroke="${c.text}" stroke-width="2"/>
                    <text x="165" y="60" fill="${c.text}" font-size="14" text-anchor="middle">H</text>
                    <line x1="165" y1="112" x2="165" y2="135" stroke="${c.text}" stroke-width="2"/>
                    <text x="165" y="150" fill="${c.text}" font-size="14" text-anchor="middle">H</text>

                    <line x1="178" y1="100" x2="225" y2="100" stroke="${c.red}" stroke-width="2.2"/>
                    <text x="238" y="105" fill="${c.red}" font-size="16" font-weight="bold" text-anchor="middle">O</text>
                    <line x1="250" y1="100" x2="275" y2="100" stroke="${c.red}" stroke-width="2.2"/>
                    <text x="285" y="105" fill="${c.red}" font-size="16" font-weight="bold">H</text>

                    ${hideLabels ? '' : `
                    <rect x="220" y="70" width="80" height="55" rx="4" fill="none" stroke="${c.yellow}" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <text x="260" y="145" fill="${c.yellow}" font-size="10" text-anchor="middle">Hydroxyl Group (-OH)</text>`}`;
                } else if (series.includes('haloalkane')) {
                    bodySvg = `
                    <text x="80" y="105" fill="${c.text}" font-size="16" font-weight="bold" text-anchor="middle">C</text>
                    <line x1="80" y1="88" x2="80" y2="65" stroke="${c.text}" stroke-width="2"/>
                    <text x="80" y="60" fill="${c.text}" font-size="14" text-anchor="middle">H</text>
                    <line x1="80" y1="112" x2="80" y2="135" stroke="${c.text}" stroke-width="2"/>
                    <text x="80" y="150" fill="${c.text}" font-size="14" text-anchor="middle">H</text>
                    <line x1="68" y1="100" x2="45" y2="100" stroke="${c.text}" stroke-width="2"/>
                    <text x="38" y="105" fill="${c.text}" font-size="14" text-anchor="end">H</text>

                    <line x1="92" y1="100" x2="150" y2="100" stroke="${c.text}" stroke-width="2"/>

                    <text x="165" y="105" fill="${c.text}" font-size="16" font-weight="bold" text-anchor="middle">C</text>
                    <line x1="165" y1="88" x2="165" y2="65" stroke="${c.text}" stroke-width="2"/>
                    <text x="165" y="60" fill="${c.text}" font-size="14" text-anchor="middle">H</text>
                    <line x1="165" y1="112" x2="165" y2="135" stroke="${c.text}" stroke-width="2"/>
                    <text x="165" y="150" fill="${c.text}" font-size="14" text-anchor="middle">H</text>

                    <line x1="178" y1="100" x2="235" y2="100" stroke="${c.yellow}" stroke-width="2.2"/>
                    <text x="250" y="105" fill="${c.yellow}" font-size="16" font-weight="bold" text-anchor="middle">Br</text>

                    ${hideLabels ? '' : `
                    <rect x="225" y="70" width="55" height="55" rx="4" fill="none" stroke="${c.cyan}" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <text x="252" y="145" fill="${c.cyan}" font-size="10" text-anchor="middle">Halogen Atom (-X)</text>`}`;
                } else if (series.includes('alkene')) {
                    bodySvg = `
                    <text x="130" y="105" fill="${c.text}" font-size="16" font-weight="bold" text-anchor="middle">C</text>
                    <line x1="120" y1="90" x2="90" y2="65" stroke="${c.text}" stroke-width="2"/>
                    <text x="82" y="62" fill="${c.text}" font-size="14" text-anchor="middle">H</text>
                    <line x1="120" y1="110" x2="90" y2="135" stroke="${c.text}" stroke-width="2"/>
                    <text x="82" y="148" fill="${c.text}" font-size="14" text-anchor="middle">H</text>

                    <line x1="142" y1="96" x2="208" y2="96" stroke="${c.blue}" stroke-width="2.5"/>
                    <line x1="142" y1="104" x2="208" y2="104" stroke="${c.blue}" stroke-width="2.5"/>

                    <text x="220" y="105" fill="${c.text}" font-size="16" font-weight="bold" text-anchor="middle">C</text>
                    <line x1="230" y1="90" x2="260" y2="65" stroke="${c.text}" stroke-width="2"/>
                    <text x="268" y="62" fill="${c.text}" font-size="14" text-anchor="middle">H</text>
                    <line x1="230" y1="110" x2="260" y2="135" stroke="${c.text}" stroke-width="2"/>
                    <text x="268" y="148" fill="${c.text}" font-size="14" text-anchor="middle">H</text>

                    ${hideLabels ? '' : `
                    <rect x="115" y="70" width="120" height="60" rx="4" fill="none" stroke="${c.yellow}" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <text x="175" y="155" fill="${c.yellow}" font-size="10" text-anchor="middle">C=C Double Bond (Unsaturated)</text>`}`;
                } else if (series.includes('aldehyde') || series.includes('ketone')) {
                    bodySvg = `
                    <text x="110" y="105" fill="${c.text}" font-size="16" font-weight="bold" text-anchor="middle">C</text>
                    <line x1="110" y1="88" x2="110" y2="65" stroke="${c.text}" stroke-width="2"/>
                    <text x="110" y="60" fill="${c.text}" font-size="14" text-anchor="middle">H</text>
                    <line x1="110" y1="112" x2="110" y2="135" stroke="${c.text}" stroke-width="2"/>
                    <text x="110" y="150" fill="${c.text}" font-size="14" text-anchor="middle">H</text>
                    <line x1="98" y1="100" x2="75" y2="100" stroke="${c.text}" stroke-width="2"/>
                    <text x="68" y="105" fill="${c.text}" font-size="14" text-anchor="end">H</text>

                    <line x1="122" y1="100" x2="180" y2="100" stroke="${c.text}" stroke-width="2"/>

                    <text x="195" y="105" fill="${c.text}" font-size="16" font-weight="bold" text-anchor="middle">C</text>
                    <line x1="191" y1="88" x2="191" y2="60" stroke="${c.yellow}" stroke-width="2"/>
                    <line x1="199" y1="88" x2="199" y2="60" stroke="${c.yellow}" stroke-width="2"/>
                    <text x="195" y="52" fill="${c.yellow}" font-size="15" font-weight="bold" text-anchor="middle">O</text>

                    <line x1="208" y1="100" x2="250" y2="100" stroke="${c.text}" stroke-width="2"/>
                    <text x="260" y="105" fill="${c.text}" font-size="15" font-weight="bold">H</text>

                    ${hideLabels ? '' : `
                    <rect x="175" y="35" width="45" height="95" rx="4" fill="none" stroke="${c.yellow}" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <text x="195" y="145" fill="${c.yellow}" font-size="10" text-anchor="middle">Carbonyl Group (C=O)</text>`}`;
                } else if (series.includes('ester')) {
                    bodySvg = `
                    <text x="75" y="105" fill="${c.text}" font-size="16" font-weight="bold" text-anchor="middle">CH₃</text>
                    <line x1="95" y1="100" x2="135" y2="100" stroke="${c.text}" stroke-width="2"/>

                    <text x="150" y="105" fill="${c.text}" font-size="16" font-weight="bold" text-anchor="middle">C</text>
                    <line x1="146" y1="88" x2="146" y2="60" stroke="${c.yellow}" stroke-width="2"/>
                    <line x1="154" y1="88" x2="154" y2="60" stroke="${c.yellow}" stroke-width="2"/>
                    <text x="150" y="52" fill="${c.yellow}" font-size="15" font-weight="bold" text-anchor="middle">O</text>

                    <line x1="162" y1="100" x2="195" y2="100" stroke="${c.red}" stroke-width="2"/>
                    <text x="207" y="105" fill="${c.red}" font-size="16" font-weight="bold" text-anchor="middle">O</text>
                    <line x1="219" y1="100" x2="250" y2="100" stroke="${c.text}" stroke-width="2"/>
                    <text x="275" y="105" fill="${c.text}" font-size="15" font-weight="bold">CH₂CH₃</text>

                    ${hideLabels ? '' : `
                    <rect x="135" y="35" width="85" height="95" rx="4" fill="none" stroke="${c.green}" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <text x="177" y="145" fill="${c.green}" font-size="10" text-anchor="middle">Ester Link (-COO-)</text>`}`;
                } else {
                    bodySvg = `
                    <text x="90" y="105" fill="${c.text}" font-size="16" font-weight="bold" text-anchor="middle">C</text>
                    <line x1="90" y1="88" x2="90" y2="65" stroke="${c.text}" stroke-width="2"/>
                    <text x="90" y="60" fill="${c.text}" font-size="14" text-anchor="middle">H</text>
                    <line x1="90" y1="112" x2="90" y2="135" stroke="${c.text}" stroke-width="2"/>
                    <text x="90" y="150" fill="${c.text}" font-size="14" text-anchor="middle">H</text>
                    <line x1="78" y1="100" x2="55" y2="100" stroke="${c.text}" stroke-width="2"/>
                    <text x="48" y="105" fill="${c.text}" font-size="14" text-anchor="end">H</text>

                    <line x1="102" y1="100" x2="160" y2="100" stroke="${c.text}" stroke-width="2"/>

                    <text x="175" y="105" fill="${c.text}" font-size="16" font-weight="bold" text-anchor="middle">C</text>
                    <line x1="171" y1="88" x2="171" y2="60" stroke="${c.yellow}" stroke-width="2"/>
                    <line x1="179" y1="88" x2="179" y2="60" stroke="${c.yellow}" stroke-width="2"/>
                    <text x="175" y="52" fill="${c.yellow}" font-size="15" font-weight="bold" text-anchor="middle">O</text>

                    <line x1="188" y1="100" x2="225" y2="100" stroke="${c.red}" stroke-width="2"/>
                    <text x="238" y="105" fill="${c.red}" font-size="15" font-weight="bold" text-anchor="middle">O</text>
                    <line x1="250" y1="100" x2="275" y2="100" stroke="${c.red}" stroke-width="2"/>
                    <text x="285" y="105" fill="${c.red}" font-size="15" font-weight="bold">H</text>

                    ${hideLabels ? '' : `
                    <rect x="155" y="35" width="145" height="95" rx="4" fill="none" stroke="${c.yellow}" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <text x="227" y="145" fill="${c.yellow}" font-size="10" text-anchor="middle">Carboxyl Group (-COOH)</text>`}`;
                }

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="180" y="22" fill="${c.cyan}" font-size="12" font-weight="bold" text-anchor="middle">${headerText}</text>
                    ${bodySvg}
                </svg>`;
            },

            /**
             * 46. ESTERIFICATION REACTION
             * Config: { acid: 'Ethanoic acid', alcohol: 'Ethanol', ester: 'Ethyl ethanoate' }
             */
            esterification_reaction(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 210;
                const acid = cfg.acid || 'Ethanoic Acid';
                const alcohol = cfg.alcohol || 'Ethanol';
                const ester = cfg.hide_ester ? 'Ester X' : (cfg.ester || 'Ethyl Ethanoate');
                const catLabel = cfg.hide_catalyst ? 'Conditions ?' : 'conc. H₂SO₄ / Δ';
                const rxnTitle = cfg.hide_catalyst ? 'Esterification Reaction' : 'Esterification Reaction (Acid Catalyzed)';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="180" y="20" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${rxnTitle}</text>

                    <!-- Acid Block -->
                    <rect x="25" y="55" width="105" height="50" rx="4" fill="rgba(239, 68, 68, 0.15)" stroke="${c.red}" stroke-width="1.8"/>
                    <text x="77" y="78" fill="${c.red}" font-size="11" font-weight="bold" text-anchor="middle">${acid}</text>
                    <text x="77" y="94" fill="${c.muted}" font-size="9" text-anchor="middle">R-COOH</text>

                    <text x="145" y="85" fill="${c.text}" font-size="16" font-weight="bold" text-anchor="middle">+</text>

                    <!-- Alcohol Block -->
                    <rect x="165" y="55" width="105" height="50" rx="4" fill="rgba(59, 130, 246, 0.15)" stroke="${c.blue}" stroke-width="1.8"/>
                    <text x="217" y="78" fill="${c.blue}" font-size="11" font-weight="bold" text-anchor="middle">${alcohol}</text>
                    <text x="217" y="94" fill="${c.muted}" font-size="9" text-anchor="middle">R'-OH</text>

                    <!-- Equilibrium Reaction Arrow -->
                    <line x1="120" y1="125" x2="240" y2="125" stroke="${c.yellow}" stroke-width="2" marker-end="url(#dtech-arrow-yellow)"/>
                    <text x="180" y="120" fill="${c.yellow}" font-size="9" font-weight="bold" text-anchor="middle">${catLabel}</text>

                    <!-- Ester Product -->
                    <rect x="75" y="145" width="140" height="45" rx="4" fill="rgba(16, 185, 129, 0.2)" stroke="${c.green}" stroke-width="2"/>
                    <text x="145" y="166" fill="${c.green}" font-size="11" font-weight="bold" text-anchor="middle">${ester}</text>
                    <text x="145" y="180" fill="${c.muted}" font-size="9" text-anchor="middle">Ester Link (-COO-)</text>

                    <text x="235" y="170" fill="${c.text}" font-size="14" text-anchor="middle">+</text>
                    <text x="275" y="170" fill="${c.cyan}" font-size="12" font-weight="bold">H₂O</text>
                </svg>`;
            },

            /**
             * 47. CHEMICAL EQUILIBRIUM GRAPH ([C] vs Time)
             * Config: { disturbance: 'Concentration' }
             */
            chemical_equilibrium_graph(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const reactLbl = cfg.reactant_label || '[Reactant]';
                const prodLbl = cfg.product_label || '[Product]';
                const distLbl = cfg.disturbance_label || 't₁ (Disturbance)';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <line x1="40" y1="180" x2="315" y2="180" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="50" y1="190" x2="50" y2="25" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <text x="310" y="195" fill="${c.text}" font-size="11" font-weight="bold">Time (t)</text>
                    <text x="60" y="30" fill="${c.text}" font-size="11" font-weight="bold">Concentration [mol·dm⁻³]</text>

                    <!-- Reactants Curve (Red) -->
                    <path d="M 50 60 L 140 60 L 140 35 L 200 70 L 300 70" fill="none" stroke="${c.red}" stroke-width="2.5"/>
                    <text x="75" y="52" fill="${c.red}" font-size="10" font-weight="bold">${reactLbl}</text>

                    <!-- Products Curve (Blue) -->
                    <path d="M 50 140 L 140 140 L 200 120 L 300 120" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
                    <text x="75" y="132" fill="${c.blue}" font-size="10" font-weight="bold">${prodLbl}</text>

                    <!-- Disturbance at t1 -->
                    <line x1="140" y1="30" x2="140" y2="180" stroke="${c.yellow}" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <text x="140" y="195" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">${distLbl}</text>

                    <text x="85" y="170" fill="${c.muted}" font-size="9" text-anchor="middle">Equilibrium 1</text>
                    <text x="250" y="170" fill="${c.green}" font-size="9" font-weight="bold" text-anchor="middle">New Equilibrium 2</text>
                </svg>`;
            },

            /**
             * 48. GAS SYRINGE REACTION RATE APPARATUS
             * Config: { gas: 'CO₂' }
             */
            gas_syringe_rate(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 210;
                const gas = cfg.gas || 'CO₂ gas';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="180" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">Measuring Rate of Reaction: Gas Collection</text>

                    <!-- Conical Flask (Left) -->
                    <polygon points="50,175 110,175 90,110 70,110" fill="rgba(59, 130, 246, 0.2)" stroke="${c.border}" stroke-width="2"/>
                    <rect x="68" y="100" width="24" height="12" fill="#475569"/>
                    <!-- Reactant Liquid & Marble Chips -->
                    <circle cx="70" cy="168" r="4" fill="#94a3b8"/>
                    <circle cx="85" cy="165" r="5" fill="#94a3b8"/>
                    <text x="80" y="195" fill="${c.muted}" font-size="9" text-anchor="middle">Acid + Carbonate</text>

                    <!-- Delivery Tube -->
                    <path d="M 80 100 L 80 65 L 180 65 L 180 105 L 205 105" fill="none" stroke="${c.cyan}" stroke-width="3"/>
                    <text x="135" y="58" fill="${c.cyan}" font-size="9" text-anchor="middle">${gas}</text>

                    <!-- Gas Syringe (Right) -->
                    <rect x="205" y="90" width="105" height="30" rx="3" fill="${c.bg}" stroke="${c.border}" stroke-width="2"/>
                    <!-- Syringe Volume Marks -->
                    <line x1="225" y1="90" x2="225" y2="100" stroke="${c.muted}" stroke-width="1.5"/>
                    <line x1="245" y1="90" x2="245" y2="100" stroke="${c.muted}" stroke-width="1.5"/>
                    <line x1="265" y1="90" x2="265" y2="100" stroke="${c.muted}" stroke-width="1.5"/>
                    <line x1="285" y1="90" x2="285" y2="100" stroke="${c.muted}" stroke-width="1.5"/>
                    <!-- Plunger -->
                    <rect x="270" y="93" width="70" height="24" fill="#475569" stroke="${c.muted}" stroke-width="1"/>
                    <text x="257" y="135" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">Gas Syringe (Volume vs Time)</text>
                </svg>`;
            },

            /**
             * 49. DYNAMIC EQUILIBRIUM (Closed System Particle Model)
             * Config: { reaction: 'N₂ + 3H₂ ⇌ 2NH₃' }
             */
            dynamic_equilibrium_box(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 200;
                const rxn = cfg.reaction || 'N₂(g) + 3H₂(g) ⇌ 2NH₃(g)';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="20" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">Dynamic Equilibrium in Closed Vessel</text>

                    <!-- Sealed Reaction Vessel -->
                    <rect x="70" y="45" width="200" height="110" rx="8" fill="rgba(30, 41, 59, 0.4)" stroke="${c.border}" stroke-width="2.5"/>

                    <!-- Reaction Equation in Box -->
                    <text x="170" y="80" fill="${c.cyan}" font-size="13" font-weight="bold" text-anchor="middle">${rxn}</text>

                    <!-- Forward and Reverse Rate Arrows (Equal length) -->
                    <line x1="110" y1="105" x2="230" y2="105" stroke="${c.green}" stroke-width="2.5" marker-end="url(#dtech-arrow-green)"/>
                    <text x="170" y="100" fill="${c.green}" font-size="9" font-weight="bold" text-anchor="middle">Forward Rate (kf)</text>

                    <line x1="230" y1="125" x2="110" y2="125" stroke="${c.yellow}" stroke-width="2.5" marker-end="url(#dtech-arrow-yellow)"/>
                    <text x="170" y="138" fill="${c.yellow}" font-size="9" font-weight="bold" text-anchor="middle">Reverse Rate (kr)</text>

                    <text x="170" y="180" fill="${c.text}" font-size="10" font-weight="bold" text-anchor="middle">At Equilibrium: Rate(forward) = Rate(reverse)</text>
                </svg>`;
            },

            /**
             * 50. EUCLIDEAN GEOMETRY (Circle Theorems)
             * Config: { theorem: 'angle_at_centre'|'cyclic_quad'|'tangent_chord'|'chord_perp'|'semicircle' }
             */
            euclidean_circle_geometry(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 220;
                const theorem = cfg.theorem || 'angle_at_centre';
                const p1 = cfg.p1 || 'A';
                const p2 = cfg.p2 || 'B';
                const p3 = cfg.p3 || 'C';
                const p4 = cfg.p4 || 'D';
                const showExt = Boolean(cfg.show_exterior);
                const tanPt = cfg.tan_pt || 'T';
                const extPt = cfg.ext_pt || 'T';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="20" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">Circle Geometry: Centre O</text>

                    <!-- Circle with center O -->
                    <circle cx="170" cy="115" r="70" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
                    <circle cx="170" cy="115" r="3.5" fill="${c.yellow}"/>
                    <text x="170" y="128" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">O</text>

                    ${theorem === 'cyclic_quad' ? `
                    <!-- Inscribed 4-sided polygon ${p1}${p2}${p3}${p4}${showExt ? ` with ${p2}${p3} produced to ${extPt}` : ''} -->
                    <polygon points="116,70 220,66 231,150 113,155" fill="rgba(59, 130, 246, 0.12)" stroke="${c.yellow}" stroke-width="2"/>
                    <circle cx="116" cy="70" r="3" fill="${c.green}"/>
                    <circle cx="220" cy="66" r="3" fill="${c.green}"/>
                    <circle cx="231" cy="150" r="3" fill="${c.green}"/>
                    <circle cx="113" cy="155" r="3" fill="${c.green}"/>
                    <text x="106" y="65" fill="${c.green}" font-size="11" font-weight="bold">${p1}</text>
                    <text x="230" y="62" fill="${c.green}" font-size="11" font-weight="bold">${p2}</text>
                    <text x="242" y="151" fill="${c.green}" font-size="11" font-weight="bold">${p3}</text>
                    <text x="100" y="164" fill="${c.green}" font-size="11" font-weight="bold">${p4}</text>
                    ${showExt ? `
                    <line x1="231" y1="150" x2="236" y2="188" stroke="${c.yellow}" stroke-width="2"/>
                    <circle cx="236" cy="188" r="2.8" fill="${c.yellow}"/>
                    <text x="245" y="191" fill="${c.yellow}" font-size="11" font-weight="bold">${extPt}</text>
                    <path d="M 218 151 A 13 13 0 0 0 233 163" fill="none" stroke="${c.red}" stroke-width="1.6"/>
                    ` : ''}
                    <text x="170" y="208" fill="${c.cyan}" font-size="10" font-weight="bold" text-anchor="middle">${showExt ? `Cyclic Quad ${p1}${p2}${p3}${p4} (${p2}${p3} produced to ${extPt})` : `Cyclic Quadrilateral ${p1}${p2}${p3}${p4}`}</text>
                    ` : theorem === 'tangent_chord' ? `
                    <!-- Tangent at ${p1} and inscribed triangle ${p1}${p2}${p3} -->
                    <line x1="70" y1="185" x2="270" y2="185" stroke="${c.yellow}" stroke-width="2.2"/>
                    <text x="80" y="198" fill="${c.yellow}" font-size="10" font-weight="bold">${tanPt}₁</text>
                    <text x="260" y="198" fill="${c.yellow}" font-size="10" font-weight="bold">${tanPt}</text>
                    <polygon points="170,185 115,72 232,85" fill="rgba(59, 130, 246, 0.12)" stroke="${c.cyan}" stroke-width="2"/>
                    <circle cx="170" cy="185" r="3.5" fill="${c.green}"/>
                    <text x="170" y="199" fill="${c.green}" font-size="11" font-weight="bold" text-anchor="middle">${p1}</text>
                    <text x="105" y="68" fill="${c.green}" font-size="11" font-weight="bold">${p2}</text>
                    <text x="238" y="83" fill="${c.green}" font-size="11" font-weight="bold">${p3}</text>
                    <text x="170" y="213" fill="${c.cyan}" font-size="10" text-anchor="middle">Tangent ${p1}${tanPt} &amp; Chord ${p1}${p2}</text>
                    ` : theorem === 'two_tangents' ? `
                    <!-- Two Tangents from External Point ${extPt} touching at ${p1} and ${p2} -->
                    <line x1="295" y1="115" x2="209" y2="57" stroke="${c.yellow}" stroke-width="2.2"/>
                    <line x1="295" y1="115" x2="209" y2="173" stroke="${c.yellow}" stroke-width="2.2"/>
                    <line x1="209" y1="57" x2="209" y2="173" stroke="${c.cyan}" stroke-width="2"/>
                    <circle cx="295" cy="115" r="4" fill="${c.red}"/>
                    <text x="307" y="119" fill="${c.red}" font-size="11" font-weight="bold">${extPt}</text>
                    <circle cx="209" cy="57" r="3.5" fill="${c.green}"/>
                    <text x="212" y="48" fill="${c.green}" font-size="11" font-weight="bold">${p1}</text>
                    <circle cx="209" cy="173" r="3.5" fill="${c.green}"/>
                    <text x="212" y="189" fill="${c.green}" font-size="11" font-weight="bold">${p2}</text>
                    <text x="170" y="208" fill="${c.cyan}" font-size="10" text-anchor="middle">Tangents ${extPt}${p1} &amp; ${extPt}${p2} from External Point ${extPt}</text>
                    ` : theorem === 'chord_perp' ? `
                    <!-- Chord AB and perpendicular OM from centre O -->
                    <line x1="114" y1="157" x2="226" y2="157" stroke="${c.cyan}" stroke-width="2.5"/>
                    <line x1="170" y1="115" x2="170" y2="157" stroke="${c.yellow}" stroke-width="2"/>
                    <rect x="170" y="149" width="8" height="8" fill="none" stroke="${c.yellow}" stroke-width="1.5"/>
                    <circle cx="114" cy="157" r="3.5" fill="${c.green}"/>
                    <circle cx="226" cy="157" r="3.5" fill="${c.green}"/>
                    <circle cx="170" cy="157" r="3.5" fill="${c.red}"/>
                    <text x="104" y="162" fill="${c.green}" font-size="11" font-weight="bold">A</text>
                    <text x="232" y="162" fill="${c.green}" font-size="11" font-weight="bold">B</text>
                    <text x="170" y="172" fill="${c.red}" font-size="10" font-weight="bold" text-anchor="middle">M</text>
                    <text x="170" y="205" fill="${c.cyan}" font-size="10" text-anchor="middle">Centre O, Chord AB &amp; Midpoint M</text>
                    ` : theorem === 'semicircle' ? `
                    <!-- Diameter AB through O and angle ACB -->
                    <line x1="100" y1="115" x2="240" y2="115" stroke="${c.yellow}" stroke-width="2.2"/>
                    <polygon points="100,115 240,115 198,51" fill="rgba(59, 130, 246, 0.12)" stroke="${c.cyan}" stroke-width="2"/>
                    <circle cx="100" cy="115" r="3.5" fill="${c.green}"/>
                    <circle cx="240" cy="115" r="3.5" fill="${c.green}"/>
                    <circle cx="198" cy="51" r="3.5" fill="${c.cyan}"/>
                    <text x="88" y="119" fill="${c.green}" font-size="11" font-weight="bold">A</text>
                    <text x="246" y="119" fill="${c.green}" font-size="11" font-weight="bold">B</text>
                    <text x="202" y="44" fill="${c.cyan}" font-size="11" font-weight="bold">C</text>
                    <text x="170" y="205" fill="${c.cyan}" font-size="10" text-anchor="middle">Diameter AOB &amp; Inscribed Triangle ABC</text>
                    ` : `
                    <!-- Subtended Arc ${p1}${p2} -->
                    <circle cx="120" cy="165" r="3.5" fill="${c.green}"/>
                    <text x="110" y="175" fill="${c.green}" font-size="11" font-weight="bold">${p1}</text>
                    <circle cx="220" cy="165" r="3.5" fill="${c.green}"/>
                    <text x="230" y="175" fill="${c.green}" font-size="11" font-weight="bold">${p2}</text>

                    <!-- Central Angle ${p1}O${p2} -->
                    <line x1="120" y1="165" x2="170" y2="115" stroke="${c.yellow}" stroke-width="2"/>
                    <line x1="220" y1="165" x2="170" y2="115" stroke="${c.yellow}" stroke-width="2"/>
                    <text x="170" y="105" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="middle">∠${p1}O${p2}</text>

                    <!-- Circumference Angle ${p1}${p3}${p2} -->
                    <circle cx="170" cy="45" r="3.5" fill="${c.cyan}"/>
                    <text x="170" y="40" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="middle">${p3}</text>
                    <line x1="120" y1="165" x2="170" y2="45" stroke="${c.cyan}" stroke-width="1.8"/>
                    <line x1="220" y1="165" x2="170" y2="45" stroke="${c.cyan}" stroke-width="1.8"/>
                    <text x="170" y="60" fill="${c.cyan}" font-size="10" font-weight="bold" text-anchor="middle">∠${p1}${p3}${p2}</text>
                    <text x="170" y="205" fill="${c.cyan}" font-size="10" text-anchor="middle">Subtended by Arc ${p1}${p2}</text>
                    `}
                </svg>`;
            },

            /**
             * 51. BOX-AND-WHISKER PLOT (Five-Number Summary)
             * Config: { min: 10, q1: 25, med: 40, q3: 65, max: 85 }
             */
            box_and_whisker(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 190;
                const min = cfg.min || 15;
                const q1 = cfg.q1 || 35;
                const med = cfg.med || 55;
                const q3 = cfg.q3 || 75;
                const max = cfg.max || 95;
                const y = 80;

                // Scale mapping 0-100 to 50-310 (span = 260)
                const mapX = (val) => 50 + (val / 100) * 260;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="22" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">Five-Number Summary: Box-and-Whisker</text>

                    <!-- Central Box (Q1 to Q3) -->
                    <rect x="${mapX(q1)}" y="${y - 25}" width="${mapX(q3) - mapX(q1)}" height="50" rx="3" fill="rgba(59, 130, 246, 0.2)" stroke="${c.blue}" stroke-width="2.5"/>

                    <!-- Median Line -->
                    <line x1="${mapX(med)}" y1="${y - 25}" x2="${mapX(med)}" y2="${y + 25}" stroke="${c.yellow}" stroke-width="3"/>

                    <!-- Whiskers -->
                    <line x1="${mapX(min)}" y1="${y}" x2="${mapX(q1)}" y2="${y}" stroke="${c.text}" stroke-width="2"/>
                    <line x1="${mapX(min)}" y1="${y - 15}" x2="${mapX(min)}" y2="${y + 15}" stroke="${c.text}" stroke-width="2"/>

                    <line x1="${mapX(q3)}" y1="${y}" x2="${mapX(max)}" y2="${y}" stroke="${c.text}" stroke-width="2"/>
                    <line x1="${mapX(max)}" y1="${y - 15}" x2="${mapX(max)}" y2="${y + 15}" stroke="${c.text}" stroke-width="2"/>

                    <!-- Number Line Scale -->
                    <line x1="40" y1="140" x2="320" y2="140" stroke="${c.muted}" stroke-width="1.8"/>
                    <text x="${mapX(min)}" y="160" fill="${c.text}" font-size="10" text-anchor="middle">Min</text>
                    <text x="${mapX(q1)}" y="160" fill="${c.blue}" font-size="10" font-weight="bold" text-anchor="middle">Q₁</text>
                    <text x="${mapX(med)}" y="160" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">Med</text>
                    <text x="${mapX(q3)}" y="160" fill="${c.blue}" font-size="10" font-weight="bold" text-anchor="middle">Q₃</text>
                    <text x="${mapX(max)}" y="160" fill="${c.text}" font-size="10" text-anchor="middle">Max</text>

                    <text x="170" y="180" fill="${c.cyan}" font-size="10" text-anchor="middle">Five-Number Summary Distribution</text>
                </svg>`;
            },

            /**
             * 52. OGIVE CURVE (Cumulative Frequency S-Curve)
             * Config: { title: 'Cumulative Frequency Curve (Ogive)' }
             */
            ogive_curve(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const title = cfg.title || 'Cumulative Frequency (Ogive)';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <line x1="45" y1="180" x2="315" y2="180" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="55" y1="190" x2="55" y2="25" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <text x="310" y="195" fill="${c.text}" font-size="10" font-weight="bold">Data Values</text>
                    <text x="65" y="30" fill="${c.text}" font-size="10" font-weight="bold">Cumulative Freq</text>

                    <!-- Ogive S-Curve -->
                    <path d="M 55 180 C 110 180, 140 160, 180 110 C 220 60, 250 45, 300 45" fill="none" stroke="${c.blue}" stroke-width="3"/>

                    <!-- 50% Median Line Dotted -->
                    <line x1="55" y1="110" x2="180" y2="110" stroke="${c.yellow}" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <circle cx="180" cy="110" r="4" fill="${c.yellow}"/>
                    <line x1="180" y1="110" x2="180" y2="180" stroke="${c.yellow}" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <text x="45" y="113" fill="${c.yellow}" font-size="9" text-anchor="end">50%</text>
                    <text x="180" y="194" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">Median</text>

                    <text x="180" y="20" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                </svg>`;
            },

            /**
             * 53. HISTOGRAM (Grouped Continuous Frequency)
             * Config: { title: 'Frequency Histogram' }
             */
            histogram_frequency(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
                const title = esc(cfg.title || 'Grouped Frequency Histogram');
                const freqs = Array.isArray(cfg.freqs) && cfg.freqs.length ? cfg.freqs.map(Number) : [8, 18, 25, 20, 11];
                const bins = Array.isArray(cfg.bins) && cfg.bins.length === freqs.length ? cfg.bins : [];
                const maxF = Math.max(...freqs, 1);
                const chartW = 240;
                const barW = chartW / freqs.length;
                const baseY = 170;
                const maxH = 125;
                const barsSvg = freqs.map((f, idx) => {
                    const bh = Math.max(4, Math.round((f / maxF) * maxH));
                    const bx = 50 + idx * barW;
                    const by = baseY - bh;
                    const alpha = (0.4 + 0.3 * (f / maxF)).toFixed(2);
                    const lbl = bins[idx] ? esc(bins[idx]) : '';
                    return `
                    <rect x="${bx}" y="${by}" width="${barW}" height="${bh}" fill="rgba(59, 130, 246, ${alpha})" stroke="${c.border}" stroke-width="1.5"/>
                    <text x="${bx + barW / 2}" y="${by - 4}" fill="${c.yellow}" font-size="9" font-weight="bold" text-anchor="middle">${f}</text>
                    ${lbl ? `<text x="${bx + barW / 2}" y="183" fill="${c.muted}" font-size="8.5" text-anchor="middle">${lbl}</text>` : ''}`;
                }).join('');

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <line x1="40" y1="${baseY}" x2="315" y2="${baseY}" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="50" y1="180" x2="50" y2="25" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <text x="310" y="196" fill="${c.text}" font-size="9.5" font-weight="bold" text-anchor="end">Intervals</text>
                    <text x="58" y="30" fill="${c.text}" font-size="10" font-weight="bold">Frequency</text>
                    ${barsSvg}
                    <text x="180" y="18" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                </svg>`;
            },

            /**
             * 54. EXPONENTIAL & LOGARITHMIC FUNCTIONS
             * Config: { base: 2, title: 'f(x) = 2^x and f⁻¹(x) = log₂(x)' }
             */
            exponential_log_graph(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const cx = 110;
                const cy = 130;
                const hideInverseEq = cfg.hide_inverse !== false;
                const onlyExp = cfg.only_exp === true;
                const title = cfg.title || (onlyExp ? 'Exponential Function y = a·b^(x+p) + q' : 'Exponential and Inverse Functions (Reflection y = x)');
                const qVal = cfg.q !== undefined ? Number(cfg.q) : -2;
                const asymY = cy - Math.min(35, Math.max(-35, qVal * 8));
                const asymLabel = (cfg.q !== undefined && cfg.show_asymptote_value !== false) ? `y = ${cfg.q}` : 'y = q';
                const aNeg = cfg.a !== undefined && Number(cfg.a) < 0;
                const decaying = cfg.base !== undefined && Number(cfg.base) > 0 && Number(cfg.base) < 1;
                const funcLabel = cfg.func_label || 'y = f(x)';
                let expPath;
                let funcLabelY = 38;
                if (!aNeg && !decaying) {
                    expPath = `M 25 ${asymY - 4} Q ${cx} ${asymY - 10} ${cx + 45} ${asymY - 45} Q ${cx + 85} ${asymY - 85} 245 24`;
                    funcLabelY = 36;
                } else if (!aNeg && decaying) {
                    expPath = `M 40 24 Q ${cx - 20} ${asymY - 75} ${cx + 25} ${asymY - 35} Q ${cx + 80} ${asymY - 8} 305 ${asymY - 4}`;
                    funcLabelY = 36;
                } else if (aNeg && !decaying) {
                    expPath = `M 25 ${asymY + 4} Q ${cx} ${asymY + 10} ${cx + 45} ${asymY + 42} Q ${cx + 85} ${asymY + 75} 245 190`;
                    funcLabelY = 175;
                } else {
                    expPath = `M 40 190 Q ${cx - 20} ${asymY + 70} ${cx + 25} ${asymY + 35} Q ${cx + 80} ${asymY + 8} 305 ${asymY + 4}`;
                    funcLabelY = 175;
                }

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <line x1="20" y1="${cy}" x2="320" y2="${cy}" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="${cx}" y1="195" x2="${cx}" y2="20" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <text x="315" y="${cy - 8}" fill="${c.text}" font-size="11" font-weight="bold">x</text>
                    <text x="${cx + 8}" y="25" fill="${c.text}" font-size="11" font-weight="bold">y</text>
                    <text x="${cx - 12}" y="${cy + 15}" fill="${c.muted}" font-size="10">0</text>

                    ${onlyExp ? `
                    <!-- Horizontal Asymptote -->
                    <line x1="20" y1="${asymY}" x2="315" y2="${asymY}" stroke="${c.yellow}" stroke-width="1.5" stroke-dasharray="4,4"/>
                    <text x="295" y="${asymY - 5}" fill="${c.yellow}" font-size="9" text-anchor="end">${asymLabel}</text>
                    <!-- Exponential Curve -->
                    <path d="${expPath}" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
                    <text x="250" y="${funcLabelY}" fill="${c.blue}" font-size="10" font-weight="bold">${funcLabel}</text>
                    ` : `
                    <!-- Line of symmetry y = x -->
                    <line x1="30" y1="210" x2="220" y2="20" stroke="${c.muted}" stroke-width="1.2" stroke-dasharray="3,3"/>
                    <text x="215" y="32" fill="${c.muted}" font-size="9">y = x</text>

                    <!-- Exponential Curve f(x) = 2^x passing through (0, 1) -->
                    <path d="M 25 ${cy - 2} Q ${cx - 20} ${cy - 5} ${cx} ${cy - 28} Q ${cx + 40} ${cy - 80} 185 25" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
                    <circle cx="${cx}" cy="${cy - 28}" r="3.5" fill="${c.yellow}"/>
                    <text x="${cx - 8}" y="${cy - 30}" fill="${c.yellow}" font-size="9" text-anchor="end">(0; 1)</text>
                    <text x="145" y="35" fill="${c.blue}" font-size="10" font-weight="bold">f(x) = 2ˣ</text>

                    <!-- Logarithmic Curve f⁻¹(x) passing through (1, 0) -->
                    <path d="M ${cx + 2} 195 Q ${cx + 5} ${cy + 20} ${cx + 28} ${cy} Q ${cx + 80} ${cy - 40} 295 65" fill="none" stroke="${c.green}" stroke-width="2.5"/>
                    <circle cx="${cx + 28}" cy="${cy}" r="3.5" fill="${c.yellow}"/>
                    <text x="${cx + 30}" y="${cy + 15}" fill="${c.yellow}" font-size="9">(1; 0)</text>
                    <text x="275" y="55" fill="${c.green}" font-size="10" font-weight="bold">${hideInverseEq ? 'y = f⁻¹(x)' : 'y = log₂(x)'}</text>
                    `}

                    <text x="220" y="195" fill="${c.cyan}" font-size="10" text-anchor="middle">${title}</text>
                </svg>`;
            },

            /**
             * 55. SNELL'S LAW & REFRACTION / TIR
             * Config: {
             *   medium1: 'Air (n₁ = 1.00)',
             *   medium2: 'Glass (n₂ = 1.52)',
             *   theta1: '45°',
             *   theta2: '28°',
             *   mode: 'refraction' | 'critical' | 'tir'
             * }
             */
            snell_refraction(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 220;
                const med1 = cfg.medium1 || (cfg.n1 !== undefined ? `Medium 1 (n₁ = ${cfg.n1})` : 'Medium 1 (n₁)');
                const med2 = cfg.medium2 || (cfg.n2 !== undefined ? `Medium 2 (n₂ = ${cfg.n2})` : 'Medium 2 (n₂)');
                const mode = cfg.mode || 'refraction';
                const t1 = cfg.theta1 || 'θ₁';
                const t2 = cfg.theta2 || (mode === 'critical' ? '90°' : (mode === 'tir' ? 'θᵣ' : 'θ₂'));
                const cx = 180;
                const cy = 110;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="180" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">Refraction of Light: Snell's Law</text>

                    <!-- Medium 2 Tinted Background -->
                    <rect x="20" y="${cy}" width="320" height="95" fill="rgba(6, 182, 212, 0.08)" rx="4"/>

                    <!-- Boundary Line -->
                    <line x1="20" y1="${cy}" x2="340" y2="${cy}" stroke="${c.cyan}" stroke-width="2"/>
                    <text x="25" y="${cy - 8}" fill="${c.text}" font-size="10" font-weight="bold">${med1}</text>
                    <text x="25" y="${cy + 18}" fill="${c.cyan}" font-size="10" font-weight="bold">${med2}</text>

                    <!-- Normal Line (Dashed) -->
                    <line x1="${cx}" y1="28" x2="${cx}" y2="202" stroke="${c.muted}" stroke-width="1.5" stroke-dasharray="4,4"/>
                    <text x="${cx + 6}" y="38" fill="${c.muted}" font-size="9">Normal</text>

                    <!-- Incident Ray (Top Left to Center) -->
                    <line x1="105" y1="35" x2="${cx}" y2="${cy}" stroke="${c.yellow}" stroke-width="2.5" marker-end="url(#dtech-arrow-yellow)"/>
                    <!-- Angle theta 1 Arc -->
                    <path d="M 155 85 A 35 35 0 0 0 180 75" fill="none" stroke="${c.yellow}" stroke-width="1.2"/>
                    <text x="160" y="70" fill="${c.yellow}" font-size="10" font-weight="bold">${t1}</text>

                    ${mode === 'critical' ? `
                    <!-- Critical Angle: Ray along boundary -->
                    <line x1="${cx}" y1="${cy}" x2="330" y2="${cy}" stroke="${c.red}" stroke-width="2.5" marker-end="url(#dtech-arrow-red)"/>
                    <text x="280" y="${cy - 8}" fill="${c.red}" font-size="9" font-weight="bold">θ₂ = 90°</text>
                    ` : mode === 'tir' ? `
                    <!-- Total Internal Reflection -->
                    <line x1="${cx}" y1="${cy}" x2="255" y2="35" stroke="${c.red}" stroke-width="2.5" marker-end="url(#dtech-arrow-red)"/>
                    <path d="M 180 75 A 35 35 0 0 0 205 85" fill="none" stroke="${c.red}" stroke-width="1.2"/>
                    <text x="200" y="70" fill="${c.red}" font-size="10" font-weight="bold">${t2}</text>
                    <text x="260" y="30" fill="${c.red}" font-size="9" font-weight="bold">TIR Ray</text>
                    ` : mode === 'incident_only' ? `
                    <!-- Incident Ray Only (Outcome not spoiled) -->
                    <text x="245" y="75" fill="${c.muted}" font-size="10" font-style="italic">Outcome at boundary?</text>
                    ` : `
                    <!-- Refracted Ray into Medium 2 -->
                    <line x1="${cx}" y1="${cy}" x2="235" y2="195" stroke="${c.red}" stroke-width="2.5" marker-end="url(#dtech-arrow-red)"/>
                    <!-- Angle theta 2 Arc -->
                    <path d="M 180 145 A 35 35 0 0 0 200 138" fill="none" stroke="${c.red}" stroke-width="1.2"/>
                    <text x="195" y="155" fill="${c.red}" font-size="10" font-weight="bold">${t2}</text>
                    `}
                </svg>`;
            },

            /**
             * 56. SINGLE-SLIT DIFFRACTION PATTERN & HUYGENS' PRINCIPLE
             * Config: {
             *   slit_width: 'a = 2.5 μm',
             *   wavelength: 'λ = 650 nm',
             *   min_label: 'θ₁ (First Minimum)'
             * }
             */
            single_slit_diffraction(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 220;
                const aLabel = cfg.slit_width || 'Slit width (a)';
                const lamLabel = cfg.wavelength || 'Wavelength (λ)';
                const minLabel = cfg.min_label || 'θ₁ (First Minimum)';

                const sx = 140;
                const cy = 110;
                const slitH = 30;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="180" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">Single-Slit Diffraction Pattern</text>

                    <!-- Incident Plane Wavefronts -->
                    <line x1="30" y1="40" x2="30" y2="180" stroke="${c.cyan}" stroke-width="2"/>
                    <line x1="60" y1="40" x2="60" y2="180" stroke="${c.cyan}" stroke-width="2"/>
                    <line x1="90" y1="40" x2="90" y2="180" stroke="${c.cyan}" stroke-width="2"/>
                    <line x1="120" y1="40" x2="120" y2="180" stroke="${c.cyan}" stroke-width="2"/>
                    <text x="75" y="32" fill="${c.cyan}" font-size="9" text-anchor="middle">${lamLabel}</text>
                    <line x1="75" y1="70" x2="105" y2="70" stroke="${c.yellow}" stroke-width="1.5" marker-end="url(#dtech-arrow-yellow)"/>

                    <!-- Slit Barrier -->
                    <line x1="${sx}" y1="30" x2="${sx}" y2="${cy - slitH / 2}" stroke="${c.text}" stroke-width="4"/>
                    <line x1="${sx}" y1="${cy + slitH / 2}" x2="${sx}" y2="190" stroke="${c.text}" stroke-width="4"/>
                    <!-- Slit width annotation -->
                    <line x1="${sx - 15}" y1="${cy - slitH / 2}" x2="${sx - 15}" y2="${cy + slitH / 2}" stroke="${c.yellow}" stroke-width="1.2"/>
                    <text x="${sx - 20}" y="${cy + 4}" fill="${c.yellow}" font-size="9" text-anchor="end">${aLabel}</text>

                    <!-- Central axis (dashed) -->
                    <line x1="${sx}" y1="${cy}" x2="330" y2="${cy}" stroke="${c.muted}" stroke-width="1" stroke-dasharray="3,3"/>

                    <!-- Screen (Right) -->
                    <line x1="320" y1="30" x2="320" y2="190" stroke="${c.muted}" stroke-width="2"/>
                    <text x="325" y="38" fill="${c.muted}" font-size="9">Screen</text>

                    <!-- Diffraction Intensity Profile on Screen -->
                    <path d="M 320 50 Q 280 60 320 70 Q 240 110 320 150 Q 280 160 320 170" fill="rgba(234, 179, 8, 0.15)" stroke="${c.yellow}" stroke-width="2"/>
                    <text x="270" y="${cy + 4}" fill="${c.yellow}" font-size="9" font-weight="bold" text-anchor="end">Central Max</text>
                    <circle cx="320" cy="70" r="2.5" fill="${c.red}"/>
                    <text x="315" y="65" fill="${c.red}" font-size="8" text-anchor="end">${minLabel}</text>
                </svg>`;
            },

            /**
             * 57. GAS LAW GRAPH (Boyle's, Charles's, Gay-Lussac's & Real Gas Deviations)
             * Config: {
             *   law: 'boyle_pv' | 'boyle_p_inv_v' | 'charles_v_t' | 'gay_lussac_p_t' | 'real_gas_deviation',
             *   title: 'Boyle\'s Law: P vs V',
             *   x_axis: 'Volume V (dm³)',
             *   y_axis: 'Pressure P (kPa)'
             * }
             */
            gas_law_graph(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 220;
                const law = cfg.law || 'boyle_pv';
                const title = cfg.title || "Gas Law Graphical Relationship";
                const xLabel = cfg.x_axis || "Volume V (dm³)";
                const yLabel = cfg.y_axis || "Pressure P (kPa)";
                const cx = 55;
                const cy = 175;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="180" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${title}</text>

                    <!-- Coordinate Axes -->
                    <line x1="${cx}" y1="${cy}" x2="330" y2="${cy}" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="${cx}" y1="${cy}" x2="${cx}" y2="30" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <text x="325" y="${cy + 16}" fill="${c.text}" font-size="10" font-weight="bold" text-anchor="end">${xLabel}</text>
                    <text x="${cx - 8}" y="35" fill="${c.text}" font-size="10" font-weight="bold" text-anchor="end">${yLabel}</text>
                    <text x="${cx - 10}" y="${cy + 12}" fill="${c.muted}" font-size="9">0</text>

                    ${law === 'boyle_pv' ? `
                    <!-- Boyle's Law: Hyperbolic Isotherm P vs V -->
                    <path d="M 75 50 Q 95 140 310 162" fill="none" stroke="${c.cyan}" stroke-width="2.5"/>
                    <text x="210" y="90" fill="${c.cyan}" font-size="10" font-weight="bold">T = constant (P ∝ 1/V)</text>
                    ` : law === 'boyle_p_inv_v' ? `
                    <!-- Boyle's Law: Linear P vs 1/V through origin -->
                    <line x1="${cx}" y1="${cy}" x2="305" y2="45" stroke="${c.cyan}" stroke-width="2.5"/>
                    <text x="220" y="80" fill="${c.cyan}" font-size="10" font-weight="bold">Slope = k = nRT</text>
                    ` : law === 'charles_v_t' ? `
                    <!-- Charles's Law: V vs T in °C or K -->
                    <line x1="${cx}" y1="120" x2="305" y2="45" stroke="${c.yellow}" stroke-width="2.5"/>
                    <line x1="${cx - 30}" y1="${cy}" x2="${cx}" y2="120" stroke="${c.yellow}" stroke-width="1.5" stroke-dasharray="3,3"/>
                    <circle cx="${cx - 30}" cy="${cy}" r="3" fill="${c.red}"/>
                    <text x="${cx - 25}" y="${cy - 8}" fill="${c.red}" font-size="9">-273 °C (0 K)</text>
                    <text x="220" y="65" fill="${c.yellow}" font-size="10" font-weight="bold">P = constant (V ∝ T)</text>
                    ` : law === 'gay_lussac_p_t' ? `
                    <!-- Gay-Lussac's Law: Linear P vs T(K) through origin -->
                    <line x1="${cx}" y1="${cy}" x2="305" y2="45" stroke="${c.green}" stroke-width="2.5"/>
                    <text x="220" y="80" fill="${c.green}" font-size="10" font-weight="bold">V = constant (P ∝ T)</text>
                    ` : `
                    <!-- Real Gas Deviations: PV/nRT vs P -->
                    <!-- Ideal gas reference line = 1.0 -->
                    <line x1="${cx}" y1="100" x2="315" y2="100" stroke="${c.muted}" stroke-width="1.5" stroke-dasharray="4,4"/>
                    <text x="${cx - 8}" y="103" fill="${c.muted}" font-size="9" text-anchor="end">1.0</text>
                    <text x="250" y="93" fill="${c.muted}" font-size="9">Ideal Gas (PV = nRT)</text>
                    <!-- Real Gas (e.g. CO2 / NH3 with attractive dip) -->
                    <path d="M ${cx} 100 Q 140 145 220 120 Q 280 90 315 45" fill="none" stroke="${c.red}" stroke-width="2.2"/>
                    <text x="315" y="40" fill="${c.red}" font-size="9" font-weight="bold" text-anchor="end">Real Gas</text>
                    `}
                </svg>`;
            },

            /**
             * 58. MOLECULAR GEOMETRY (VSEPR & Bond Polarity)
             * Config: { shape: 'linear'|'angular_bent'|'trigonal_planar'|'trigonal_pyramidal'|'tetrahedral'|'trigonal_bipyramidal'|'octahedral', center: 'C', outer: 'H', title: 'VSEPR Geometry', show_angle: false }
             */
            molecular_geometry(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const shape = cfg.shape || 'tetrahedral';
                const center = cfg.center || 'A';
                const outer = cfg.outer || 'X';
                const title = cfg.title || 'VSEPR Electron-Pair Geometry';
                const showAngle = cfg.show_angle === true;
                const cx = 170;
                const cy = 112;

                const atom = (x, y, lbl, col, r = 14) => `
                    <circle cx="${x}" cy="${y}" r="${r}" fill="${col}" opacity="0.22" stroke="${col}" stroke-width="2"/>
                    <text x="${x}" y="${y + 4}" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${lbl}</text>`;

                let body = '';
                if (shape === 'linear') {
                    body = `
                    <line x1="80" y1="${cy}" x2="260" y2="${cy}" stroke="${c.text}" stroke-width="3"/>
                    ${atom(cx, cy, center, c.blue, 16)}
                    ${atom(80, cy, outer, c.cyan)}
                    ${atom(260, cy, outer, c.cyan)}
                    ${showAngle ? `<text x="${cx}" y="${cy - 26}" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">180°</text>` : ''}`;
                } else if (shape === 'angular_bent') {
                    body = `
                    <line x1="${cx}" y1="${cy - 10}" x2="105" y2="160" stroke="${c.text}" stroke-width="3"/>
                    <line x1="${cx}" y1="${cy - 10}" x2="235" y2="160" stroke="${c.text}" stroke-width="3"/>
                    <ellipse cx="${cx - 14}" cy="${cy - 36}" rx="8" ry="12" fill="rgba(245,158,11,0.18)" stroke="${c.yellow}" stroke-width="1.2" stroke-dasharray="2,2"/>
                    <ellipse cx="${cx + 14}" cy="${cy - 36}" rx="8" ry="12" fill="rgba(245,158,11,0.18)" stroke="${c.yellow}" stroke-width="1.2" stroke-dasharray="2,2"/>
                    <text x="${cx}" y="${cy - 54}" fill="${c.yellow}" font-size="9" text-anchor="middle">2 Lone Pairs</text>
                    ${atom(cx, cy - 10, center, c.red, 16)}
                    ${atom(105, 160, outer, c.cyan)}
                    ${atom(235, 160, outer, c.cyan)}
                    ${showAngle ? `<text x="${cx}" y="${cy + 36}" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">~104.5°</text>` : ''}`;
                } else if (shape === 'trigonal_planar') {
                    body = `
                    <line x1="${cx}" y1="${cy}" x2="${cx}" y2="48" stroke="${c.text}" stroke-width="2.8"/>
                    <line x1="${cx}" y1="${cy}" x2="108" y2="152" stroke="${c.text}" stroke-width="2.8"/>
                    <line x1="${cx}" y1="${cy}" x2="232" y2="152" stroke="${c.text}" stroke-width="2.8"/>
                    ${atom(cx, cy, center, c.green, 16)}
                    ${atom(cx, 48, outer, c.cyan)}
                    ${atom(108, 152, outer, c.cyan)}
                    ${atom(232, 152, outer, c.cyan)}
                    ${showAngle ? `<text x="${cx + 28}" y="${cy - 14}" fill="${c.yellow}" font-size="10" font-weight="bold">120°</text>` : ''}`;
                } else if (shape === 'trigonal_pyramidal') {
                    body = `
                    <ellipse cx="${cx}" cy="${cy - 42}" rx="12" ry="16" fill="rgba(245,158,11,0.18)" stroke="${c.yellow}" stroke-width="1.2" stroke-dasharray="2,2"/>
                    <text x="${cx}" y="${cy - 62}" fill="${c.yellow}" font-size="9" text-anchor="middle">Lone Pair</text>
                    <line x1="${cx}" y1="${cy - 5}" x2="102" y2="154" stroke="${c.text}" stroke-width="2.8"/>
                    <line x1="${cx}" y1="${cy - 5}" x2="238" y2="154" stroke="${c.text}" stroke-width="2.8"/>
                    <line x1="${cx}" y1="${cy - 5}" x2="${cx}" y2="170" stroke="${c.text}" stroke-width="2.8"/>
                    ${atom(cx, cy - 5, center, c.blue, 16)}
                    ${atom(102, 154, outer, c.cyan)}
                    ${atom(238, 154, outer, c.cyan)}
                    ${atom(cx, 170, outer, c.cyan)}
                    ${showAngle ? `<text x="${cx + 38}" y="${cy + 36}" fill="${c.yellow}" font-size="10" font-weight="bold">~107°</text>` : ''}`;
                } else {
                    body = `
                    <line x1="${cx}" y1="${cy}" x2="${cx}" y2="48" stroke="${c.text}" stroke-width="2.8"/>
                    <line x1="${cx}" y1="${cy}" x2="102" y2="148" stroke="${c.text}" stroke-width="2.8"/>
                    <line x1="${cx}" y1="${cy}" x2="238" y2="148" stroke="${c.text}" stroke-width="2.8"/>
                    <line x1="${cx}" y1="${cy}" x2="195" y2="176" stroke="${c.text}" stroke-width="2.8"/>
                    ${atom(cx, cy, center, c.blue, 16)}
                    ${atom(cx, 48, outer, c.cyan)}
                    ${atom(102, 148, outer, c.cyan)}
                    ${atom(238, 148, outer, c.cyan)}
                    ${atom(195, 176, outer, c.cyan)}
                    ${showAngle ? `<text x="${cx + 32}" y="${cy - 12}" fill="${c.yellow}" font-size="10" font-weight="bold">109.5°</text>` : ''}`;
                }

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${title}</text>
                    ${body}
                </svg>`;
            },

            /**
             * 59. STOICHIOMETRY FLASK & BALANCE SETUP
             * Config: { gas: 'H₂', title: 'Stoichiometric Reaction Vessel', stp: true }
             */
            stoichiometry_flask(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const title = cfg.title || 'Quantitative Reaction Apparatus';
                const gasRaw = String(cfg.gas || 'Gas');
                const subMap = {'0':'₀','1':'₁','2':'₂','3':'₃','4':'₄','5':'₅','6':'₆','7':'₇','8':'₈','9':'₉'};
                const gas = gasRaw.replace(/_\{?(\d+)\}?/g, (_, ds) => ds.split('').map(d => subMap[d] || d).join(''));
                const isStp = cfg.stp === true;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${title}</text>
                    <!-- Electronic Balance Base -->
                    <rect x="45" y="165" width="120" height="24" rx="4" fill="${c.bg}" stroke="${c.border}" stroke-width="2"/>
                    <text x="105" y="181" fill="${c.green}" font-size="10" font-weight="bold" text-anchor="middle">Mass Balance</text>
                    <!-- Conical Flask -->
                    <polygon points="75,165 135,165 117,95 93,95" fill="rgba(59, 130, 246, 0.2)" stroke="${c.blue}" stroke-width="2"/>
                    <rect x="92" y="83" width="26" height="12" fill="#475569"/>
                    <text x="105" y="152" fill="${c.cyan}" font-size="9" text-anchor="middle">Reactants</text>
                    <!-- Delivery Tube to Gas Collection -->
                    <path d="M 105 83 L 105 55 L 220 55 L 220 92" fill="none" stroke="${c.yellow}" stroke-width="2.5"/>
                    <text x="165" y="48" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">${gas}</text>
                    <!-- Graduated Gas Cylinder -->
                    <rect x="200" y="92" width="42" height="80" rx="4" fill="rgba(16, 185, 129, 0.14)" stroke="${c.green}" stroke-width="2"/>
                    <line x1="200" y1="115" x2="212" y2="115" stroke="${c.muted}" stroke-width="1.2"/>
                    <line x1="200" y1="135" x2="212" y2="135" stroke="${c.muted}" stroke-width="1.2"/>
                    <line x1="200" y1="155" x2="212" y2="155" stroke="${c.muted}" stroke-width="1.2"/>
                    <text x="275" y="128" fill="${c.muted}" font-size="9" text-anchor="middle">${isStp ? 'STP Conditions' : 'Collected Gas'}</text>
                    <text x="275" y="142" fill="${c.cyan}" font-size="9" text-anchor="middle">${isStp ? '(273 K, 101.3 kPa)' : 'V (dm³)'}</text>
                </svg>`;
            },

            /**
             * 60. FLOOR PLAN SCALE DIAGRAM (Math Literacy)
             * Config: { scale_text: '1 : 100', room_a: 'Living Room', room_b: 'Kitchen', width_label: 'W', length_label: 'L', title: 'Architectural Floor Plan' }
             */
            floor_plan_scale(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 220;
                const title = cfg.title || 'Building Floor Plan';
                const scaleText = cfg.scale_text || 'Scale Diagram';
                const roomA = cfg.room_a || 'Main Room';
                const roomB = cfg.room_b || 'Store / Utility';
                const lLbl = cfg.length_label || 'Length';
                const wLbl = cfg.width_label || 'Width';
                const spanRoomA = Boolean(cfg.span_room_a);
                const xEnd = spanRoomA ? 185 : 275;
                const lTextX = spanRoomA ? 115 : 160;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="165" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${title}</text>
                    <!-- Outer Walls -->
                    <rect x="45" y="40" width="230" height="125" fill="rgba(59, 130, 246, 0.08)" stroke="${c.text}" stroke-width="3"/>
                    <!-- Dividing Wall -->
                    <line x1="185" y1="40" x2="185" y2="165" stroke="${c.text}" stroke-width="2.5"/>
                    <!-- Door Swing Arc -->
                    <path d="M 185 115 A 22 22 0 0 1 207 93" fill="none" stroke="${c.yellow}" stroke-width="1.5" stroke-dasharray="3,2"/>
                    <line x1="185" y1="115" x2="185" y2="93" stroke="${c.bg}" stroke-width="4"/>
                    <text x="115" y="108" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="middle">${roomA}</text>
                    <text x="230" y="108" fill="${c.green}" font-size="10" font-weight="bold" text-anchor="middle">${roomB}</text>
                    <!-- Dimension Arrows -->
                    <line x1="45" y1="182" x2="${xEnd}" y2="182" stroke="${c.yellow}" stroke-width="1.5" marker-start="url(#dtech-arrow-yellow)" marker-end="url(#dtech-arrow-yellow)"/>
                    <text x="${lTextX}" y="196" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">${lLbl}</text>
                    <line x1="30" y1="40" x2="30" y2="165" stroke="${c.yellow}" stroke-width="1.5" marker-start="url(#dtech-arrow-yellow)" marker-end="url(#dtech-arrow-yellow)"/>
                    <text x="20" y="105" fill="${c.yellow}" font-size="10" font-weight="bold" transform="rotate(-90, 20, 105)" text-anchor="middle">${wLbl}</text>
                    <!-- North Arrow & Scale -->
                    <line x1="315" y1="80" x2="315" y2="42" stroke="${c.red}" stroke-width="2" marker-end="url(#dtech-arrow-red)"/>
                    <text x="315" y="35" fill="${c.red}" font-size="11" font-weight="bold" text-anchor="middle">N</text>
                    <rect x="285" y="135" width="62" height="22" rx="4" fill="${c.bg}" stroke="${c.border}" stroke-width="1.2"/>
                    <text x="316" y="150" fill="${c.muted}" font-size="9" text-anchor="middle">${scaleText}</text>
                </svg>`;
            },

            /**
             * 61. TARIFF / BREAK-EVEN GRAPH (Math Literacy)
             * Config: { title: 'Income vs Expenses Break-Even', x_label: 'Units Sold', y_label: 'Amount (R)' }
             */
            tariff_break_even(cfg) {
                const c = this.getColors();
                const width = 350;
                const height = 210;
                const title = cfg.title || 'Cost vs Income Analysis';
                const xLbl = cfg.x_label || 'Quantity / Units';
                const yLbl = cfg.y_label || 'Amount (Rand)';
                const isPlanCompare = /plan\s*a|plan\s*b|tariff/i.test(title) && !/income|revenue|break/i.test(title);
                const line1Lbl = cfg.line1_label || (isPlanCompare ? 'Plan A' : 'Total Cost');
                const line2Lbl = cfg.line2_label || (isPlanCompare ? 'Plan B' : 'Income');

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="180" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${title}</text>
                    <line x1="50" y1="175" x2="325" y2="175" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="55" y1="180" x2="55" y2="28" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <text x="320" y="193" fill="${c.text}" font-size="10" font-weight="bold" text-anchor="end">${xLbl}</text>
                    <text x="64" y="34" fill="${c.text}" font-size="10" font-weight="bold">${yLbl}</text>
                    <!-- Fixed + Variable Cost Line -->
                    <line x1="55" y1="135" x2="305" y2="68" stroke="${c.red}" stroke-width="2.5"/>
                    <text x="298" y="84" fill="${c.red}" font-size="10" font-weight="bold" text-anchor="end">${line1Lbl}</text>
                    <!-- Income Line from Origin -->
                    <line x1="55" y1="175" x2="295" y2="42" stroke="${c.green}" stroke-width="2.5"/>
                    <text x="285" y="38" fill="${c.green}" font-size="10" font-weight="bold" text-anchor="end">${line2Lbl}</text>
                    <!-- Break-Even Point -->
                    <circle cx="177" cy="107" r="4.5" fill="${c.yellow}"/>
                    <line x1="177" y1="107" x2="177" y2="175" stroke="${c.yellow}" stroke-width="1.4" stroke-dasharray="3,3"/>
                    <text x="177" y="190" fill="${c.yellow}" font-size="9" font-weight="bold" text-anchor="middle">Break-even</text>
                </svg>`;
            },

            /**
             * 62. SOIL PROFILE HORIZONS (Agricultural Sciences)
             * Config: { highlight: 'A'|'B'|'C'|'O'|'R'|'', title: 'Soil Profile Horizons' }
             */
            soil_profile(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 220;
                const hl = cfg.highlight || '';
                const title = cfg.title || 'Vertical Soil Profile Cross-Section';
                const horizons = [
                    { code: 'O', y: 34, h: 24, col: '#365314', desc: 'Organic Litter Layer' },
                    { code: 'A', y: 58, h: 36, col: '#78350f', desc: 'Topsoil (Humus-Rich)' },
                    { code: 'B', y: 94, h: 42, col: '#b45309', desc: 'Subsoil (Illuviation)' },
                    { code: 'C', y: 136, h: 38, col: '#78716c', desc: 'Parent Material' },
                    { code: 'R', y: 174, h: 32, col: '#475569', desc: 'Unweathered Bedrock' }
                ];

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${title}</text>
                    ${horizons.map(hz => {
                        const isHl = hl === hz.code;
                        return `
                        <rect x="65" y="${hz.y}" width="110" height="${hz.h}" fill="${hz.col}" opacity="${isHl ? '0.95' : '0.65'}" stroke="${isHl ? c.yellow : c.border}" stroke-width="${isHl ? '2.8' : '1.2'}"/>
                        <text x="120" y="${hz.y + hz.h / 2 + 4}" fill="#ffffff" font-size="11" font-weight="bold" text-anchor="middle">${isHl ? '?' : hz.code + ' Horizon'}</text>
                        <text x="190" y="${hz.y + hz.h / 2 + 4}" fill="${isHl ? c.yellow : c.muted}" font-size="10">${isHl ? 'Target Horizon' : hz.desc}</text>`;
                    }).join('')}
                </svg>`;
            },

            /**
             * 63. SOIL TEXTURE COMPOSITION (Agricultural Sciences)
             * Config: { sand: 60, silt: 25, clay: 15, title: 'Soil Texture Composition' }
             */
            soil_texture_triangle(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const sand = cfg.sand !== undefined ? cfg.sand : 50;
                const silt = cfg.silt !== undefined ? cfg.silt : 30;
                const clay = cfg.clay !== undefined ? cfg.clay : 20;
                const title = cfg.title || 'Soil Particle Size Fractions (%)';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${title}</text>
                    <polygon points="170,38 70,175 270,175" fill="rgba(59, 130, 246, 0.1)" stroke="${c.blue}" stroke-width="2"/>
                    <text x="170" y="32" fill="${c.red}" font-size="10" font-weight="bold" text-anchor="middle">Clay (${clay}%)</text>
                    <text x="64" y="192" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">Sand (${sand}%)</text>
                    <text x="276" y="192" fill="${c.green}" font-size="10" font-weight="bold" text-anchor="middle">Silt (${silt}%)</text>
                    <rect x="95" y="105" width="150" height="24" rx="4" fill="${c.bg}" stroke="${c.border}" stroke-width="1.2"/>
                    <text x="170" y="121" fill="${c.cyan}" font-size="10" font-weight="bold" text-anchor="middle">Sample: ${sand}% / ${silt}% / ${clay}%</text>
                </svg>`;
            },

            /**
             * 64. CHLOROPLAST & PHOTOSYNTHESIS (Life Sciences G11)
             * Config: { highlight: 'grana'|'stroma'|'light'|'calvin', title: 'Chloroplast Structure & Stages' }
             */
            chloroplast_photosynthesis(cfg) {
                const c = this.getColors();
                const width = 350;
                const height = 210;
                const title = cfg.title || 'Chloroplast: Photosynthesis';
                const hl = cfg.highlight || '';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="175" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${title}</text>
                    <!-- Double Membrane -->
                    <ellipse cx="175" cy="112" rx="135" ry="72" fill="rgba(16, 185, 129, 0.12)" stroke="${c.green}" stroke-width="3"/>
                    <ellipse cx="175" cy="112" rx="127" ry="64" fill="none" stroke="${c.green}" stroke-width="1.5"/>
                    <!-- Grana (Thylakoid Stacks) -->
                    ${[105, 175, 245].map(gx => [92, 104, 116, 128].map(gy => `<rect x="${gx - 18}" y="${gy}" width="36" height="8" rx="3" fill="${hl === 'grana' ? c.yellow : c.green}" opacity="0.75" stroke="${c.text}" stroke-width="0.8"/>`).join('')).join('')}
                    <line x1="123" y1="112" x2="157" y2="112" stroke="${c.green}" stroke-width="2"/>
                    <line x1="193" y1="112" x2="227" y2="112" stroke="${c.green}" stroke-width="2"/>
                    <!-- Labels -->
                    <text x="105" y="76" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">${hl === 'grana' ? 'Structure A' : 'Grana (Light Phase)'}</text>
                    <text x="245" y="158" fill="${c.cyan}" font-size="10" font-weight="bold" text-anchor="middle">${hl === 'stroma' ? 'Region B' : 'Stroma (Calvin Cycle)'}</text>
                    <text x="65" y="42" fill="${c.yellow}" font-size="9">Light + H₂O</text>
                    <text x="275" y="42" fill="${c.cyan}" font-size="9" text-anchor="end">CO₂ → Glucose</text>
                </svg>`;
            },

            /**
             * 65. MITOCHONDRION & CELLULAR RESPIRATION (Life Sciences G11)
             * Config: { highlight: 'cristae'|'matrix', title: 'Mitochondrion: Aerobic Respiration' }
             */
            mitochondrion_respiration(cfg) {
                const c = this.getColors();
                const width = 350;
                const height = 210;
                const title = cfg.title || 'Mitochondrion Structure';
                const hl = cfg.highlight || '';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="175" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${title}</text>
                    <!-- Outer Membrane -->
                    <rect x="45" y="48" width="260" height="124" rx="58" fill="rgba(239, 68, 68, 0.12)" stroke="${c.red}" stroke-width="3"/>
                    <!-- Folded Inner Membrane (Cristae) -->
                    <path d="M 65 110 C 65 65, 95 65, 105 95 C 110 115, 120 65, 138 65 C 155 65, 160 115, 175 115 C 190 115, 195 65, 212 65 C 230 65, 238 115, 250 95 C 260 65, 285 65, 285 110 C 285 155, 260 155, 248 125 C 236 105, 228 155, 210 155 C 192 155, 188 105, 175 105 C 162 105, 158 155, 140 155 C 122 155, 114 105, 102 125 C 90 155, 65 155, 65 110 Z" fill="rgba(245, 158, 11, 0.16)" stroke="${c.yellow}" stroke-width="2"/>
                    <text x="175" y="192" fill="${c.cyan}" font-size="10" font-weight="bold" text-anchor="middle">${hl === 'cristae' ? 'Part A: Folded Inner Membrane' : (hl === 'matrix' ? 'Region B: Fluid Interior' : 'Cristae (Ox. Phos.) &amp; Matrix (Krebs)')}</text>
                </svg>`;
            },

            /**
             * 66. SMALL INTESTINE VILLUS (Life Sciences G11)
             * Config: { highlight: 'lacteal'|'capillary'|'epithelium', title: 'Structure of an Intestinal Villus' }
             */
            villus_nutrition(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 220;
                const title = cfg.title || 'Intestinal Villus Cross-Section';
                const hl = cfg.highlight || '';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${title}</text>
                    <!-- Epithelial Layer -->
                    <path d="M 95 195 L 95 95 C 95 38, 245 38, 245 95 L 245 195" fill="rgba(59, 130, 246, 0.1)" stroke="${c.blue}" stroke-width="6"/>
                    <!-- Capillary Loop -->
                    <path d="M 132 195 L 132 95 C 132 62, 208 62, 208 95 L 208 195" fill="none" stroke="${c.red}" stroke-width="3"/>
                    <!-- Central Lacteal -->
                    <path d="M 162 195 L 162 85 C 162 72, 178 72, 178 85 L 178 195" fill="rgba(16, 185, 129, 0.35)" stroke="${c.green}" stroke-width="2"/>
                    <text x="60" y="95" fill="${c.blue}" font-size="10" font-weight="bold" text-anchor="end">${hl === 'epithelium' ? 'A' : 'Epithelium'}</text>
                    <text x="272" y="115" fill="${c.red}" font-size="10" font-weight="bold">${hl === 'capillary' ? 'B' : 'Capillaries'}</text>
                    <text x="170" y="210" fill="${c.green}" font-size="10" font-weight="bold" text-anchor="middle">${hl === 'lacteal' ? 'Central Vessel C' : 'Central Lacteal'}</text>
                </svg>`;
            },

            /**
             * 67. ALVEOLUS & CAPILLARY GAS EXCHANGE (Life Sciences G11)
             * Config: { title: 'Alveolar Gas Exchange' }
             */
            alveoli_gas_exchange(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const title = cfg.title || 'Alveolus &amp; Pulmonary Capillary';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${title}</text>
                    <!-- Alveolus Air Sac -->
                    <path d="M 150 35 L 150 62 C 110 68, 95 105, 120 132 C 145 158, 195 158, 220 132 C 245 105, 230 68, 190 62 L 190 35" fill="rgba(6, 182, 212, 0.14)" stroke="${c.cyan}" stroke-width="2.5"/>
                    <text x="170" y="102" fill="${c.cyan}" font-size="10" font-weight="bold" text-anchor="middle">Alveolar Air</text>
                    <!-- Pulmonary Capillary Below -->
                    <path d="M 45 168 Q 170 185 295 168" fill="none" stroke="${c.red}" stroke-width="14" opacity="0.28"/>
                    <path d="M 45 161 Q 170 178 295 161" fill="none" stroke="${c.red}" stroke-width="1.8"/>
                    <path d="M 45 175 Q 170 192 295 175" fill="none" stroke="${c.red}" stroke-width="1.8"/>
                    <!-- Diffusion Arrows -->
                    <line x1="150" y1="138" x2="150" y2="165" stroke="${c.green}" stroke-width="2" marker-end="url(#dtech-arrow-green)"/>
                    <text x="135" y="154" fill="${c.green}" font-size="9" font-weight="bold" text-anchor="end">O₂</text>
                    <line x1="192" y1="165" x2="192" y2="138" stroke="${c.yellow}" stroke-width="2" marker-end="url(#dtech-arrow-yellow)"/>
                    <text x="206" y="154" fill="${c.yellow}" font-size="9" font-weight="bold">CO₂</text>
                </svg>`;
            },

            /**
             * 68. RENAL NEPHRON (Life Sciences G11)
             * Config: { highlight: 'bowman'|'pct'|'henle'|'collecting', title: 'Structure of a Nephron' }
             */
            nephron_excretion(cfg) {
                const c = this.getColors();
                const width = 350;
                const height = 210;
                const title = cfg.title || 'Kidney Nephron Functional Unit';
                const hl = cfg.highlight || '';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="175" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${title}</text>
                    <!-- Bowman's Capsule + Glomerulus -->
                    <path d="M 75 55 C 50 55, 50 105, 75 105 L 105 90" fill="rgba(59, 130, 246, 0.15)" stroke="${c.blue}" stroke-width="2.5"/>
                    <circle cx="80" cy="80" r="14" fill="rgba(239, 68, 68, 0.3)" stroke="${c.red}" stroke-width="2"/>
                    <!-- PCT -> Loop of Henle -> DCT -> Collecting Duct -->
                    <path d="M 105 90 Q 125 65 145 90 L 145 170 Q 160 190 175 170 L 175 90 Q 200 65 225 90 L 255 90 L 255 185" fill="none" stroke="${c.yellow}" stroke-width="3"/>
                    <text x="72" y="45" fill="${c.red}" font-size="9" font-weight="bold" text-anchor="middle">${hl === 'bowman' ? 'Region 1' : 'Malpighian Body'}</text>
                    <text x="160" y="198" fill="${c.yellow}" font-size="9" font-weight="bold" text-anchor="middle">${hl === 'henle' ? 'Region 3' : 'Loop of Henle'}</text>
                    <text x="270" y="140" fill="${c.cyan}" font-size="9" font-weight="bold">${hl === 'collecting' ? 'Duct 4' : 'Collecting Duct'}</text>
                </svg>`;
            },

            /**
             * 69. POPULATION GROWTH CURVE & PYRAMID (Life Sciences G11)
             * Config: { mode: 'logistic'|'geometric'|'pyramid_expanding'|'pyramid_declining', title: 'Population Growth Model' }
             */
            population_curve(cfg) {
                const c = this.getColors();
                const width = 350;
                const height = 210;
                const mode = cfg.mode || 'logistic';
                const title = cfg.title || 'Population Ecology Graph';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="175" y="18" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${title}</text>
                    <line x1="45" y1="175" x2="315" y2="175" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="55" y1="185" x2="55" y2="30" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    ${mode === 'geometric' ? `
                    <path d="M 55 170 Q 190 165 285 40" fill="none" stroke="${c.red}" stroke-width="2.5"/>
                    <text x="295" y="190" fill="${c.muted}" font-size="9" text-anchor="end">Time</text>
                    <text x="64" y="38" fill="${c.muted}" font-size="9">Population Size (N)</text>
                    ` : mode === 'pyramid_expanding' ? `
                    <polygon points="85,170 265,170 185,45 165,45" fill="rgba(16, 185, 129, 0.25)" stroke="${c.green}" stroke-width="2"/>
                    <text x="175" y="192" fill="${c.green}" font-size="10" font-weight="bold" text-anchor="middle">Wide Base (Pre-reproductive)</text>
                    ` : mode === 'pyramid_declining' ? `
                    <polygon points="145,170 205,170 235,95 205,45 145,45 115,95" fill="rgba(245, 158, 11, 0.25)" stroke="${c.yellow}" stroke-width="2"/>
                    <text x="175" y="192" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">Narrow Base</text>
                    ` : `
                    <line x1="55" y1="55" x2="305" y2="55" stroke="${c.red}" stroke-width="1.5" stroke-dasharray="4,4"/>
                    <text x="295" y="48" fill="${c.red}" font-size="9" font-weight="bold" text-anchor="end">Carrying Capacity (K)</text>
                    <path d="M 55 170 C 120 170, 145 140, 175 110 C 205 80, 230 58, 300 58" fill="none" stroke="${c.blue}" stroke-width="2.5"/>
                    <text x="295" y="190" fill="${c.muted}" font-size="9" text-anchor="end">Time</text>
                    <text x="64" y="38" fill="${c.muted}" font-size="9">Population Size (N)</text>
                    `}
                </svg>`;
            },

            /**
             * 70. CUBIC GRAPH (Grade 12 Calculus)
             * Config: { a_sign: 1|-1, show_coords: false, show_inflection: true, title: 'Cubic Function f(x)' }
             */
            cubic_graph(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const pos = Number(cfg.a_sign || 1) >= 0;
                const title = cfg.title || 'Cubic Function f(x)';
                const aLbl = cfg.label_a || 'A';
                const bLbl = cfg.label_b || 'B';
                const hasY = cfg.y1 !== undefined && cfg.y2 !== undefined;
                const hasX = cfg.x1 !== undefined && cfg.x2 !== undefined;
                let cy = 110;
                let dy = 0;
                if (hasY) {
                    const y1 = Number(cfg.y1);
                    const y2 = Number(cfg.y2);
                    if (Math.max(y1, y2) < 0) {
                        cy = 38;
                        dy = 16;
                    } else if (Math.min(y1, y2) > 0) {
                        cy = 186;
                        dy = -16;
                    }
                }
                let cx = 140;
                if (hasX) {
                    const x1 = Number(cfg.x1);
                    const x2 = Number(cfg.x2);
                    if (Math.min(x1, x2) < 0 && Math.max(x1, x2) > 0) {
                        cx = 168;
                    } else if (Math.min(x1, x2) >= 0) {
                        cx = 72;
                    } else if (Math.max(x1, x2) <= 0) {
                        cx = 262;
                    }
                }
                const sy = (v) => v + dy;
                const curvePath = pos
                    ? `M 48 ${sy(180)} C 85 ${sy(180)}, 95 ${sy(55)}, 125 ${sy(55)} C 155 ${sy(55)}, 175 ${sy(162)}, 210 ${sy(162)} C 245 ${sy(162)}, 260 ${sy(42)}, 290 ${sy(38)}`
                    : `M 48 ${sy(40)} C 85 ${sy(40)}, 95 ${sy(162)}, 125 ${sy(162)} C 155 ${sy(162)}, 175 ${sy(55)}, 210 ${sy(55)} C 245 ${sy(55)}, 260 ${sy(175)}, 290 ${sy(180)}`;
                const ay = sy(pos ? 55 : 162);
                const by = sy(pos ? 162 : 55);
                const xLblY = cy < 60 ? cy + 12 : cy - 8;

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="18" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                    <line x1="22" y1="${cy}" x2="318" y2="${cy}" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="${cx}" y1="196" x2="${cx}" y2="26" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <text x="314" y="${xLblY}" fill="${c.text}" font-size="11" font-weight="bold">x</text>
                    <text x="${cx + 8}" y="34" fill="${c.text}" font-size="11" font-weight="bold">y</text>

                    <path d="${curvePath}" fill="none" stroke="${c.blue}" stroke-width="2.6"/>

                    <circle cx="125" cy="${ay}" r="4" fill="${c.yellow}"/>
                    <text x="125" y="${pos ? ay - 9 : ay + 15}" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">${aLbl}</text>

                    <circle cx="210" cy="${by}" r="4" fill="${c.green}"/>
                    <text x="210" y="${pos ? by + 15 : by - 9}" fill="${c.green}" font-size="10" font-weight="bold" text-anchor="middle">${bLbl}</text>

                    ${cfg.show_inflection ? `
                    <circle cx="168" cy="${sy(108)}" r="3.5" fill="${c.cyan}"/>
                    <text x="176" y="${sy(106)}" fill="${c.cyan}" font-size="9" font-weight="bold">${cfg.inflection_label || 'I'}</text>
                    ` : ''}
                    <text x="332" y="205" fill="${c.muted}" font-size="8" text-anchor="end">Not drawn to scale</text>
                </svg>`;
            },

            /**
             * 71. VENN DIAGRAM (Two-Event Sample Space, Probability)
             * Config: { label_a: 'A', label_b: 'B', only_a: '0.25', both: 'x', only_b: '0.3', neither: 'y', title: 'Sample Space S' }
             */
            venn_diagram(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const title = cfg.title || 'Sample Space S';
                const la = cfg.label_a || 'A';
                const lb = cfg.label_b || 'B';
                const onlyA = cfg.only_a !== undefined ? cfg.only_a : 'a';
                const both = cfg.both !== undefined ? cfg.both : 'x';
                const onlyB = cfg.only_b !== undefined ? cfg.only_b : 'b';
                const neither = cfg.neither !== undefined ? cfg.neither : 'c';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="18" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                    <rect x="28" y="30" width="284" height="162" fill="rgba(15, 23, 42, 0.55)" stroke="${c.border}" stroke-width="2"/>
                    <text x="40" y="48" fill="${c.muted}" font-size="11" font-weight="bold">S</text>

                    <circle cx="132" cy="112" r="56" fill="rgba(59, 130, 246, 0.16)" stroke="${c.blue}" stroke-width="2.2"/>
                    <circle cx="208" cy="112" r="56" fill="rgba(16, 185, 129, 0.16)" stroke="${c.green}" stroke-width="2.2"/>

                    <text x="86" y="54" fill="${c.blue}" font-size="11" font-weight="bold">${la}</text>
                    <text x="254" y="54" fill="${c.green}" font-size="11" font-weight="bold" text-anchor="end">${lb}</text>

                    <text x="104" y="116" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${onlyA}</text>
                    <text x="170" y="116" fill="${c.yellow}" font-size="12" font-weight="bold" text-anchor="middle">${both}</text>
                    <text x="236" y="116" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${onlyB}</text>
                    <text x="292" y="180" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="end">${neither}</text>
                </svg>`;
            },

            /**
             * 72. SCATTER PLOT & REGRESSION LINE (Statistics & Bivariate Data)
             * Config: { r_type: 'strong_pos'|'weak_pos'|'strong_neg'|'weak_neg'|'none', show_line: true, title: 'Scatter Plot' }
             */
            scatter_regression(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 210;
                const title = cfg.title || 'Scatter Plot &amp; Line of Best Fit';
                const rType = cfg.r_type || 'strong_pos';
                const showLine = cfg.show_line !== false;
                const xLbl = cfg.x_label || 'x';
                const yLbl = cfg.y_label || 'y';

                const pointSets = {
                    strong_pos: [[75,160],[100,145],[125,134],[150,118],[180,104],[205,90],[235,74],[265,58]],
                    weak_pos: [[75,155],[105,120],[130,152],[160,108],[185,132],[215,82],[240,108],[270,62]],
                    strong_neg: [[75,58],[105,74],[130,88],[160,104],[185,118],[215,134],[245,148],[270,162]],
                    weak_neg: [[75,65],[105,98],[135,72],[160,122],[190,95],[220,142],[245,118],[270,155]],
                    none: [[75,70],[95,150],[125,90],[155,145],[185,65],[215,152],[245,88],[275,130]],
                };
                const pts = pointSets[rType] || pointSets.strong_pos;
                const isNeg = rType === 'strong_neg' || rType === 'weak_neg';
                const dots = pts.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="3.8" fill="${c.blue}"/>`).join('');

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="18" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                    <line x1="45" y1="178" x2="315" y2="178" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <line x1="55" y1="188" x2="55" y2="28" stroke="${c.text}" stroke-width="1.8" marker-end="url(#dtech-arrow-main)"/>
                    <text x="310" y="194" fill="${c.muted}" font-size="10" font-weight="bold" text-anchor="end">${xLbl}</text>
                    <text x="64" y="36" fill="${c.muted}" font-size="10" font-weight="bold">${yLbl}</text>
                    ${showLine && rType !== 'none' ? `
                    <line x1="68" y1="${isNeg ? 54 : 165}" x2="282" y2="${isNeg ? 165 : 54}" stroke="${c.yellow}" stroke-width="2" stroke-dasharray="5,4"/>
                    ` : ''}
                    ${dots}
                </svg>`;
            },

            /**
             * 73. PROPORTIONALITY TRIANGLE (Euclidean Geometry: DE || BC)
             * Config: { ad: '4', db: '6', ae: '6', ec: 'x', title: 'Triangle ABC with DE || BC' }
             */
            proportionality_triangle(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 220;
                const title = cfg.title || 'Triangle ABC with DE || BC';
                const ad = cfg.ad !== undefined ? cfg.ad : 'AD';
                const db = cfg.db !== undefined ? cfg.db : 'DB';
                const ae = cfg.ae !== undefined ? cfg.ae : 'AE';
                const ec = cfg.ec !== undefined ? cfg.ec : 'EC';

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <text x="170" y="18" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>

                    <!-- Triangle ABC -->
                    <polygon points="170,40 68,186 272,186" fill="rgba(59, 130, 246, 0.1)" stroke="${c.blue}" stroke-width="2.2"/>
                    <!-- Parallel Segment DE -->
                    <line x1="125" y1="104" x2="215" y2="104" stroke="${c.yellow}" stroke-width="2.2"/>
                    <!-- Parallel tick marks on DE and BC -->
                    <polyline points="166,100 174,104 166,108" fill="none" stroke="${c.yellow}" stroke-width="1.8"/>
                    <polyline points="166,182 174,186 166,190" fill="none" stroke="${c.yellow}" stroke-width="1.8"/>

                    <!-- Vertex labels -->
                    <text x="170" y="33" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">A</text>
                    <text x="56" y="192" fill="${c.text}" font-size="11" font-weight="bold">B</text>
                    <text x="278" y="192" fill="${c.text}" font-size="11" font-weight="bold">C</text>
                    <text x="112" y="106" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="end">D</text>
                    <text x="228" y="106" fill="${c.yellow}" font-size="11" font-weight="bold">E</text>

                    <!-- Segment labels -->
                    <text x="136" y="72" fill="${c.green}" font-size="10" font-weight="bold" text-anchor="end">${ad}</text>
                    <text x="86" y="148" fill="${c.green}" font-size="10" font-weight="bold" text-anchor="end">${db}</text>
                    <text x="204" y="72" fill="${c.cyan}" font-size="10" font-weight="bold">${ae}</text>
                    <text x="254" y="148" fill="${c.cyan}" font-size="10" font-weight="bold">${ec}</text>
                </svg>`;
            },

            /**
             * 74. ACCOUNTING T-ACCOUNT (General Ledger)
             * Config: { title: 'SARS (Income Tax)', debit: [['Bank', 'R180 000']], credit: [['Balance b/d', 'R22 000']] }
             */
            accounting_t_account(cfg) {
                const c = this.getColors();
                const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
                const title = esc(cfg.title || cfg.account || 'General Ledger Account');
                const debit = Array.isArray(cfg.debit) ? cfg.debit : (Array.isArray(cfg.debits) ? cfg.debits : []);
                const credit = Array.isArray(cfg.credit) ? cfg.credit : (Array.isArray(cfg.credits) ? cfg.credits : []);
                const maxRows = Math.max(1, debit.length, credit.length);
                const width = 380;
                const startY = 58;
                const rowH = 19;
                const height = startY + maxRows * rowH + 14;

                let rowsSvg = '';
                for (let i = 0; i < maxRows; i++) {
                    const y = startY + i * rowH + 13;
                    if (debit[i]) {
                        const dLbl = esc(debit[i][0] || '');
                        const dAmt = esc(debit[i][1] || '');
                        rowsSvg += `<text x="12" y="${y}" fill="${c.text}" font-size="10">${dLbl}</text>`;
                        rowsSvg += `<text x="182" y="${y}" fill="${c.cyan}" font-size="10" font-weight="bold" text-anchor="end">${dAmt}</text>`;
                    }
                    if (credit[i]) {
                        const cLbl = esc(credit[i][0] || '');
                        const cAmt = esc(credit[i][1] || '');
                        rowsSvg += `<text x="198" y="${y}" fill="${c.text}" font-size="10">${cLbl}</text>`;
                        rowsSvg += `<text x="368" y="${y}" fill="${c.cyan}" font-size="10" font-weight="bold" text-anchor="end">${cAmt}</text>`;
                    }
                    if (i < maxRows - 1) {
                        const lineY = startY + (i + 1) * rowH;
                        rowsSvg += `<line x1="10" y1="${lineY}" x2="370" y2="${lineY}" stroke="${c.border}" stroke-width="0.6" opacity="0.45"/>`;
                    }
                }

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <rect x="4" y="4" width="${width - 8}" height="${height - 8}" rx="4" fill="none" stroke="${c.border}" stroke-width="1"/>
                    <text x="190" y="22" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${title}</text>
                    <text x="16" y="42" fill="${c.blue}" font-size="11" font-weight="bold">Dr</text>
                    <text x="364" y="42" fill="${c.blue}" font-size="11" font-weight="bold" text-anchor="end">Cr</text>
                    <line x1="10" y1="48" x2="370" y2="48" stroke="${c.text}" stroke-width="2"/>
                    <line x1="190" y1="48" x2="190" y2="${height - 10}" stroke="${c.text}" stroke-width="2"/>
                    ${rowsSvg}
                </svg>`;
            },

            /**
             * 75. ACCOUNTING SCHEDULE / FINANCIAL EXTRACT TABLE
             * Config: { title: 'Extract: Debtors Collection Schedule', headers: ['Item', 'May', 'June'], rows: [['Cash sales', 'R120 000', 'R135 000']] }
             */
            accounting_schedule(cfg) {
                const c = this.getColors();
                const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
                const title = esc(cfg.title || 'Financial Extract');
                const headers = Array.isArray(cfg.headers) && cfg.headers.length ? cfg.headers : ['Item', 'Amount'];
                const rows = Array.isArray(cfg.rows) ? cfg.rows : [];
                const width = 390;
                const padX = 12;
                const tableW = width - padX * 2;
                const headerY = 32;
                const rowH = 20;
                const nCols = headers.length;
                const firstColW = nCols === 2 ? tableW * 0.62 : nCols === 3 ? tableW * 0.48 : tableW * 0.36;
                const otherColW = (tableW - firstColW) / Math.max(1, nCols - 1);
                const height = headerY + rowH + rows.length * rowH + 14;

                const colX = (idx) => {
                    if (idx === 0) return Number(padX + 6).toFixed(2);
                    return Number(padX + firstColW + idx * otherColW - 6).toFixed(2);
                };

                let headerSvg = `<rect x="${padX}" y="${headerY}" width="${tableW}" height="${rowH}" fill="rgba(59, 130, 246, 0.16)" stroke="${c.border}" stroke-width="1"/>`;
                headers.forEach((h, idx) => {
                    const anchor = idx === 0 ? 'start' : 'end';
                    headerSvg += `<text x="${colX(idx)}" y="${headerY + 14}" fill="${c.blue}" font-size="10" font-weight="bold" text-anchor="${anchor}">${esc(h)}</text>`;
                });

                let bodySvg = '';
                rows.forEach((r, rIdx) => {
                    const yTop = headerY + rowH + rIdx * rowH;
                    const bg = rIdx % 2 === 1 ? 'rgba(148, 163, 184, 0.08)' : 'none';
                    bodySvg += `<rect x="${padX}" y="${yTop}" width="${tableW}" height="${rowH}" fill="${bg}" stroke="${c.border}" stroke-width="0.8"/>`;
                    for (let cIdx = 0; cIdx < nCols; cIdx++) {
                        const val = r[cIdx] !== undefined ? esc(r[cIdx]) : '';
                        const anchor = cIdx === 0 ? 'start' : 'end';
                        const colFill = cIdx === 0 ? c.text : c.cyan;
                        const fw = cIdx === 0 ? 'normal' : 'bold';
                        bodySvg += `<text x="${colX(cIdx)}" y="${yTop + 14}" fill="${colFill}" font-size="10" font-weight="${fw}" text-anchor="${anchor}">${val}</text>`;
                    }
                });

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <rect x="4" y="4" width="${width - 8}" height="${height - 8}" rx="4" fill="none" stroke="${c.border}" stroke-width="1"/>
                    <text x="${width / 2}" y="22" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                    ${headerSvg}
                    ${bodySvg}
                </svg>`;
            },

            /**
             * 76. NUMBER LINE INEQUALITY (Grade 10 Equations & Inequalities)
             * Config: { min: -6, max: 6, mode: 'ray'|'interval', a: -2, b: 4, a_closed: true, b_closed: false, dir: 'right'|'left', title: 'Number Line' }
             */
            number_line_inequality(cfg) {
                const c = this.getColors();
                const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
                const width = 360;
                const height = 120;
                const min = Number.isFinite(Number(cfg.min)) ? Number(cfg.min) : -6;
                const max = Number.isFinite(Number(cfg.max)) && Number(cfg.max) > min ? Number(cfg.max) : min + 12;
                const mode = cfg.mode === 'interval' ? 'interval' : 'ray';
                const a = Number.isFinite(Number(cfg.a)) ? Number(cfg.a) : 0;
                const b = Number.isFinite(Number(cfg.b)) ? Number(cfg.b) : a + 3;
                const aClosed = cfg.a_closed !== false;
                const bClosed = cfg.b_closed === true;
                const dir = cfg.dir === 'left' ? 'left' : 'right';
                const title = esc(cfg.title || 'Number Line Solution');

                const x1 = 28;
                const x2 = 332;
                const yLine = 68;
                const span = Math.max(1, max - min);
                const mapX = (v) => x1 + ((v - min) / span) * (x2 - x1);

                let ticksSvg = '';
                const step = span > 16 ? 2 : 1;
                for (let v = min; v <= max; v += step) {
                    const tx = mapX(v).toFixed(2);
                    ticksSvg += `<line x1="${tx}" y1="${yLine - 5}" x2="${tx}" y2="${yLine + 5}" stroke="${c.muted}" stroke-width="1.2"/>`;
                    ticksSvg += `<text x="${tx}" y="${yLine + 20}" fill="${c.muted}" font-size="10" text-anchor="middle">${v}</text>`;
                }

                let overlaySvg = '';
                const ax = Math.max(x1, Math.min(x2, mapX(a)));
                if (mode === 'interval') {
                    const bx = Math.max(x1, Math.min(x2, mapX(b)));
                    overlaySvg += `<line x1="${ax.toFixed(2)}" y1="${yLine}" x2="${bx.toFixed(2)}" y2="${yLine}" stroke="${c.blue}" stroke-width="4"/>`;
                    overlaySvg += `<circle cx="${ax.toFixed(2)}" cy="${yLine}" r="5.5" fill="${aClosed ? c.blue : c.bg}" stroke="${c.blue}" stroke-width="2.5"/>`;
                    overlaySvg += `<circle cx="${bx.toFixed(2)}" cy="${yLine}" r="5.5" fill="${bClosed ? c.blue : c.bg}" stroke="${c.blue}" stroke-width="2.5"/>`;
                } else {
                    const endX = dir === 'right' ? x2 - 6 : x1 + 6;
                    overlaySvg += `<line x1="${ax.toFixed(2)}" y1="${yLine}" x2="${endX}" y2="${yLine}" stroke="${c.blue}" stroke-width="4" marker-end="url(#dtech-arrow-blue)"/>`;
                    overlaySvg += `<circle cx="${ax.toFixed(2)}" cy="${yLine}" r="5.5" fill="${aClosed ? c.blue : c.bg}" stroke="${c.blue}" stroke-width="2.5"/>`;
                }

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <rect x="4" y="4" width="${width - 8}" height="${height - 8}" rx="4" fill="none" stroke="${c.border}" stroke-width="1"/>
                    <text x="${width / 2}" y="22" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                    <line x1="${x1 - 10}" y1="${yLine}" x2="${x2 + 10}" y2="${yLine}" stroke="${c.text}" stroke-width="1.5"/>
                    ${ticksSvg}
                    ${overlaySvg}
                </svg>`;
            },

            /**
             * 77. RIGHT-ANGLED TRIANGLE TRIGONOMETRY (Exact side & angle labels)
             * Config: { labels: ['A','B','C'], opp: '6', adj: '8', hyp: '10', angle_label: 'θ', angle_at: 'A', title: 'Right Triangle ABC' }
             */
            right_triangle_trig(cfg) {
                const c = this.getColors();
                const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
                const width = 340;
                const height = 210;
                const labels = Array.isArray(cfg.labels) && cfg.labels.length >= 3 ? cfg.labels : ['A', 'B', 'C'];
                const title = esc(cfg.title || `Right Triangle ${labels[0]}${labels[1]}${labels[2]}`);
                const angleLabel = esc(cfg.angle_label || '');
                const angleAt = cfg.angle_at === 'C' ? 'C' : 'A';
                const opp = cfg.opp !== undefined && cfg.opp !== null && cfg.opp !== '' ? esc(cfg.opp) : '';
                const adj = cfg.adj !== undefined && cfg.adj !== null && cfg.adj !== '' ? esc(cfg.adj) : '';
                const hyp = cfg.hyp !== undefined && cfg.hyp !== null && cfg.hyp !== '' ? esc(cfg.hyp) : '';

                const ax = 72, ay = 168;
                const bx = 252, by = 168;
                const cx = 252, cy = 48;

                let angleSvg = '';
                if (angleLabel) {
                    if (angleAt === 'C') {
                        angleSvg += `<path d="M 252 80 A 32 32 0 0 1 225 66" fill="none" stroke="${c.yellow}" stroke-width="2"/>`;
                        angleSvg += `<text x="225" y="88" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="end">${angleLabel}</text>`;
                    } else {
                        angleSvg += `<path d="M 106 168 A 34 34 0 0 0 100 149" fill="none" stroke="${c.yellow}" stroke-width="2"/>`;
                        angleSvg += `<text x="114" y="159" fill="${c.yellow}" font-size="11" font-weight="bold">${angleLabel}</text>`;
                    }
                }

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <rect x="4" y="4" width="${width - 8}" height="${height - 8}" rx="4" fill="none" stroke="${c.border}" stroke-width="1"/>
                    <text x="${width / 2}" y="22" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                    <polygon points="${ax},${ay} ${bx},${by} ${cx},${cy}" fill="rgba(59, 130, 246, 0.12)" stroke="${c.blue}" stroke-width="2.2"/>
                    <polyline points="${bx - 14},${by} ${bx - 14},${by - 14} ${bx},${by - 14}" fill="none" stroke="${c.cyan}" stroke-width="1.6"/>
                    ${angleSvg}
                    <text x="${ax - 14}" y="${ay + 4}" fill="${c.text}" font-size="12" font-weight="bold">${esc(labels[0])}</text>
                    <text x="${bx + 10}" y="${by + 4}" fill="${c.text}" font-size="12" font-weight="bold">${esc(labels[1])}</text>
                    <text x="${cx + 10}" y="${cy}" fill="${c.text}" font-size="12" font-weight="bold">${esc(labels[2])}</text>
                    ${adj ? `<text x="${(ax + bx) / 2}" y="${ay + 20}" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="middle">${adj}</text>` : ''}
                    ${opp ? `<text x="${bx + 12}" y="${(by + cy) / 2 + 4}" fill="${c.green}" font-size="11" font-weight="bold">${opp}</text>` : ''}
                    ${hyp ? `<text x="${(ax + cx) / 2 - 14}" y="${(ay + cy) / 2 - 8}" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="end">${hyp}</text>` : ''}
                </svg>`;
            },

            /**
             * 78. QUADRILATERAL ANGLES & SIDES (Euclidean Geometry)
             * Config: { shape: 'parallelogram'|'rhombus'|'rectangle'|'kite'|'trapezium', vertices: ['A','B','C','D'], angles: {A:'70°',B:'x'}, sides: {}, diagonals: false, title: '...' }
             */
            quadrilateral_angles(cfg) {
                const c = this.getColors();
                const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
                const width = 340;
                const height = 210;
                const shape = cfg.shape || 'parallelogram';
                const v = Array.isArray(cfg.vertices) && cfg.vertices.length >= 4 ? cfg.vertices : ['A', 'B', 'C', 'D'];
                const angles = cfg.angles || {};
                const sides = cfg.sides || {};
                const title = esc(cfg.title || `${shape.charAt(0).toUpperCase() + shape.slice(1)} ${v.join('')}`);

                const polys = {
                    rectangle: [[75, 56], [265, 56], [265, 164], [75, 164]],
                    parallelogram: [[100, 56], [275, 56], [240, 164], [65, 164]],
                    rhombus: [[112, 56], [256, 56], [228, 164], [84, 164]],
                    trapezium: [[112, 56], [228, 56], [274, 164], [66, 164]],
                    kite: [[170, 38], [244, 96], [170, 178], [96, 96]],
                };
                const pts = polys[shape] || polys.parallelogram;
                const ptStr = pts.map((p) => `${p[0]},${p[1]}`).join(' ');
                const cxMid = pts.reduce((s, p) => s + p[0], 0) / 4;
                const cyMid = pts.reduce((s, p) => s + p[1], 0) / 4;

                let diagSvg = '';
                if (cfg.diagonals) {
                    diagSvg += `<line x1="${pts[0][0]}" y1="${pts[0][1]}" x2="${pts[2][0]}" y2="${pts[2][1]}" stroke="${c.muted}" stroke-width="1.4" stroke-dasharray="5,4"/>`;
                    diagSvg += `<line x1="${pts[1][0]}" y1="${pts[1][1]}" x2="${pts[3][0]}" y2="${pts[3][1]}" stroke="${c.muted}" stroke-width="1.4" stroke-dasharray="5,4"/>`;
                }

                let labelsSvg = '';
                pts.forEach((p, idx) => {
                    const dx = p[0] - cxMid;
                    const dy = p[1] - cyMid;
                    const len = Math.hypot(dx, dy) || 1;
                    const vx = p[0] + (dx / len) * 18;
                    const vy = p[1] + (dy / len) * 16 + 4;
                    labelsSvg += `<text x="${vx.toFixed(1)}" y="${vy.toFixed(1)}" fill="${c.text}" font-size="12" font-weight="bold" text-anchor="middle">${esc(v[idx])}</text>`;
                    const aKey = v[idx];
                    const aVal = angles[aKey] !== undefined ? angles[aKey] : angles[String(idx)];
                    if (aVal) {
                        const ax = p[0] - (dx / len) * 24;
                        const ay = p[1] - (dy / len) * 20 + 4;
                        labelsSvg += `<text x="${ax.toFixed(1)}" y="${ay.toFixed(1)}" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="middle">${esc(aVal)}</text>`;
                    }
                });

                const edgePairs = [[0, 1], [1, 2], [2, 3], [3, 0]];
                edgePairs.forEach(([i, j]) => {
                    const key = `${v[i]}${v[j]}`;
                    const sVal = sides[key];
                    if (sVal) {
                        const mx = (pts[i][0] + pts[j][0]) / 2;
                        const my = (pts[i][1] + pts[j][1]) / 2;
                        const ox = (mx - cxMid) * 0.25;
                        const oy = (my - cyMid) * 0.25 + 4;
                        labelsSvg += `<text x="${(mx + ox).toFixed(1)}" y="${(my + oy).toFixed(1)}" fill="${c.cyan}" font-size="10" font-weight="bold" text-anchor="middle">${esc(sVal)}</text>`;
                    }
                });

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <rect x="4" y="4" width="${width - 8}" height="${height - 8}" rx="4" fill="none" stroke="${c.border}" stroke-width="1"/>
                    <text x="${width / 2}" y="22" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                    <polygon points="${ptStr}" fill="rgba(16, 185, 129, 0.12)" stroke="${c.green}" stroke-width="2.2"/>
                    ${diagSvg}
                    ${labelsSvg}
                </svg>`;
            },

            /**
             * 79. 3D SOLID MEASUREMENT (Cylinder, Cone, Pyramid, Sphere, Hemisphere, Prism)
             * Config: { solid: 'cylinder'|'cone'|'pyramid'|'sphere'|'hemisphere'|'prism', r: '5 cm', h: '12 cm', l: '13 cm', w: '', title: '...' }
             */
            solid_3d_measurement(cfg) {
                const c = this.getColors();
                const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
                const width = 340;
                const height = 210;
                const solid = cfg.solid || 'cylinder';
                const r = cfg.r ? esc(cfg.r) : '';
                const h = cfg.h ? esc(cfg.h) : '';
                const l = cfg.l ? esc(cfg.l) : '';
                const w = cfg.w ? esc(cfg.w) : '';
                const title = esc(cfg.title || `${solid.charAt(0).toUpperCase() + solid.slice(1)}`);

                let bodySvg = '';
                if (solid === 'cylinder') {
                    bodySvg = `
                    <ellipse cx="170" cy="60" rx="58" ry="16" fill="rgba(59, 130, 246, 0.15)" stroke="${c.blue}" stroke-width="2"/>
                    <line x1="112" y1="60" x2="112" y2="155" stroke="${c.blue}" stroke-width="2"/>
                    <line x1="228" y1="60" x2="228" y2="155" stroke="${c.blue}" stroke-width="2"/>
                    <path d="M 112 155 A 58 16 0 0 0 228 155" fill="none" stroke="${c.blue}" stroke-width="2"/>
                    <path d="M 112 155 A 58 16 0 0 1 228 155" fill="none" stroke="${c.blue}" stroke-width="1.5" stroke-dasharray="4,4"/>
                    <line x1="170" y1="60" x2="228" y2="60" stroke="${c.yellow}" stroke-width="1.8"/>
                    ${r ? `<text x="199" y="54" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="middle">${r}</text>` : ''}
                    ${h ? `<text x="242" y="112" fill="${c.cyan}" font-size="11" font-weight="bold">${h}</text>` : ''}`;
                } else if (solid === 'cone') {
                    bodySvg = `
                    <path d="M 112 158 L 170 46 L 228 158" fill="rgba(59, 130, 246, 0.12)" stroke="${c.blue}" stroke-width="2"/>
                    <path d="M 112 158 A 58 16 0 0 0 228 158" fill="none" stroke="${c.blue}" stroke-width="2"/>
                    <path d="M 112 158 A 58 16 0 0 1 228 158" fill="none" stroke="${c.blue}" stroke-width="1.5" stroke-dasharray="4,4"/>
                    <line x1="170" y1="46" x2="170" y2="158" stroke="${c.cyan}" stroke-width="1.5" stroke-dasharray="4,3"/>
                    <line x1="170" y1="158" x2="228" y2="158" stroke="${c.yellow}" stroke-width="1.8"/>
                    ${r ? `<text x="199" y="182" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="middle">${r}</text>` : ''}
                    ${h ? `<text x="162" y="114" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="end">${h}</text>` : ''}
                    ${l ? `<text x="212" y="96" fill="${c.green}" font-size="11" font-weight="bold">${l}</text>` : ''}`;
                } else if (solid === 'pyramid') {
                    bodySvg = `
                    <polygon points="105,162 205,162 238,132 138,132" fill="rgba(16, 185, 129, 0.1)" stroke="${c.green}" stroke-width="1.5"/>
                    <line x1="171" y1="44" x2="105" y2="162" stroke="${c.green}" stroke-width="2"/>
                    <line x1="171" y1="44" x2="205" y2="162" stroke="${c.green}" stroke-width="2"/>
                    <line x1="171" y1="44" x2="238" y2="132" stroke="${c.green}" stroke-width="2"/>
                    <line x1="171" y1="44" x2="138" y2="132" stroke="${c.green}" stroke-width="1.4" stroke-dasharray="4,4"/>
                    <line x1="171" y1="44" x2="171" y2="147" stroke="${c.cyan}" stroke-width="1.5" stroke-dasharray="4,3"/>
                    ${w ? `<text x="155" y="180" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="middle">${w}</text>` : ''}
                    ${h ? `<text x="163" y="106" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="end">${h}</text>` : ''}
                    ${l ? `<text x="220" y="92" fill="${c.green}" font-size="11" font-weight="bold">${l}</text>` : ''}`;
                } else if (solid === 'sphere') {
                    bodySvg = `
                    <circle cx="170" cy="112" r="62" fill="rgba(59, 130, 246, 0.14)" stroke="${c.blue}" stroke-width="2"/>
                    <ellipse cx="170" cy="112" rx="62" ry="18" fill="none" stroke="${c.blue}" stroke-width="1.4" stroke-dasharray="4,4"/>
                    <line x1="170" y1="112" x2="232" y2="112" stroke="${c.yellow}" stroke-width="2"/>
                    <circle cx="170" cy="112" r="3" fill="${c.yellow}"/>
                    ${r ? `<text x="201" y="105" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="middle">${r}</text>` : ''}`;
                } else if (solid === 'hemisphere') {
                    bodySvg = `
                    <path d="M 105 130 A 65 65 0 0 1 235 130" fill="rgba(59, 130, 246, 0.14)" stroke="${c.blue}" stroke-width="2"/>
                    <ellipse cx="170" cy="130" rx="65" ry="18" fill="rgba(59, 130, 246, 0.08)" stroke="${c.blue}" stroke-width="2"/>
                    <line x1="170" y1="130" x2="235" y2="130" stroke="${c.yellow}" stroke-width="2"/>
                    ${r ? `<text x="202" y="123" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="middle">${r}</text>` : ''}`;
                } else {
                    bodySvg = `
                    <polygon points="95,85 215,85 215,165 95,165" fill="rgba(59, 130, 246, 0.14)" stroke="${c.blue}" stroke-width="2"/>
                    <polyline points="95,85 135,55 255,55 215,85" fill="none" stroke="${c.blue}" stroke-width="2"/>
                    <polyline points="255,55 255,135 215,165" fill="none" stroke="${c.blue}" stroke-width="2"/>
                    ${l ? `<text x="155" y="182" fill="${c.yellow}" font-size="11" font-weight="bold" text-anchor="middle">${l}</text>` : ''}
                    ${w ? `<text x="242" y="158" fill="${c.green}" font-size="11" font-weight="bold">${w}</text>` : ''}
                    ${h ? `<text x="84" y="128" fill="${c.cyan}" font-size="11" font-weight="bold" text-anchor="end">${h}</text>` : ''}`;
                }

                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <rect x="4" y="4" width="${width - 8}" height="${height - 8}" rx="4" fill="none" stroke="${c.border}" stroke-width="1"/>
                    <text x="${width / 2}" y="22" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                    ${bodySvg}
                </svg>`;
            },

            transverse_wave(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 210;
                const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
                const mode = cfg.mode === 'longitudinal' ? 'longitudinal' : 'transverse';
                const title = esc(cfg.title || (mode === 'longitudinal' ? 'Longitudinal Wave' : 'Transverse Wave'));
                const ampLabel = cfg.amp_label ? esc(cfg.amp_label) : 'A';
                const lamLabel = cfg.lambda_label ? esc(cfg.lambda_label) : 'λ';
                const totalLabel = cfg.total_label ? esc(cfg.total_label) : '';

                if (mode === 'longitudinal') {
                    const cycles = Math.max(2, Math.min(5, Number(cfg.cycles) || 3));
                    const x0 = 36;
                    const x1 = 324;
                    const span = x1 - x0;
                    const lamPx = span / cycles;
                    let bars = '';
                    const totalBars = 52;
                    for (let i = 0; i <= totalBars; i++) {
                        const frac = i / totalBars;
                        const phase = frac * cycles * 2 * Math.PI;
                        const density = 0.5 + 0.5 * Math.cos(phase);
                        const bx = x0 + frac * span + 2.5 * Math.sin(phase);
                        const op = (0.28 + 0.68 * density).toFixed(2);
                        const sw = (1.1 + 1.4 * density).toFixed(2);
                        bars += `<line x1="${bx.toFixed(1)}" y1="74" x2="${bx.toFixed(1)}" y2="146" stroke="${c.blue}" stroke-width="${sw}" stroke-opacity="${op}"/>`;
                    }
                    const c1 = x0;
                    const r1 = x0 + lamPx * 0.5;
                    const c2 = x0 + lamPx;
                    return `
                    <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                        ${this.getDefs()}
                        <rect x="4" y="4" width="${width - 8}" height="${height - 8}" rx="4" fill="none" stroke="${c.border}" stroke-width="1"/>
                        <text x="${width / 2}" y="22" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                        ${bars}
                        <text x="${c1.toFixed(1)}" y="64" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">Compression</text>
                        <text x="${r1.toFixed(1)}" y="64" fill="${c.muted}" font-size="10" text-anchor="middle">Rarefaction</text>
                        <line x1="${c1.toFixed(1)}" y1="162" x2="${c2.toFixed(1)}" y2="162" stroke="${c.green}" stroke-width="1.8"/>
                        <line x1="${c1.toFixed(1)}" y1="156" x2="${c1.toFixed(1)}" y2="168" stroke="${c.green}" stroke-width="1.5"/>
                        <line x1="${c2.toFixed(1)}" y1="156" x2="${c2.toFixed(1)}" y2="168" stroke="${c.green}" stroke-width="1.5"/>
                        <text x="${((c1 + c2) / 2).toFixed(1)}" y="178" fill="${c.green}" font-size="11" font-weight="bold" text-anchor="middle">${lamLabel}</text>
                        ${totalLabel ? `<text x="${width / 2}" y="196" fill="${c.cyan}" font-size="10" font-weight="bold" text-anchor="middle">${totalLabel}</text>` : ''}
                    </svg>`;
                }

                const cycles = Math.max(1.5, Math.min(4.5, Number(cfg.cycles) || 2.5));
                const x0 = 42;
                const x1 = 330;
                const span = x1 - x0;
                const yMid = 110;
                const ampPx = 44;
                const steps = 120;
                let pts = [];
                for (let i = 0; i <= steps; i++) {
                    const f = i / steps;
                    const x = x0 + f * span;
                    const y = yMid - ampPx * Math.sin(f * cycles * 2 * Math.PI);
                    pts.push(`${x.toFixed(1)},${y.toFixed(1)}`);
                }
                const lamPx = span / cycles;
                const crest1X = x0 + lamPx * 0.25;
                const crest2X = x0 + lamPx * 1.25;
                const showLam = crest2X <= x1 + 2;
                const lamEndX = showLam ? crest2X : x0 + lamPx;
                const lamStartX = showLam ? crest1X : x0;
                const lamY = showLam ? 54 : 166;
                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <rect x="4" y="4" width="${width - 8}" height="${height - 8}" rx="4" fill="none" stroke="${c.border}" stroke-width="1"/>
                    <text x="${width / 2}" y="22" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                    <line x1="${x0 - 8}" y1="${yMid}" x2="${x1 + 8}" y2="${yMid}" stroke="${c.muted}" stroke-width="1.2" stroke-dasharray="4,3"/>
                    <polyline points="${pts.join(' ')}" fill="none" stroke="${c.blue}" stroke-width="2.4"/>
                    <line x1="${crest1X.toFixed(1)}" y1="${yMid}" x2="${crest1X.toFixed(1)}" y2="${yMid - ampPx}" stroke="${c.yellow}" stroke-width="1.8"/>
                    <text x="${(crest1X + 6).toFixed(1)}" y="${yMid - ampPx / 2 + 4}" fill="${c.yellow}" font-size="11" font-weight="bold">${ampLabel}</text>
                    <line x1="${lamStartX.toFixed(1)}" y1="${lamY}" x2="${lamEndX.toFixed(1)}" y2="${lamY}" stroke="${c.green}" stroke-width="1.8"/>
                    <line x1="${lamStartX.toFixed(1)}" y1="${lamY - 5}" x2="${lamStartX.toFixed(1)}" y2="${lamY + 5}" stroke="${c.green}" stroke-width="1.5"/>
                    <line x1="${lamEndX.toFixed(1)}" y1="${lamY - 5}" x2="${lamEndX.toFixed(1)}" y2="${lamY + 5}" stroke="${c.green}" stroke-width="1.5"/>
                    <text x="${((lamStartX + lamEndX) / 2).toFixed(1)}" y="${lamY - 7}" fill="${c.green}" font-size="11" font-weight="bold" text-anchor="middle">${lamLabel}</text>
                    ${totalLabel ? `<text x="${width / 2}" y="192" fill="${c.cyan}" font-size="10" font-weight="bold" text-anchor="middle">${totalLabel}</text>` : ''}
                </svg>`;
            },

            motion_graph_1d(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 220;
                const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
                const kind = cfg.kind === 'xt' ? 'xt' : 'vt';
                const title = esc(cfg.title || (kind === 'xt' ? 'Position vs Time Graph' : 'Velocity vs Time Graph'));
                const yLabel = esc(cfg.y_label || (kind === 'xt' ? 'x (m)' : 'v (m/s)'));
                const rawPts = Array.isArray(cfg.points) && cfg.points.length >= 2 ? cfg.points : [[0, 0], [4, 12], [8, 12]];
                const xs = rawPts.map(p => Number(p[0]) || 0);
                const ys = rawPts.map(p => Number(p[1]) || 0);
                const tMin = Math.min(0, ...xs);
                const tMax = Math.max(1, ...xs);
                let yMin = Math.min(0, ...ys);
                let yMax = Math.max(1, ...ys);
                if (yMax === yMin) yMax = yMin + 1;
                const padL = 54, padR = 24, padT = 38, padB = 36;
                const pw = width - padL - padR;
                const ph = height - padT - padB;
                const mapX = (t) => padL + ((t - tMin) / (tMax - tMin)) * pw;
                const mapY = (y) => padT + (1 - (y - yMin) / (yMax - yMin)) * ph;
                const zeroY = mapY(0);
                const polyPts = rawPts.map(p => `${mapX(Number(p[0]) || 0).toFixed(1)},${mapY(Number(p[1]) || 0).toFixed(1)}`).join(' ');
                let guides = '';
                let dots = '';
                const seenX = new Set();
                const seenY = new Set();
                rawPts.forEach(([t, y]) => {
                    const px = mapX(t);
                    const py = mapY(y);
                    guides += `<line x1="${px.toFixed(1)}" y1="${py.toFixed(1)}" x2="${px.toFixed(1)}" y2="${zeroY.toFixed(1)}" stroke="${c.muted}" stroke-width="1" stroke-dasharray="3,3" stroke-opacity="0.55"/>`;
                    guides += `<line x1="${padL}" y1="${py.toFixed(1)}" x2="${px.toFixed(1)}" y2="${py.toFixed(1)}" stroke="${c.muted}" stroke-width="1" stroke-dasharray="3,3" stroke-opacity="0.55"/>`;
                    dots += `<circle cx="${px.toFixed(1)}" cy="${py.toFixed(1)}" r="3.2" fill="${c.yellow}"/>`;
                    const tKey = String(t);
                    if (!seenX.has(tKey) && t !== 0) {
                        seenX.add(tKey);
                        guides += `<text x="${px.toFixed(1)}" y="${(zeroY + 14).toFixed(1)}" fill="${c.text}" font-size="9.5" text-anchor="middle">${t}</text>`;
                    }
                    const yKey = String(y);
                    if (!seenY.has(yKey) && y !== 0) {
                        seenY.add(yKey);
                        guides += `<text x="${padL - 6}" y="${(py + 3).toFixed(1)}" fill="${c.text}" font-size="9.5" text-anchor="end">${y}</text>`;
                    }
                });
                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <rect x="4" y="4" width="${width - 8}" height="${height - 8}" rx="4" fill="none" stroke="${c.border}" stroke-width="1"/>
                    <text x="${width / 2}" y="20" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                    ${guides}
                    <line x1="${padL}" y1="${padT - 6}" x2="${padL}" y2="${height - padB + 4}" stroke="${c.text}" stroke-width="1.6"/>
                    <line x1="${padL - 4}" y1="${zeroY.toFixed(1)}" x2="${width - padR + 6}" y2="${zeroY.toFixed(1)}" stroke="${c.text}" stroke-width="1.6"/>
                    <polyline points="${polyPts}" fill="none" stroke="${c.blue}" stroke-width="2.4"/>
                    ${dots}
                    <text x="${padL - 6}" y="${padT - 10}" fill="${c.cyan}" font-size="10" font-weight="bold" text-anchor="end">${yLabel}</text>
                    <text x="${width - padR + 4}" y="${(zeroY + 14).toFixed(1)}" fill="${c.cyan}" font-size="10" font-weight="bold" text-anchor="end">t (s)</text>
                    <text x="${padL - 6}" y="${(zeroY + 12).toFixed(1)}" fill="${c.muted}" font-size="9" text-anchor="end">0</text>
                </svg>`;
            },

            heating_cooling_curve(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 220;
                const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
                const isCooling = cfg.mode === 'cooling';
                const title = esc(cfg.title || (isCooling ? 'Cooling Curve' : 'Heating Curve'));
                const tm = Number.isFinite(Number(cfg.tm)) ? Number(cfg.tm) : 0;
                const tb = Number.isFinite(Number(cfg.tb)) ? Number(cfg.tb) : 100;
                const tStart = Number.isFinite(Number(cfg.t_start)) ? Number(cfg.t_start) : (isCooling ? tb + 25 : tm - 20);
                const tEnd = Number.isFinite(Number(cfg.t_end)) ? Number(cfg.t_end) : (isCooling ? tm - 20 : tb + 25);
                const lo = Math.min(tStart, tEnd, tm) - 10;
                const hi = Math.max(tStart, tEnd, tb) + 10;
                const mapY = (temp) => 176 - ((temp - lo) / (hi - lo || 1)) * 130;
                const yStart = mapY(tStart);
                const yTm = mapY(tm);
                const yTb = mapY(tb);
                const yEnd = mapY(tEnd);
                const pts = isCooling
                    ? [[55, yStart], [105, yTb], [175, yTb], [225, yTm], [285, yTm], [330, yEnd]]
                    : [[55, yStart], [105, yTm], [175, yTm], [225, yTb], [285, yTb], [330, yEnd]];
                const polyPts = pts.map(([x, y]) => `${x},${y.toFixed(1)}`).join(' ');
                const labels = ['A', 'B', 'C', 'D', 'E', 'F'];
                let dots = '';
                pts.forEach(([x, y], i) => {
                    dots += `<circle cx="${x}" cy="${y.toFixed(1)}" r="3.2" fill="${c.yellow}"/>`;
                    dots += `<text x="${x}" y="${(y - 8).toFixed(1)}" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="middle">${labels[i]}</text>`;
                });
                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <rect x="4" y="4" width="${width - 8}" height="${height - 8}" rx="4" fill="none" stroke="${c.border}" stroke-width="1"/>
                    <text x="${width / 2}" y="20" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                    <line x1="55" y1="36" x2="55" y2="184" stroke="${c.text}" stroke-width="1.6"/>
                    <line x1="50" y1="184" x2="338" y2="184" stroke="${c.text}" stroke-width="1.6"/>
                    <line x1="55" y1="${yTm.toFixed(1)}" x2="285" y2="${yTm.toFixed(1)}" stroke="${c.muted}" stroke-width="1" stroke-dasharray="3,3"/>
                    <line x1="55" y1="${yTb.toFixed(1)}" x2="285" y2="${yTb.toFixed(1)}" stroke="${c.muted}" stroke-width="1" stroke-dasharray="3,3"/>
                    <text x="48" y="${(yTm + 3).toFixed(1)}" fill="${c.cyan}" font-size="9.5" text-anchor="end">${tm}°C</text>
                    <text x="48" y="${(yTb + 3).toFixed(1)}" fill="${c.cyan}" font-size="9.5" text-anchor="end">${tb}°C</text>
                    <polyline points="${polyPts}" fill="none" stroke="${c.blue}" stroke-width="2.4"/>
                    ${dots}
                    <text x="48" y="34" fill="${c.cyan}" font-size="9.5" font-weight="bold" text-anchor="end">T (°C)</text>
                    <text x="336" y="200" fill="${c.cyan}" font-size="9.5" font-weight="bold" text-anchor="end">Time (min)</text>
                </svg>`;
            },

            bohr_atom(cfg) {
                const c = this.getColors();
                const width = 260;
                const height = 220;
                const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
                const z = Math.max(1, Math.min(20, parseInt(cfg.z, 10) || 6));
                const massNum = parseInt(cfg.mass_number, 10) || (z * 2);
                const neutrons = Math.max(0, massNum - z);
                const sym = esc(cfg.symbol || 'X');
                const title = esc(cfg.title || `Bohr Model: ${sym} (Z = ${z})`);
                const caps = [2, 8, 8, 2];
                let rem = z;
                const shells = [];
                for (const cap of caps) {
                    if (rem <= 0) break;
                    const take = Math.min(rem, cap);
                    shells.push(take);
                    rem -= take;
                }
                const cx = 130, cy = 118;
                const radii = [36, 54, 72, 90];
                let rings = '';
                shells.forEach((count, sIdx) => {
                    const r = radii[sIdx];
                    rings += `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${c.muted}" stroke-width="1.2" stroke-dasharray="3,2"/>`;
                    for (let i = 0; i < count; i++) {
                        const ang = (2 * Math.PI * i) / count - Math.PI / 2;
                        const ex = cx + r * Math.cos(ang);
                        const ey = cy + r * Math.sin(ang);
                        rings += `<circle cx="${ex.toFixed(1)}" cy="${ey.toFixed(1)}" r="3.4" fill="${c.cyan}"/>`;
                    }
                });
                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <rect x="4" y="4" width="${width - 8}" height="${height - 8}" rx="4" fill="none" stroke="${c.border}" stroke-width="1"/>
                    <text x="${width / 2}" y="19" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                    ${rings}
                    <circle cx="${cx}" cy="${cy}" r="21" fill="rgba(59, 130, 246, 0.2)" stroke="${c.blue}" stroke-width="1.8"/>
                    <text x="${cx}" y="${cy - 2}" fill="${c.yellow}" font-size="9" font-weight="bold" text-anchor="middle">${z}p+</text>
                    <text x="${cx}" y="${cy + 9}" fill="${c.text}" font-size="9" text-anchor="middle">${neutrons}n0</text>
                </svg>`;
            },

            cell_organelle_diagram(cfg) {
                const c = this.getColors();
                const width = 340;
                const height = 220;
                const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
                const isPlant = cfg.kind === 'plant';
                const letterOnly = cfg.letter_only === true;
                const title = esc(cfg.blind ? (cfg.title || 'Cell Diagram') : (cfg.title || (isPlant ? 'Plant Cell Diagram' : 'Animal Cell Diagram')));
                const scaleLabel = cfg.scale_label ? esc(cfg.scale_label) : '';
                let body = '';
                if (isPlant) {
                    body = `
                    <rect x="70" y="40" width="180" height="140" rx="14" fill="rgba(16, 185, 129, 0.08)" stroke="${c.green}" stroke-width="3"/>
                    <rect x="78" y="48" width="164" height="124" rx="10" fill="none" stroke="${c.cyan}" stroke-width="1.4" stroke-dasharray="4,2"/>
                    <rect x="135" y="75" width="90" height="75" rx="12" fill="rgba(56, 189, 248, 0.14)" stroke="${c.cyan}" stroke-width="1.6"/>
                    <circle cx="108" cy="92" r="18" fill="rgba(59, 130, 246, 0.22)" stroke="${c.blue}" stroke-width="1.8"/>
                    <ellipse cx="105" cy="144" rx="12" ry="7" fill="rgba(245, 158, 11, 0.2)" stroke="${c.yellow}" stroke-width="1.5"/>
                    <ellipse cx="195" cy="59" rx="11" ry="6" fill="rgba(16, 185, 129, 0.3)" stroke="${c.green}" stroke-width="1.5"/>
                    <line x1="108" y1="92" x2="36" y2="78" stroke="${c.text}" stroke-width="1"/>
                    <text x="32" y="81" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="end">A</text>
                    <line x1="105" y1="144" x2="36" y2="148" stroke="${c.text}" stroke-width="1"/>
                    <text x="32" y="151" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="end">B</text>
                    <line x1="180" y1="112" x2="275" y2="112" stroke="${c.text}" stroke-width="1"/>
                    <text x="280" y="115" fill="${c.yellow}" font-size="10" font-weight="bold">${letterOnly ? 'C' : 'C (Vacuole)'}</text>
                    <line x1="206" y1="59" x2="275" y2="59" stroke="${c.text}" stroke-width="1"/>
                    <text x="280" y="62" fill="${c.yellow}" font-size="10" font-weight="bold">${letterOnly ? 'D' : 'D (Chloroplast)'}</text>
                    <line x1="250" y1="156" x2="275" y2="156" stroke="${c.text}" stroke-width="1"/>
                    <text x="280" y="159" fill="${c.yellow}" font-size="10" font-weight="bold">${letterOnly ? 'E' : 'E (Cell wall)'}</text>`;
                } else {
                    body = `
                    <ellipse cx="165" cy="112" rx="90" ry="66" fill="rgba(59, 130, 246, 0.08)" stroke="${c.cyan}" stroke-width="2.2"/>
                    <circle cx="155" cy="108" r="22" fill="rgba(59, 130, 246, 0.24)" stroke="${c.blue}" stroke-width="1.8"/>
                    <ellipse cx="210" cy="86" rx="13" ry="7" fill="rgba(245, 158, 11, 0.2)" stroke="${c.yellow}" stroke-width="1.5"/>
                    <ellipse cx="112" cy="136" rx="12" ry="7" fill="rgba(245, 158, 11, 0.2)" stroke="${c.yellow}" stroke-width="1.5"/>
                    <line x1="155" y1="108" x2="54" y2="82" stroke="${c.text}" stroke-width="1"/>
                    <text x="50" y="85" fill="${c.yellow}" font-size="10" font-weight="bold" text-anchor="end">${letterOnly ? 'A' : 'A (Nucleus)'}</text>
                    <line x1="210" y1="86" x2="275" y2="74" stroke="${c.text}" stroke-width="1"/>
                    <text x="280" y="77" fill="${c.yellow}" font-size="10" font-weight="bold">${letterOnly ? 'B' : 'B (Mitochondrion)'}</text>
                    <line x1="250" y1="126" x2="275" y2="136" stroke="${c.text}" stroke-width="1"/>
                    <text x="280" y="139" fill="${c.yellow}" font-size="10" font-weight="bold">${letterOnly ? 'C' : 'C (Membrane)'}</text>`;
                }
                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <rect x="4" y="4" width="${width - 8}" height="${height - 8}" rx="4" fill="none" stroke="${c.border}" stroke-width="1"/>
                    <text x="${width / 2}" y="20" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                    ${body}
                    ${scaleLabel ? `<line x1="120" y1="196" x2="200" y2="196" stroke="${c.green}" stroke-width="2"/><text x="160" y="210" fill="${c.green}" font-size="9.5" font-weight="bold" text-anchor="middle">${scaleLabel}</text>` : ''}
                </svg>`;
            },

            heart_circulation_diagram(cfg) {
                const c = this.getColors();
                const width = 360;
                const height = 220;
                const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
                const title = esc(cfg.title || 'Mammalian Double Circulation');
                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <rect x="4" y="4" width="${width - 8}" height="${height - 8}" rx="4" fill="none" stroke="${c.border}" stroke-width="1"/>
                    <text x="${width / 2}" y="20" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                    <rect x="130" y="28" width="100" height="24" rx="6" fill="rgba(56, 189, 248, 0.15)" stroke="${c.cyan}" stroke-width="1.5"/>
                    <text x="180" y="44" fill="${c.text}" font-size="10" font-weight="bold" text-anchor="middle">Lungs</text>
                    <rect x="120" y="178" width="120" height="26" rx="6" fill="rgba(245, 158, 11, 0.15)" stroke="${c.yellow}" stroke-width="1.5"/>
                    <text x="180" y="195" fill="${c.text}" font-size="10" font-weight="bold" text-anchor="middle">Body Tissues</text>
                    <rect x="135" y="76" width="44" height="36" fill="rgba(59, 130, 246, 0.18)" stroke="${c.blue}" stroke-width="1.6"/>
                    <text x="157" y="98" fill="${c.text}" font-size="10" font-weight="bold" text-anchor="middle">RA</text>
                    <rect x="135" y="112" width="44" height="42" fill="rgba(59, 130, 246, 0.28)" stroke="${c.blue}" stroke-width="1.6"/>
                    <text x="157" y="137" fill="${c.text}" font-size="10" font-weight="bold" text-anchor="middle">RV</text>
                    <rect x="181" y="76" width="44" height="36" fill="rgba(239, 68, 68, 0.18)" stroke="${c.red || '#ef4444'}" stroke-width="1.6"/>
                    <text x="203" y="98" fill="${c.text}" font-size="10" font-weight="bold" text-anchor="middle">LA</text>
                    <rect x="181" y="112" width="44" height="42" fill="rgba(239, 68, 68, 0.28)" stroke="${c.red || '#ef4444'}" stroke-width="1.6"/>
                    <text x="203" y="137" fill="${c.text}" font-size="10" font-weight="bold" text-anchor="middle">LV</text>
                    <polyline points="135,133 88,133 88,40 130,40" fill="none" stroke="${c.blue}" stroke-width="2"/>
                    <text x="82" y="90" fill="${c.cyan}" font-size="9" text-anchor="end">Pulm. Artery</text>
                    <polyline points="230,40 272,40 272,94 225,94" fill="none" stroke="${c.red || '#ef4444'}" stroke-width="2"/>
                    <text x="278" y="68" fill="${c.yellow}" font-size="9">Pulm. Vein</text>
                    <polyline points="225,133 272,133 272,191 240,191" fill="none" stroke="${c.red || '#ef4444'}" stroke-width="2"/>
                    <text x="278" y="164" fill="${c.yellow}" font-size="9">Aorta</text>
                    <polyline points="120,191 88,191 88,94 135,94" fill="none" stroke="${c.blue}" stroke-width="2"/>
                    <text x="82" y="164" fill="${c.cyan}" font-size="9" text-anchor="end">Vena Cava</text>
                </svg>`;
            },

            ecological_pyramid(cfg) {
                const c = this.getColors();
                const width = 350;
                const height = 220;
                const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
                const title = esc(cfg.title || 'Ecological Energy Pyramid');
                const unit = esc(cfg.unit || 'kJ');
                const levels = Array.isArray(cfg.levels) && cfg.levels.length >= 3
                    ? cfg.levels
                    : [
                        { label: 'Producers', value: '10000' },
                        { label: 'Primary Consumers', value: '1000' },
                        { label: 'Secondary Consumers', value: '100' },
                        { label: 'Tertiary Consumers', value: '10' },
                    ];
                const n = levels.length;
                const colors = [c.green, c.cyan, c.yellow, c.blue];
                let tiers = '';
                const topY = 38;
                const tierH = 38;
                levels.forEach((lv, i) => {
                    // i=0 is bottom (widest)
                    const row = (n - 1) - i;
                    const y = topY + row * tierH;
                    const w = 260 - i * 48;
                    const x = (width - w) / 2;
                    const col = colors[i % colors.length];
                    tiers += `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${tierH - 4}" rx="4" fill="rgba(59, 130, 246, 0.14)" stroke="${col}" stroke-width="1.8"/>`;
                    tiers += `<text x="${width / 2}" y="${(y + 16).toFixed(1)}" fill="${c.text}" font-size="9.5" font-weight="bold" text-anchor="middle">${esc(lv.label)}</text>`;
                    tiers += `<text x="${width / 2}" y="${(y + 29).toFixed(1)}" fill="${col}" font-size="9.5" font-weight="bold" text-anchor="middle">${esc(lv.value)} ${unit}</text>`;
                });
                return `
                <svg viewBox="0 0 ${width} ${height}" xmlns="http://www.w3.org/2000/svg" class="dtech-svg">
                    ${this.getDefs()}
                    <rect x="4" y="4" width="${width - 8}" height="${height - 8}" rx="4" fill="none" stroke="${c.border}" stroke-width="1"/>
                    <text x="${width / 2}" y="20" fill="${c.text}" font-size="11" font-weight="bold" text-anchor="middle">${title}</text>
                    ${tiers}
                </svg>`;
            }


        }
    };

    // Attach to global window and module exports
    if (typeof window !== 'undefined') {
        window.DTechDiagrams = DTechDiagrams;
    }
    if (typeof module !== 'undefined' && module.exports) {
        module.exports = DTechDiagrams;
    }
    if (typeof global !== 'undefined') {
        global.DTechDiagrams = DTechDiagrams;
    }
})(typeof window !== 'undefined' ? window : (typeof global !== 'undefined' ? global : this));
