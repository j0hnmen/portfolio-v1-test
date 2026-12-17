// Build: concatenates css/*.css (sorted) into v2/assets/app.css and rewrites the <link>s of every v2 page.
import fs from 'fs'; import postcss from 'postcss'; import path from 'path'; import crypto from 'crypto';
const root = path.resolve(import.meta.dirname, '../../v2');
const files = fs.readdirSync(new URL('./css', import.meta.url)).filter(f => f.endsWith('.css')).sort();
// Le socle doit passer devant le CSS hérité (sélecteurs avec #id) : on ajoute 2 « id fantômes » à chaque sélecteur.
const boost = css => postcss([{ postcssPlugin: 'boost', Rule(r) { if (r.parent.type === 'atrule' && /keyframes/.test(r.parent.name)) return; if (r.selector.startsWith(':root')) return; r.selectors = r.selectors.map(x => x + ':not(#_):not(#__)'); } }]).process(css, { from: undefined }).css;
let css = files.map(f => { let c = fs.readFileSync(new URL('./css/' + f, import.meta.url), 'utf8'); if (f.includes('socle')) c = boost(c); return `/* ==== ${f} ==== */\n` + c; }).join('\n');
fs.writeFileSync(path.join(root, 'assets/app.css'), css);
const v = crypto.createHash('md5').update(css).digest('hex').slice(0, 8);
const walk = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]);
for (const f of walk(root).filter(f => f.endsWith('.html'))) {
  let h = fs.readFileSync(f, 'utf8'); const o = h;
  h = h.replace(/(<link rel="stylesheet" href="assets\/(site|content|system)\.css\?v=[^"]*">)+/g, `<link rel="stylesheet" href="assets/app.css?v=${v}">`);
  h = h.replace(/assets\/app\.css\?v=[0-9a-f]+/g, `assets/app.css?v=${v}`);
  if (h !== o) fs.writeFileSync(f, h);
}
console.log('app.css', (css.length / 1024).toFixed(0) + ' KB', 'v=' + v, files.join(','));
