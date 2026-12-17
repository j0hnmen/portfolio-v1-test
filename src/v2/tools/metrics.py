"""Metrics from a snap.py json: tailles, couleurs, bords gauches des titres, boutons."""
import json,sys,collections as C
d=json.load(open(sys.argv[1]))
SKIP=('svg','path','g','use','rect','circle','line','defs','mask','I.','polyline','ellipse','text','tspan','IMG','CANVAS','VIDEO')
for w in ('1440','390'):
  fs=C.Counter(); col=C.Counter(); lx=C.Counter(); btn=set()
  for k,v in d.items():
    if not k.endswith('@'+w): continue
    for p,e in v.items():
      t=e['_t']
      if e['_r'][2]<=0 or e['_r'][3]<=0 or t.split('.')[0] in SKIP or t.startswith(SKIP): continue
      if t.split('.')[0] in ('P','SPAN','A','H1','H2','H3','H4','LI','B','SMALL','EM','STRONG','BUTTON','SUMMARY','LABEL','DIV'):
        fs[round(float(e['font-size'][:-2]))]+=1; col[e['color']]+=1
      if t.split('.')[0] in ('H1','H2') or '.eb' in t: lx[e['_r'][0]]+=1
      if t.split('.')[0] in('A','BUTTON') and e['background-color']!='rgba(0, 0, 0, 0)' and 30<=e['_r'][3]<=90 and e['border-top-left-radius'] in('999px','50%'):
        btn.add((e['_r'][3],e['font-size']))
  print(f"== {w}: {len(fs)} tailles {sorted(fs)}\n   {len(col)} couleurs; titres/sur-titres bords gauches {sorted(lx.items())}\n   boutons (h,fs) {sorted(btn)}")
