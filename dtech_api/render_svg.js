/**
 * Batch CLI bridge for dtech_diagrams.js.
 * Reads a JSON array of diagram config objects from stdin and writes a JSON
 * array of rendered <svg> strings (or null) to stdout.
 */
'use strict';

const fs = require('fs');
const path = require('path');
const vm = require('vm');

const diagramsPath = path.join(__dirname, 'dtech_diagrams.js');
const code = fs.readFileSync(diagramsPath, 'utf8');
const sandbox = { window: {}, console };
vm.createContext(sandbox);
vm.runInContext(code, sandbox);

const DTechDiagrams = sandbox.window.DTechDiagrams || sandbox.DTechDiagrams;
if (!DTechDiagrams || typeof DTechDiagrams.getSVG !== 'function') {
    process.stderr.write('Failed to load DTechDiagrams.getSVG\n');
    process.exit(1);
}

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

    const out = configs.map((cfg) => {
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

    process.stdout.write(JSON.stringify(out));
});
