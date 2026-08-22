// Generates the novice walk-cycle spritesheet strips for Rebillion.
// Pure node: no deps. Rig-based composition (parts + per-frame offsets),
// which is how the cycle stays editable frame-to-frame.
//
// Locked constraints honored here (docs/40_assets/ART_BIBLE.yaml):
//   sizing.size_classes.small = [32,32]; sizing.pivot = feet-center -> (16,32)
//   animation.frame_budgets.walk = [6,8]  -> 8 frames (SPRITESHEET_SPEC 2.3 cols=8)
//   palette.outline.color = #241726, selective; shading.ramp_steps = 4, light top-left
//   palette usage: 1 dominant ramp (tide) + neutrals + <=1 accent (ember)

import zlib from 'node:zlib';
import fs from 'node:fs';
import path from 'node:path';

const OUT = path.dirname(new URL(import.meta.url).pathname);

/* ---------- palette (every value copied from ART_BIBLE.yaml) ---------- */
const PAL = {
  '.': null,
  K: '#241726', // neutrals.ink        - selective outline
  D: '#122a4a', // ramps.tide[0]
  S: '#1e4c78', // ramps.tide[1]
  M: '#2f7aa0', // ramps.tide[2]
  L: '#54b0c6', // ramps.tide[3]
  B: '#e8e2d8', // neutrals.bone
  A: '#9a92a0', // neutrals.ash
  T: '#6b6270', // neutrals.stone
  E: '#eb7a2c', // ramps.ember[3]      - the one accent
  R: '#c8461f', // ramps.ember[2]      - accent shade
};

/* ---------- PNG encoder ---------- */
const CRC = (() => { const t = new Int32Array(256);
  for (let n = 0; n < 256; n++) { let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c; }
  return t; })();
const crc32 = (b) => { let c = -1;
  for (let i = 0; i < b.length; i++) c = CRC[(c ^ b[i]) & 0xff] ^ (c >>> 8); return (c ^ -1) >>> 0; };
const chunk = (type, data) => {
  const len = Buffer.alloc(4); len.writeUInt32BE(data.length, 0);
  const td = Buffer.concat([Buffer.from(type, 'latin1'), data]);
  const crc = Buffer.alloc(4); crc.writeUInt32BE(crc32(td), 0);
  return Buffer.concat([len, td, crc]);
};
function encodePNG(w, h, px /* Buffer rgba */) {
  const stride = w * 4;
  const raw = Buffer.alloc((stride + 1) * h);
  for (let y = 0; y < h; y++) { raw[y * (stride + 1)] = 0; px.copy(raw, y * (stride + 1) + 1, y * stride, (y + 1) * stride); }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4);
  ihdr[8] = 8; ihdr[9] = 6; ihdr[10] = 0; ihdr[11] = 0; ihdr[12] = 0;
  return Buffer.concat([
    Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]),
    chunk('IHDR', ihdr), chunk('IDAT', zlib.deflateSync(raw, { level: 9 })), chunk('IEND', Buffer.alloc(0)),
  ]);
}

/* ---------- tiny raster ---------- */
const makeGrid = (w, h) => ({ w, h, d: new Array(w * h).fill('.') });
function blit(g, stamp, ox, oy) {
  stamp.forEach((row, y) => {
    for (let x = 0; x < row.length; x++) {
      const c = row[x]; if (c === '.') continue;
      const gx = ox + x, gy = oy + y;
      if (gx < 0 || gy < 0 || gx >= g.w || gy >= g.h) continue;
      g.d[gy * g.w + gx] = c;
    }
  });
}
function gridToRGBA(g, mapKey = (k) => k) {
  const b = Buffer.alloc(g.w * g.h * 4);
  for (let i = 0; i < g.w * g.h; i++) {
    const hex = PAL[mapKey(g.d[i])];
    if (!hex) continue;
    b[i * 4] = parseInt(hex.slice(1, 3), 16);
    b[i * 4 + 1] = parseInt(hex.slice(3, 5), 16);
    b[i * 4 + 2] = parseInt(hex.slice(5, 7), 16);
    b[i * 4 + 3] = 255;
  }
  return b;
}

