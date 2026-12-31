// Draws Google Play's feature graphic, docs/play/feature-graphic.png (1024 x 500, RGB): the app icon's late sunset and
// its two clouds (the shapes and colours of scripts/make-icon.py), with the name on the left.
// Run from the repository root: node scripts/make-feature-graphic.mjs   (needs Playwright with Chromium)
import { createRequire } from 'node:module';
import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const font = (name) => readFileSync(join(ROOT, 'design/app-store', name)).toString('base64');
const puffs = '<rect y="-.31" width="1" height=".31" rx=".155"/><circle cx=".24" cy="-.27" r=".17"/><circle cx=".51" cy="-.33" r=".24"/><circle cx=".78" cy="-.24" r=".165"/>';
const cloud = (x, base, w, flip, colour) => `<g filter="url(#shadow)"><g transform="translate(${flip ? x + w : x} ${base}) scale(${flip ? -w : w} ${w})">
<g fill="#AEA1A6" stroke="#AEA1A6" stroke-width="${10 / w}">${puffs}</g><g fill="${colour}">${puffs}</g></g></g>`;

const html = `<style>
@font-face { font-family: Fraunces; src: url(data:font/woff2;base64,${font('fraunces.woff2')}); font-weight: 100 900; }
@font-face { font-family: 'Instrument Sans'; src: url(data:font/woff2;base64,${font('instrument-sans.woff2')}); font-weight: 400 700; }
body { margin: 0; } svg { display: block; }
</style><svg width="1024" height="500" viewBox="0 0 1024 500"><defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#12306F"/><stop offset=".36" stop-color="#2F5FA8"/><stop offset=".6" stop-color="#B9707F"/><stop offset=".78" stop-color="#FF7F36"/><stop offset="1" stop-color="#FFA23F"/></linearGradient>
<filter id="shadow" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="6" stdDeviation="9" flood-color="#1E0F38" flood-opacity=".36"/></filter></defs>
<rect width="1024" height="500" fill="url(#sky)"/>
${cloud(588, 296, 268, false, '#FFF3E4')}${cloud(758, 322, 150, true, '#FFBE88')}
<text x="64" y="236" fill="#fff" font-family="Fraunces" font-weight="600" font-size="92" letter-spacing="-1.5">Two Above</text>
<text x="68" y="288" fill="#fff" font-family="Instrument Sans" font-weight="500" font-size="30">The weather in °F and °C at once</text></svg>`;

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1024, height: 500 } });
await page.setContent(html);
await page.evaluate(() => document.fonts.ready);
await page.screenshot({ path: join(ROOT, 'docs/play/feature-graphic.png'), type: 'png' });
await browser.close();
console.log('wrote docs/play/feature-graphic.png');
