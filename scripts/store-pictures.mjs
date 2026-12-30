// Draws the App Store pictures: iphone-1..5.png (1320 x 2868), ipad-1..5.png (2064 x 2752) and mac-1..5.png
// (2880 x 1800), RGB.
//
// One landscape, the app icon's, runs across the five pictures: a sunset sky, peaks, and a bank of cloud along the
// bottom. Pieces of the real app (cut from captures, never edited) float over it with their feet behind the clouds,
// arranged differently on every page. The words sit on the clouds, at the bottom left. No device frames.
//
//   node scripts/store-pictures.mjs --raw=DIR --mac=DIR --menu="READING|TIME" [--out=DIR] [--only=iphone,ipad,mac]
//   node scripts/store-pictures.mjs --only=play      Google Play's feature graphic, docs/play/feature-graphic.png
//
// --raw: the appstore-screenshots branch (iphone-1..4.png, ipad-1..4.png, widget-*.png), --mac: the ci-shots branch
// (store-*.png); --menu: the menu bar
// on mac-5, READING|TIME, both read off store-5-panel.png ("☀ 80° · 27°|3:30 PM"). Needs Playwright with Chromium.
import { createRequire } from 'node:module';
import { mkdirSync, readFileSync, readdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const arg = (name, fallback) => (process.argv.find((a) => a.startsWith(`--${name}=`)) || '').split('=').slice(1).join('=') || fallback;
const RAW = arg('raw'), MAC = arg('mac'), OUT = arg('out', join(ROOT, 'appstore', 'screenshots'));
const ONLY = arg('only', 'iphone,ipad,mac').split(',');
const font = readFileSync(join(ROOT, 'design/app-store/bricolage-grotesque.woff2')).toString('base64');

const WORDS = [
  ['Fahrenheit, meet Celsius.', 'Side by side on every reading.'],
  ['See next week coming.', 'Highs, lows and the chance of rain.'],
  ['More than hot or cold.', 'Air quality, humidity, visibility and more.'],
  ['Home, away, anywhere.', 'Up to 20 places, each with its local time.'],
  ['Look, don’t tap.', 'Widgets in three sizes, for any city.'],
];
const MAC_WORDS = [
  ['Fahrenheit, meet Celsius.', 'Side by side on every reading.'],
  ['See next week coming.', 'Highs, lows and the chance of rain.'],
  ['More than hot or cold.', 'Air quality, visibility, cloud, the moon and more.'],
  ['Look, don’t click.', 'Widgets in three sizes, for any city.'],
  ['Up in your menu bar.', 'And in your Dock, where the icon shows the weather.'],
];

const data = (file) => `data:image/png;base64,${readFileSync(file).toString('base64')}`;

// A piece of a capture: cut [x, y, w, h] out of an image of size [iw, ih], drawn `width` wide at (x, y) in the page,
// turned by `turn` degrees, corners rounded by `r` (in capture pixels).
function piece({ src, size, cut, at, width, turn = 0, r = 0, z = 2, shadow = true }) {
  const [cx, cy, cw, ch] = cut || [0, 0, size[0], size[1]], k = width / cw;
  return `<div style="position:absolute;z-index:${z};left:${at[0]}px;top:${at[1]}px;width:${width}px;height:${ch * k}px;border-radius:${r * k}px;overflow:hidden;transform:rotate(${turn}deg);${shadow ? 'box-shadow:0 .5em 1.4em rgba(58,16,52,.38),0 .08em .3em rgba(58,16,52,.28);' : ''}">
<img src="${src}" style="position:absolute;left:${-cx * k}px;top:${-cy * k}px;width:${size[0] * k}px;height:${size[1] * k}px"></div>`;
}

// The landscape, 5 pages wide; page i sees its own fifth.
function scene(W, H, i, cloudTop, puff = 1) {
  const P = W * 5, u = Math.min(W, H), peaks = [];
  const peak = (x, h, dark, lit) => {
    const top = cloudTop + u * 0.1 - h, half = h * 0.52, base = cloudTop + u * 0.2, r = h * 0.045;
    peaks.push(`<path d="M${x - half} ${base} L${x - r * 0.5} ${top + r} Q${x} ${top} ${x + r * 0.5} ${top + r} L${x + half} ${base}Z" fill="${dark}"/><path d="M${x} ${top + r * 0.5} L${x + r * 0.5} ${top + r} L${x + half} ${base} L${x - half * 0.03} ${base} L${x + half * 0.13} ${top + h * 0.4}Z" fill="${lit}"/>`);
  };
  const far = ['#C2476B', '#D65C73'], mid = ['#8A3566', '#A8466F'], near = ['#451C4B', '#5E2A5C'];
  for (const [x, h, c] of [[0.10, 0.62, far], [0.42, 0.95, mid], [0.96, 0.72, near], [1.30, 1.05, far], [1.72, 0.80, mid], [2.05, 1.1, near],
    [2.55, 0.7, mid], [2.98, 1.02, near], [3.36, 0.75, mid], [3.85, 1.05, near], [4.32, 0.8, mid], [4.72, 1.08, near]]) peak(x * W, h * u * (W > H ? 0.72 : 1), ...c);
  const bank = (y, step, seed) => {
    let d = `M${-step} ${y + step * 0.3}`, x = -step, n = seed;
    while (x < P + step) { n = (n * 7 + 3) % 11; const w = step * (0.8 + n * 0.06), up = step * (0.34 + (n % 5) * 0.05), end = y + step * (0.05 + (n % 3) * 0.05);
      d += ` C${x + w * 0.2} ${y - up} ${x + w * 0.8} ${y - up} ${x + w} ${end}`; x += w; }
    return `${d} V${H + 50} H${-step}Z`;
  };
  return {
    back: `<svg style="position:absolute;left:${-i * W}px;top:0;z-index:0" width="${P}" height="${H}">
<defs><linearGradient id="h"><stop offset="0" stop-color="#FFC857"/><stop offset=".25" stop-color="#FF9550"/><stop offset=".5" stop-color="#F4646A"/><stop offset=".75" stop-color="#C24C78"/><stop offset="1" stop-color="#8E3F7D"/></linearGradient>
<linearGradient id="v" x2="0" y2="1"><stop offset="0" stop-color="#FFE29A" stop-opacity=".45"/><stop offset=".55" stop-color="#FFD9A0" stop-opacity="0"/></linearGradient></defs>
<rect width="${P}" height="${H}" fill="url(#h)"/><rect width="${P}" height="${H}" fill="url(#v)"/>${peaks.join('')}</svg>`,
    front: `<svg style="position:absolute;left:${-i * W}px;top:0;z-index:5" width="${P}" height="${H}">
<path d="${bank(cloudTop - u * 0.045 * puff, u * 0.36 * puff, 4)}" fill="#FFDCC2"/><path d="${bank(cloudTop + u * 0.03 * puff, u * 0.30 * puff, 2)}" fill="#FFF6EA"/></svg>`,
  };
}

function page(W, H, i, cloudTop, words, type, body) {
  const s = scene(W, H, i, cloudTop, type.puff);
  return `<!doctype html><style>@font-face{font-family:B;src:url(data:font/woff2;base64,${font});font-weight:200 800}
body{margin:0;width:${W}px;height:${H}px;overflow:hidden;position:relative;font-size:${type.head * 0.4}px}
.w{position:absolute;z-index:6;left:${type.left}px;right:${type.left}px;bottom:${type.bottom}px;font-family:B;color:#3B1640}
h1{margin:0;font-weight:800;font-size:${type.head}px;line-height:.98;letter-spacing:-.035em;text-wrap:balance;max-width:${type.max}px}
p{margin:${type.head * 0.24}px 0 0;font-weight:500;font-size:${type.sub}px;line-height:1.2;letter-spacing:-.01em;color:#7C3F5E}</style>
${s.back}${body}${s.front}<div class="w"><h1>${words[0]}</h1><p>${words[1]}</p></div>`;
}

const widget = (n, kind) => join(RAW, readdirSync(RAW).find((f) => f.startsWith(`widget-${n}`) && f.endsWith(`-${kind}.png`)));

const browser = await chromium.launch();

// Finds the cards in a capture: the stretches between x0 and x1 that differ from the sky (or black) at column
// `sky`, as exact [x, y, w, h] boxes from top to bottom.
const finder = await browser.newPage();
async function cards(src, sky, x0, x1, least = 120) {
  return finder.evaluate(async ({ src, sky, x0, x1, least }) => {
    const img = new Image(); img.src = src; await img.decode();
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
    const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0);
    const px = g.getImageData(0, 0, c.width, c.height).data, W = c.width;
    const differs = (x, y) => { const a = (y * W + x) * 4, b = (y * W + sky) * 4; return Math.abs(px[a] - px[b]) + Math.abs(px[a + 1] - px[b + 1]) + Math.abs(px[a + 2] - px[b + 2]) > 14; };
    const probes = Array.from({ length: 24 }, (_, i) => Math.round(x0 + (x1 - x0) * (0.14 + 0.72 * i / 23)));
    const found = [];
    for (let y = 0, from = -1; y <= c.height; y++) {
      const inside = y < c.height && probes.filter((x) => differs(x, y)).length > 18;
      if (inside && from < 0) from = y;
      if (!inside && from >= 0) { if (y - from >= least) found.push([from, y]); from = -1; }
    }
    return found.map(([a, b]) => {
      const mid = Math.round((a + b) / 2), rows = [-30, -12, 0, 12, 30].map((d) => mid + d);
      const edge = (x, step, end) => { while (x !== end && rows.filter((y) => differs(x, y)).length < 4) x += step; return x; };
      const l = edge(x0, 1, x1), r = edge(x1, -1, x0);
      return [l + 1, a + 1, r - l - 1, b - a - 2];
    });
  }, { src, sky, x0, x1, least });
}

