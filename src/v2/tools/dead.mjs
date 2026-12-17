// Repère les règles CSS dont chaque sélecteur cite une classe ou un id absent de tout le HTML et JS de v2/.
import fs from 'fs'; import path from 'path'; import postcss from 'postcss'; import sp from 'postcss-selector-parser';
const root = '../../v2';
const walk = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]);
const corpus = walk(root).filter(f => /\.(html|js)$/.test(f)).map(f => fs.readFileSync(f, 'utf8')).join('\n');
const words = new Set(corpus.match(/[A-Za-z_][\w-]*/g));
// préfixes construits dynamiquement en JS ('sk' + n, `ev-${x}`) : on les garde
const dyn = [...corpus.matchAll(/([A-Za-z_][\w-]*?)-?(?:\$\{|['"`]\s*\+)/g)].map(m => m[1]).filter(s => s.length >= 2);
const alive = t => words.has(t) || dyn.some(p => t.startsWith(p));
// Un sélecteur est mort si une classe/id requise est absente. :not(...) ne rend rien obligatoire ;
// :is/:where/:has ne sont morts que si toutes leurs alternatives le sont.
function selDead(s) {
  let dead = false;
  for (const n of s.nodes) {
    if ((n.type === 'class' || n.type === 'id') && !alive(n.value)) dead = true;
    if (n.type === 'pseudo' && /^:(is|where|matches|has)$/.test(n.value) && n.nodes.length && n.nodes.every(selDead)) dead = true;
  }
  return dead;
}
export function isDead(selector) {
  try { let all; sp(r => { all = r.nodes.every(selDead); }).processSync(selector); return all; } catch { return false; }
}
if (process.argv[2]) {
  for (const f of ['10-site', '20-content', '30-system']) {
    const r = postcss.parse(fs.readFileSync(`css/${f}.css`, 'utf8')); let n = 0, s = [];
    r.walkRules(rule => { if (rule.parent.type === 'atrule' && /keyframes/.test(rule.parent.name)) return; if (isDead(rule.selector)) { n++; if (s.length < 12) s.push(rule.selector.replace(/\s+/g, ' ').slice(0, 90)); } });
    console.log(f, n); console.log('  ' + s.join('\n  '));
  }
}
