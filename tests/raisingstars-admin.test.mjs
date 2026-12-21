import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';

// Keep the reviewed, wrapper-scoped kit and its adjacent local mask together.
for (const path of ["smart-hybrid-cache/assets/raisingstars-admin.css"]) {
    test(path, () => {
        const file = new URL('../' + path, import.meta.url);
        const css = readFileSync(file, 'utf8').replace(/\r\n/g, '\n');
        assert.equal(createHash('sha256').update(css).digest('hex'), 'ab314dfff0c90585b082b6bea729785d3ffea367133e60f4c1109ecf60a31932');
        assert.match(css, /:focus-visible/);
        assert.match(css, /forced-colors: active/);
        assert.match(css, /url\(raisingstars-icon\.svg\)/);
        const icon = readFileSync(new URL('raisingstars-icon.svg', file), 'utf8');
        assert.match(icon, /<svg\b/);
        assert.doesNotMatch(icon, /<script|<foreignObject|href\s*=|url\(|\son\w+=/i);
    });
}