async function phone() {
  const W = 1320, H = 2868, size = [W, H], C = 2150, type = { head: 158, sub: 56, left: 88, bottom: 150, max: 1144 };
  const src = [1, 2, 3, 4].map((n) => data(join(RAW, `iphone-${n}.png`)));
  const [list] = await cards(src[1], 12, 20, 1300, 600);
  const L = [await cards(src[1], 12, 20, 645), await cards(src[2], 12, 20, 645)], R = [await cards(src[1], 12, 670, 1300), await cards(src[2], 12, 670, 1300)];
  const cities = await cards(src[3], 12, 20, 1300, 300);
  const top = 446;   // the first whole day, under the pinned header
  const t = (cut, at, width, turn, z) => piece({ src: cut.s, size, cut: cut.c, at, width, turn, r: 58, z });
  const pick = (cols, s, n) => ({ s: src[s + 1], c: cols[s].filter((c) => c[3] > 380 && c[1] > 500 && c[1] + c[3] < 2600)[n] });
  return { W, H, C, type, words: WORDS, bodies: [
    piece({ src: src[0], size, cut: [0, 190, 1320, 2430], at: [104, 130], width: 1160, turn: 4, r: 120 }),
    piece({ src: src[1], size, cut: [list[0], top, list[2], list[1] + list[3] - top], at: [60, 330], width: 1200, turn: -4, r: 58 }),
    t(pick(L, 1, 0), [50, 150], 610, -4, 2) + t(pick(R, 1, 1), [690, 90], 580, 4, 2)
      + t(pick(L, 1, 1), [70, 770], 570, 3, 3) + t(pick(R, 0, 0), [650, 640], 620, -3, 3)
      + t(pick(R, 1, 0), [40, 1330], 620, -2, 4) + t(pick(L, 0, 0), [690, 1240], 570, 5, 4),
    cities.slice(0, 5).map((cut, n) => piece({ src: src[3], size, cut, at: [n % 2 ? 150 : 50, 120 + n * 392], width: 1120, turn: n % 2 ? 2.5 : -2.5, r: 60, z: 2 + n % 2 })).join(''),
    piece({ src: data(widget(0, 'large')), size: [728, 764], at: [50, 120], width: 960, turn: -4, r: 54 })
      + piece({ src: data(widget(1, 'small')), size: [340, 340], at: [730, 990], width: 530, turn: 6, r: 54, z: 4 })
      + piece({ src: data(widget(1, 'medium')), size: [728, 340], at: [80, 1570], width: 1080, turn: -2, r: 54, z: 3 }),
  ] };
}

