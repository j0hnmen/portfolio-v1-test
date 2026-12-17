// Recalage automatique du CSS hérité (legacy/*.p.css) sur les tokens -> css/10..30-*.css
// Couleurs de texte, tailles de texte < 28 px, rayons. Les titres, la grille et les sections sont dans css/40-socle.css.
import fs from 'fs'; import postcss from 'postcss'; import { isDead } from './dead.mjs';
const src = { 'site': '10-site', 'content': '20-content', 'system': '30-system' };
const hex2rgb = h => { h = h.slice(1); if (h.length === 3) h = [...h].map(c => c + c).join(''); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
const lum = ([r, g, b]) => (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255;
const sat = c => Math.max(...c) - Math.min(...c);
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const BLUE = [86, 79, 255];
const stats = {};
const bump = k => stats[k] = (stats[k] || 0) + 1;
function mapColor(rgb, alpha, prop) {
  if (dist(rgb, BLUE) < 14 && alpha === 1) return 'var(--blue)';
  if (prop !== 'color') return null;
  if (sat(rgb) > 22) return null;
  const L = lum(rgb);
  if (alpha === 1) {
    if (L < 0.25) return 'var(--ink)';
    if (L < 0.45) return 'var(--ink-2)';
    if (L < 0.62) return 'var(--ink-3)';
    return null;
  }
  if (L < 0.2) return alpha >= 0.5 ? 'var(--ink-2)' : 'var(--ink-3)';
  return null;
}
const TEXT = [13, 15, 17, 20, 24];
function snapFs(px) { if (px < 12 || px >= 28) return null; if (px <= 13.5) return 13; if (px <= 15.5) return 15; if (px <= 18.5) return 17; if (px <= 21.5) return 20; return 24; }
function snapR(px) { if (px === 0) return null; if (px <= 5) return 'var(--r-xs)'; if (px <= 11) return 'var(--r-s)'; if (px <= 20) return 'var(--r-m)'; if (px <= 40) return 'var(--r-l)'; if (px >= 90) return 'var(--r-pill)'; return null; }
// --- !important : retirés sauf ceux listés dans tools/keep-important.json (rendu vérifié par tools/restore.py)
const KEEP = new Set(fs.existsSync('tools/keep-important.json') ? JSON.parse(fs.readFileSync('tools/keep-important.json', 'utf8')) : []);
const STRIP = process.env.STRIP !== '0';
const STATE = /:(hover|focus|focus-visible|focus-within|active|checked|target|disabled)|\.(on|open|opened|active|show|hide|hidden|playing|dragging|sel|cur|expanded|visible|pinned|is-[\w-]+|has-[\w-]+)\b|html\.(touch|src|rm)/;
const norm = x => x.replace(/\s+/g, '').replace(/'/g, '"').toLowerCase();
const OWNED = new Set((fs.existsSync('tools/owned.json') ? JSON.parse(fs.readFileSync('tools/owned.json', 'utf8')) : []).map(([m, s, p]) => norm(m) + '|' + norm(s) + '|' + p));
const SIDES = ['top', 'right', 'bottom', 'left'];
function longhands(p) {
  if (p === 'padding' || p === 'margin') return SIDES.map(x => p + '-' + x);
  if (p === 'padding-inline' || p === 'margin-inline') return [p.split('-')[0] + '-left', p.split('-')[0] + '-right'];
  if (p === 'padding-block' || p === 'margin-block') return [p.split('-')[0] + '-top', p.split('-')[0] + '-bottom'];
  if (p === 'border-radius') return ['border-top-left-radius', 'border-top-right-radius', 'border-bottom-right-radius', 'border-bottom-left-radius'];
  if (p === 'font' || p.startsWith('--')) return null;
  return [p];
}
const manifest = []; const dead = []; let curFile = '';
const plugin = () => ({ postcssPlugin: 'snap', Declaration(d) {
  if (d.important) {
    const id = curFile + ':' + manifest.length;
    let media = ''; for (let n = d.parent.parent; n && n.type !== 'root'; n = n.parent) if (n.type === 'atrule') media = n.name + ' ' + n.params + ' ' + media;
    const sel = d.parent.selector || '';
    const keep = KEEP.has(id) || d.prop.startsWith('--') || STATE.test(sel) || /reduced-motion|print/.test(media) || d.parent.type !== 'rule';
    manifest.push({ id, sel, prop: d.prop, media: media.trim(), kept: keep });
    if (STRIP && !keep) { d.important = false; bump('important retiré'); } else bump('important gardé');
  }
  if (d.parent.type === 'rule' && d.parent.selector === ':root') return;
  const p = d.prop;
  if (['color', 'background-color', 'border-color', 'fill', 'stroke', 'background', 'border', 'border-top', 'border-bottom', 'outline', 'box-shadow', 'text-decoration-color', 'caret-color'].includes(p)) {
    const nv = d.value.replace(/#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b|rgba?\(\s*(\d+)[ ,]+(\d+)[ ,]+(\d+)(?:\s*[,/]\s*([\d.]+%?))?\s*\)/g, (m, h, r, g, b, a) => {
      if (p === 'box-shadow') return m;
      let rgb, al = 1;
      if (h) rgb = hex2rgb('#' + h); else { rgb = [+r, +g, +b]; if (a !== undefined) al = a.endsWith('%') ? parseFloat(a) / 100 : +a; }
      const t = mapColor(rgb, al, p === 'color' ? 'color' : 'other');
      if (t) { bump(p + ' ' + t); return t; } return m;
    });
    if (nv !== d.value) d.value = nv;
  }
  // Mots géants de marque (CLARITY / IMPACT / VALUE, logo du hero) : hors échelle, volontairement.
  const brandMoment = d.parent.selector && /hvx|\.brand|bsig/.test(d.parent.selector);
  if (p === 'font-size' && !brandMoment) {
    const m = d.value.match(/^([\d.]+)px$/);
    const cl = d.value.match(/^clamp\(\s*([\d.]+)px\s*,[^,]+,\s*([\d.]+)px\s*\)$/);
    if (cl) {
      const mx = +cl[2]; let t = null;
      if (mx < 28) t = 'var(--fs-' + snapFs(Math.max(12, mx)) + ')';
      else if (mx <= 36) t = 'var(--fs-h4)'; else if (mx <= 60) t = 'var(--fs-h3)'; else if (mx <= 84) t = 'var(--fs-h2)';
      else if (mx <= 120) t = 'var(--fs-h1)'; else if (mx <= 180) t = 'var(--fs-display)';
      if (t) { bump('clamp ' + mx + '->' + t); d.value = t; }
    }
    if (m) { const s = snapFs(+m[1]); if (s && s !== +m[1]) { d.value = `var(--fs-${s})`; bump('fs ' + m[1] + '->' + s); } else if (s) { d.value = `var(--fs-${s})`; } }
  }
  if ((p === 'max-width' || p === '--max') && /^(1180|1200|1210)px$/.test(d.value)) { d.value = 'var(--container)'; bump('container'); }
  if (p === '--sec') { d.value = 'var(--section)'; bump('sec'); }
  if (p === 'border-radius') {
    const m = d.value.match(/^([\d.]+)px$/);
    if (m) { const r = snapR(+m[1]); if (r) { d.value = r; bump('r ' + m[1] + '->' + r); } }
  }
}});
plugin.postcss = true;
for (const [k, out] of Object.entries(src)) {
  curFile = k;
  const css = fs.readFileSync(`legacy/${k}.p.css`, 'utf8');
  const ast = postcss([plugin]).process(css, { from: undefined }).root;
  // Règles mortes : chaque sélecteur cite une classe/id qui n'existe nulle part dans le HTML ou le JS (tools/dead.mjs)
  // Déclarations héritées dont le socle possède la propriété sur tous les éléments touchés (tools/owners.py)
  if (process.env.OWNED !== '0') ast.walkDecls(d => {
    const r = d.parent; if (r.type !== 'rule') return;
    let media = ''; for (let n = r.parent; n && n.type !== 'root'; n = n.parent) if (n.type === 'atrule' && /media|supports/.test(n.name)) media = '@' + n.params + media;
    const key = norm(media) + '|' + norm(r.selector) + '|';
    const lh = longhands(d.prop);
    if (lh && lh.every(l => OWNED.has(key + l))) { d.remove(); bump('déclaration rendue au socle'); }
  });
  if (process.env.DEAD !== '0') ast.walkRules(r => {
    if (r.parent.type === 'atrule' && /keyframes/.test(r.parent.name)) return;
    if (isDead(r.selector)) { dead.push(k + ' ' + r.selector.replace(/\s+/g, ' ')); r.remove(); bump('règle morte retirée'); }
  });
  ast.walkRules(r => { if (!r.nodes.length) r.remove(); });
  ast.walkAtRules(a => { if (a.nodes && !a.nodes.length) a.remove(); });
  const res = ast.toString();
  fs.writeFileSync(`css/${out}.css`, `/* Généré par tools/codemod.mjs depuis legacy/${k}.p.css — ne pas éditer à la main. */\n` + res);
}
fs.writeFileSync('tools/important-manifest.json', JSON.stringify(manifest));
fs.writeFileSync('tools/dead-manifest.txt', dead.join('\n') + '\n');
console.log(Object.entries(stats).sort((a, b) => b[1] - a[1]).map(([k, v]) => v + ' ' + k).join('\n'));