/* ---------- parts ---------- */
// Hooded head, right-facing profile. Hood = tide ramp lit top-left; face opening
// = bone with a 2px ink eye, so the read survives at 1x.
const HEAD = [
  '...KKKK......',
  '..KLLLLLKK...',
  '.KLLLLLLLLK..',
  '.KLLLLLLLLLK.',
  'KLLLLLLSMMMK.',
  'KLLLLMMSBBBBK',
  'KMLLMMSBKKBBK',
  'KMMMMMSBKKABK',
  '.KMMMMSABBAK.',
  '..KSMMSSAAK..',
  '...KKSSSKK...',
];
// Floating tunic. Belt is ash so the sprite's one accent stays the scarf's.
const TORSO = [
  '..KKKKKKK..',
  '.KMLLLLLMK.',
  'KMLLLLLLLMK',
  'KMLLLLLLLMK',
  'KMMLLLLLMSK',
  'KAAAAAAAAAK',
  'KMMMMMMSSDK',
  '.KKKKKKKKK.',
];
// Scarf: the single ember accent, tucked behind the head/torso gap, two flutter poses.
const SCARF_A = [
  '.....EEK',
  '...EEEEK',
  '.EEEERK.',
  'EEERRK..',
  'KKKK....',
];
const SCARF_B = [
  '....EEEK',
  '..EEEERK',
  '.EEERRK.',
  'EERKK...',
  'KKK.....',
];
const HAND_NEAR = ['.KKK..', 'KBBBK.', 'KBBBBK', 'KBAABK', '.KKKK.'];
const HAND_FAR  = ['.KKK..', 'KAAAK.', 'KAAATK', 'KTTTTK', '.KKKK.'];
const FOOT_NEAR = ['.KKK...', 'KLLLK..', 'KLLLMK.', 'KMMMSSK', '.KKKKK.'];
const FOOT_FAR  = ['.KKK...', 'KMMMK..', 'KMMMSK.', 'KSSDDDK', '.KKKKK.'];

/* ---------- the rig: 8-frame contact/down/pass/up, twice ---------- */
// bob: body vertical offset. Feet never bob - the planted one holds the ground line.
// Hands orbit wide enough to stay off the torso silhouette: detached limbs are the
// whole point of the read, so they must never merge into the tunic.
const FRAMES = [
  { pose: 'contact', bob: 0,  nFX: 6,  nFY: 0,  fFX: -6, fFY: 0,  nHX: 9,  nHY: 0, fHX: -9, fHY: 0, sc: 'A' },
  { pose: 'down',    bob: 1,  nFX: 2,  nFY: 0,  fFX: -3, fFY: -2, nHX: 7,  nHY: 1, fHX: -7, fHY: 1, sc: 'A' },
  { pose: 'pass',    bob: -1, nFX: -2, nFY: 0,  fFX: 1,  fFY: -3, nHX: 1,  nHY: 3, fHX: -1, fHY: 3, sc: 'B' },
  { pose: 'up',      bob: 0,  nFX: -6, nFY: 0,  fFX: 5,  fFY: -1, nHX: -6, nHY: 1, fHX: 6,  fHY: 1, sc: 'B' },
  { pose: 'contact', bob: 0,  nFX: -6, nFY: 0,  fFX: 6,  fFY: 0,  nHX: -9, nHY: 0, fHX: 9,  fHY: 0, sc: 'A' },
  { pose: 'down',    bob: 1,  nFX: -3, nFY: -2, fFX: 2,  fFY: 0,  nHX: -7, nHY: 1, fHX: 7,  fHY: 1, sc: 'A' },
  { pose: 'pass',    bob: -1, nFX: 1,  nFY: -3, fFX: -2, fFY: 0,  nHX: -1, nHY: 3, fHX: 1,  fHY: 3, sc: 'B' },
  { pose: 'up',      bob: 0,  nFX: 5,  nFY: -1, fFX: -6, fFY: 0,  nHX: 6,  nHY: 1, fHX: -6, fHY: 1, sc: 'B' },
];

/* ---------- rig invariants (a walk that breaks these reads as a limp or a hover) ---------- */
(function assertRig() {
  var bad = [];
  FRAMES.forEach(function (f, i) {
    // ART_BIBLE sizing.pivot is a hard rule: something must touch the ground line every frame.
    if (f.nFY !== 0 && f.fFY !== 0) bad.push('f' + i + ': both feet airborne');
  });
  // The second half is the first half with the near and far limbs exchanged - not negated.
  for (var i = 0; i < 4; i++) {
    var a = FRAMES[i], b = FRAMES[i + 4];
    [['nFX', 'fFX'], ['fFX', 'nFX'], ['nFY', 'fFY'], ['fFY', 'nFY'],
     ['nHX', 'fHX'], ['fHX', 'nHX'], ['nHY', 'fHY'], ['fHY', 'nHY']].forEach(function (p) {
      if (b[p[0]] !== a[p[1]]) {
        bad.push('f' + (i + 4) + '.' + p[0] + ' should equal f' + i + '.' + p[1] +
                 ' (' + b[p[0]] + ' vs ' + a[p[1]] + ')');
      }
    });
    if (a.bob !== b.bob) bad.push('f' + i + '/f' + (i + 4) + ' bob differs');
    if (a.sc !== b.sc) bad.push('f' + i + '/f' + (i + 4) + ' scarf pose differs');
  }
  if (bad.length) { console.error('RIG INVARIANT FAILED:\n  ' + bad.join('\n  ')); process.exit(1); }
})();