async function pad() {
  const W = 2064, H = 2752, size = [W, H], C = 2230, type = { head: 146, sub: 62, left: 130, bottom: 130, max: 1900, puff: 0.7 };
  const src = [1, 2, 3, 4].map((n) => data(join(RAW, `ipad-${n}.png`)));
  const [list] = await cards(src[1], 60, 140, 1920, 600);
  const cols = async (x0, x1) => [await cards(src[1], 60, x0, x1), await cards(src[2], 60, x0, x1)];
  const L = await cols(140, 1028), R = await cols(1036, 1920);
  const cities = await cards(src[3], 12, 20, 2044, 300);
  const top = 311;
  const t = (cut, at, width, turn, z) => piece({ src: cut.s, size, cut: cut.c, at, width, turn, r: 48, z });
  const pick = (c, s, n) => ({ s: src[s + 1], c: c[s].filter((k) => k[3] > 380 && k[1] > 400 && k[1] + k[3] < 2590)[n] });
  return { W, H, C, type, words: WORDS, bodies: [
    piece({ src: src[0], size, cut: [0, 60, 2064, 2540], at: [150, 120], width: 1760, turn: 3, r: 70 }),
    piece({ src: src[1], size, cut: [list[0], top, list[2], list[1] + list[3] - top], at: [130, 330], width: 1800, turn: -3, r: 48 }),
    t(pick(L, 1, 1), [80, 170], 980, -3, 2) + t(pick(R, 1, 2), [1080, 110], 900, 3, 2)
      + t(pick(L, 1, 2), [110, 800], 900, 2, 3) + t(pick(R, 0, 0), [1010, 710], 980, -2, 3)
      + t(pick(R, 1, 1), [70, 1420], 980, -2, 4) + t(pick(L, 0, 0), [1080, 1330], 900, 3, 4),
    cities.slice(0, 5).map((cut, n) => piece({ src: src[3], size, cut, at: [n % 2 ? 330 : 110, 110 + n * 408], width: 1620, turn: n % 2 ? 2 : -2, r: 48, z: 2 + n % 2 })).join(''),
    piece({ src: data(widget(0, 'large')), size: [728, 764], at: [90, 130], width: 1230, turn: -3, r: 54 })
      + piece({ src: data(widget(1, 'small')), size: [340, 340], at: [1330, 330], width: 600, turn: 5, r: 54, z: 4 })
      + piece({ src: data(widget(1, 'medium')), size: [728, 340], at: [560, 1390], width: 1370, turn: 2, r: 54, z: 3 }),
  ] };
}

