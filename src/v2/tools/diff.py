"""Compare two snap.py outputs. usage: diff.py A.json B.json [n_examples] [page_filter]"""
import json,sys,collections as C
a=json.load(open(sys.argv[1])); b=json.load(open(sys.argv[2]))
nex=int(sys.argv[3]) if len(sys.argv)>3 else 0; filt=sys.argv[4] if len(sys.argv)>4 else ''
NOISY=('A.mono','sideglow','invader','glow','SPAN.lb')
tot=0
for k in a:
  if filt and filt not in k: continue
  if k not in b: print('missing',k); continue
  A,B=a[k],b[k]; n=0; byp=C.Counter(); ex=[]
  for path,da in A.items():
    if any(x in da['_t'] for x in NOISY): continue
    db=B.get(path)
    if not db or db['_t']!=da['_t']: n+=1; byp['_struct']+=1; continue
    for q,v in da.items():
      if q in ('_t','opacity','transform'): continue
      if q=='_r' and db.get(q) and all(abs(x-y)<=2 for x,y in zip(v,db[q])): continue
      if isinstance(v,str) and db.get(q)==v.replace('/v15/','/v2/'): continue
      if db.get(q)!=v: n+=1; byp[q]+=1; ex.append((path,da['_t'][:40],q,v,db.get(q)))
  tot+=n; print(f"{k}: {n} diffs {dict(byp.most_common(8))}")
  for e in ex[:nex]: print('   ',e)
print('TOTAL',tot)