function buildFrame(f) {
  const g = makeGrid(32, 32);
  // back to front
  blit(g, FOOT_FAR, 16 + f.fFX - 3, 27 + f.fFY);
  blit(g, HAND_FAR, 16 + f.fHX - 3, 18 + f.bob + f.fHY);
  blit(g, f.sc === 'A' ? SCARF_A : SCARF_B, 6, 12 + f.bob);
  blit(g, TORSO, 11, 16 + f.bob);
  blit(g, HEAD, 10, 3 + f.bob);
  blit(g, HAND_NEAR, 16 + f.nHX - 3, 19 + f.bob + f.nHY);
  blit(g, FOOT_NEAR, 16 + f.nFX - 3, 27 + f.nFY);
  return g;
}

/* ---------- emit ---------- */
const frames = FRAMES.map(buildFrame);

function strip(gs, mapKey) {
  const W = 32 * gs.length, H = 32;
  const out = Buffer.alloc(W * H * 4);
  gs.forEach((g, i) => {
    const px = gridToRGBA(g, mapKey);
    for (let y = 0; y < 32; y++) px.copy(out, ((y * W) + i * 32) * 4, y * 32 * 4, (y + 1) * 32 * 4);
  });
  return encodePNG(W, H, out);
}
const silKey = (k) => (k === '.' ? '.' : 'K');

fs.writeFileSync(path.join(OUT, 'walk_strip.png'), strip(frames));
fs.writeFileSync(path.join(OUT, 'walk_sil.png'), strip(frames, silKey));

// zoomed contact sheet, for eyeballing only (not shipped in the canvas)
function contactSheet(scale = 8) {
  const cols = 8, W = 32 * cols * scale, H = 32 * 2 * scale;
  const out = Buffer.alloc(W * H * 4);
  const put = (x, y, r, g2, b, a) => { const i = (y * W + x) * 4; out[i] = r; out[i + 1] = g2; out[i + 2] = b; out[i + 3] = a; };
  for (let i = 0; i < W * H; i++) { const bot = Math.floor(i / W) >= H / 2;
    out[i * 4] = bot ? 0xe8 : 0x14; out[i * 4 + 1] = bot ? 0xe2 : 0x10; out[i * 4 + 2] = bot ? 0xd8 : 0x18; out[i * 4 + 3] = 255; }
  frames.forEach((g, fi) => {
    [[g, 0, (k) => k], [g, 1, silKey]].forEach(([gg, row, mk]) => {
      for (let y = 0; y < 32; y++) for (let x = 0; x < 32; x++) {
        const hex = PAL[mk(gg.d[y * 32 + x])];
        if (!hex) continue;
        const r = parseInt(hex.slice(1, 3), 16), gr = parseInt(hex.slice(3, 5), 16), bl = parseInt(hex.slice(5, 7), 16);
        for (let sy = 0; sy < scale; sy++) for (let sx = 0; sx < scale; sx++)
          put(fi * 32 * scale + x * scale + sx, row * 32 * scale + y * scale + sy, r, gr, bl, 255);
      }
    });
  });
  // frame separators + ground line
  for (let y = 0; y < H; y++) for (let c = 1; c < cols; c++) put(c * 32 * scale, y, 0xeb, 0x7a, 0x2c, 255);
  for (let x = 0; x < W; x++) { put(x, 32 * scale - 1, 0x9a, 0x92, 0xa0, 255); put(x, H - 1, 0x9a, 0x92, 0xa0, 255); }
  return encodePNG(W, H, out);
}
fs.writeFileSync(path.join(OUT, '_contact_sheet.png'), contactSheet(8));

const sz = (f) => fs.statSync(path.join(OUT, f)).size;
console.log(`walk_strip.png ${256}x32  ${sz('walk_strip.png')}B`);
console.log(`walk_sil.png   ${256}x32  ${sz('walk_sil.png')}B`);
console.log(`_contact_sheet.png 2048x512 ${sz('_contact_sheet.png')}B`);