async function mac() {
  const W = 2880, H = 1800, size = [984, 1240], C = 1420, type = { head: 150, sub: 58, left: 150, bottom: 96, max: 2500, puff: 0.6 };
  const src = ['1-top', '2-days', '3-tiles', '5-panel'].map((n) => data(join(MAC, `store-${n}.png`)));
  const w = Object.fromEntries(['small', 'medium', 'large'].map((k) => [k, data(join(MAC, `store-widget-${k}.png`))]));
  // The 10-day card in two pieces, split on the line between the fifth and sixth day.
  const days = [[33, 146, 888, 555], [33, 704, 888, 514]];
  const L = (await cards(src[2], 8, 14, 466)).filter((c) => c[1] > 100), R = (await cards(src[2], 8, 474, 930)).filter((c) => c[1] > 100);
  const win = (n, at, width, turn, z) => piece({ src: src[n], size, at, width, turn, r: 26, z });
  const t = (cut, at, width, turn, z) => piece({ src: src[2], size, cut, at, width, turn, r: 26, z });
  const [reading, clock] = arg('menu', '').split('|');
  if (!clock) throw new Error('mac needs --menu="READING|TIME"');
  const bar = `<div style="position:absolute;z-index:4;left:0;right:0;top:0;height:74px;background:rgba(255,246,234,.94);font:500 38px/74px B;color:#3B1640;text-align:right;padding-right:70px;box-sizing:border-box">
<span style="background:#3B1640;color:#FFF6EA;border-radius:14px;padding:7px 24px;margin-right:52px">${reading}</span>${clock}</div>`;
  return { W, H, C, type, words: MAC_WORDS, bodies: [
    win(0, [1560, 90], 1060, 3, 3) + piece({ src: w.medium, size: [728, 340], at: [210, 330], width: 1160, turn: -4, r: 48 }),
    piece({ src: src[1], size, cut: days[0], at: [120, 130], width: 1290, turn: -3, r: 26, z: 3 }) + piece({ src: src[1], size, cut: days[1], at: [1480, 420], width: 1290, turn: 2.5, r: 26, z: 2 }),
    t(L[0], [190, 90], 740, -4, 2) + t(R[0], [1050, 70], 740, 3, 3) + t(L[1], [1900, 110], 740, -3, 2)
      + t(R[1], [330, 690], 690, 3, 4) + t(L[2] || L[1], [1200, 650], 690, -2, 4) + t(R[2] || R[1], [2030, 670], 690, 4, 4),
    piece({ src: w.large, size: [728, 764], at: [860, 100], width: 1030, turn: -2, r: 48, z: 3 }) + piece({ src: w.small, size: [340, 340], at: [170, 380], width: 560, turn: 5, r: 48, z: 4 })
      + piece({ src: w.medium, size: [728, 340], at: [1930, 520], width: 860, turn: 4, r: 48, z: 2 }),
    bar + win(3, [1590, 96], 1040, 0, 3) + `<img src="${data(join(MAC, 'store-5-dock.png'))}" style="position:absolute;z-index:3;left:470px;top:400px;width:560px;transform:rotate(-5deg)">`,
  ] };
}

const SETS = { iphone: phone, ipad: pad, mac };

if (ONLY.some((n) => SETS[n])) mkdirSync(OUT, { recursive: true });
for (const name of ONLY) {
  if (!SETS[name]) continue;
  const { W, H, C, type, words, bodies } = await SETS[name]();
  const p = await browser.newPage({ viewport: { width: W, height: H } });
  for (let i = 0; i < bodies.length; i++) {
    await p.setContent(page(W, H, i, C, words[i], type, bodies[i]));
    await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map((m) => m.decode())); });
    const path = join(OUT, `${name}-${i + 1}.png`);
    await p.screenshot({ path, omitBackground: false });
    console.log(path);
  }
  await p.close();
}
if (ONLY.includes('play')) {
  const p = await browser.newPage({ viewport: { width: 1024, height: 500 } });
  await p.setContent(page(1024, 500, 1, 325, ['Two Above', 'The weather in °F and °C at once'], { head: 82, sub: 32, left: 60, bottom: 30, max: 900, puff: 0.6 }, ''));
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: join(ROOT, 'docs/play/feature-graphic.png') });
}
await browser.close();
