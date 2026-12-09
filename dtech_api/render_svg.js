/**
 * Batch CLI & persistent daemon bridge for dtech_diagrams.js.
 *
 * Modes:
 *   1. One-shot (default): reads one JSON array from stdin to EOF and writes JSON to stdout.
 *   2. Persistent (--server): reads newline-delimited JSON arrays from stdin and writes
 *      compact newline-delimited JSON arrays to stdout using the warm VM context.
 */
'use strict';

const fs = require('fs');
const path = require('path');
const readline = require('readline');
const vm = require('vm');

const diagramsPath = path.join(__dirname, 'dtech_diagrams.js');
const code = fs.readFileSync(diagramsPath, 'utf8');
const safeConsole = {
    log: (...args) => process.stderr.write(args.map(String).join(' ') + '\n'),
    warn: (...args) => process.stderr.write(args.map(String).join(' ') + '\n'),
    error: (...args) => process.stderr.write(args.map(String).join(' ') + '\n'),
};
const sandbox = { window: {}, console: safeConsole };
vm.createContext(sandbox);
vm.runInContext(code, sandbox);

const DTechDiagrams = sandbox.window.DTechDiagrams || sandbox.DTechDiagrams;
if (!DTechDiagrams || typeof DTechDiagrams.getSVG !== 'function') {
    process.stderr.write('Failed to load DTechDiagrams.getSVG\n');
    process.exit(1);
}

function renderBatch(configs) {
    if (!Array.isArray(configs)) return [];
    return configs.map((cfg) => {
        if (!cfg || typeof cfg !== 'object') {
            return null;
        }
        try {
            const svg = DTechDiagrams.getSVG(cfg);
            if (typeof svg === 'string' && svg.includes('<svg')) {
                return svg.trim();
            }
            return null;
        } catch (_) {
            return null;
        }
    });
}

if (process.argv.includes('--server')) {
    const rl = readline.createInterface({
        input: process.stdin,
        crlfDelay: Infinity,
    });
    rl.on('line', (line) => {
        const trimmed = line.trim();
        if (!trimmed) {
            process.stdout.write('[]\n');
            return;
        }
        try {
            const configs = JSON.parse(trimmed);
            const out = renderBatch(configs);
            process.stdout.write(`${JSON.stringify(out)}\n`);
        } catch (_) {
            process.stdout.write('[]\n');
        }
    });
} else {
    let input = '';
    process.stdin.setEncoding('utf8');
    process.stdin.on('data', (chunk) => {
        input += chunk;
    });
    process.stdin.on('end', () => {
        let configs = [];
        try {
            const parsed = JSON.parse(input || '[]');
            configs = Array.isArray(parsed) ? parsed : [];
        } catch (err) {
            process.stderr.write(`Invalid JSON input: ${err.message}\n`);
            process.exit(1);
        }
        process.stdout.write(JSON.stringify(renderBatch(configs)));
    });
}
