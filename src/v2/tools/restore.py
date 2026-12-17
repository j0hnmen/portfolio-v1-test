"""Trouve quels !important retirés causent des écarts de rendu et les ajoute à keep-important.json.
usage: restore.py BASE.json NEW.json"""
import json, sys, asyncio, collections as C
from playwright.async_api import async_playwright
base=json.load(open(sys.argv[1])); new=json.load(open(sys.argv[2]))
man=[m for m in json.load(open('important-manifest.json')) if not m['kept']]
FAM={'padding-top':['padding','padding-top','padding-block','padding-block-start'],'padding-bottom':['padding','padding-bottom','padding-block','padding-block-end'],
'padding-left':['padding','padding-left','padding-inline','padding-inline-start'],'padding-right':['padding','padding-right','padding-inline','padding-inline-end'],
'margin-top':['margin','margin-top','margin-block','margin-block-start','inset'],'margin-bottom':['margin','margin-bottom','margin-block','margin-block-end'],
'margin-left':['margin','margin-left','margin-inline','margin-inline-start'],'margin-right':['margin','margin-right','margin-inline','margin-inline-end'],
'font-size':['font','font-size'],'font-family':['font','font-family'],'font-weight':['font','font-weight'],'line-height':['font','line-height'],'letter-spacing':['letter-spacing'],
'text-transform':['text-transform'],'color':['color'],'background-color':['background','background-color'],'background-image':['background','background-image'],
'border-top-left-radius':['border-radius','border-top-left-radius'],'border-top-width':['border','border-top','border-width','border-top-width','border-style'],
'border-top-color':['border','border-top','border-color','border-top-color'],'box-shadow':['box-shadow'],'gap':['gap','row-gap','column-gap','grid-gap'],
'display':['display'],'position':['position'],'max-width':['max-width'],'width':['width','min-width','max-width','inline-size','flex','flex-basis','aspect-ratio','inset','left','right'],
'height':['height','min-height','max-height','block-size','aspect-ratio','inset','top','bottom'],'_r':['top','left','right','bottom','inset','transform','translate','width','height','min-height','margin','margin-top','grid-template-columns','flex','justify-content','align-items']}
diffs=C.defaultdict(list)
for k,A in base.items():
  B=new.get(k,{})
  for p,da in A.items():
    if any(x in da['_t'] for x in ('A.mono','sideglow','invader','glow','SPAN.lb')): continue
    db=B.get(p)
    if not db: continue
    for q,v in da.items():
      if q in('_t','opacity','transform'): continue
      if q=='_r':
        if all(abs(x-y)<=2 for x,y in zip(v,db[q])): continue
      elif db.get(q)==v: continue
      diffs[k].append((p,q))
print('pages with diffs',{k:len(v) for k,v in diffs.items()})
JS="""([items,man])=>{const res=new Set();const strip=s=>s.replace(/::?(before|after|placeholder|marker|selection|-webkit-[\\w-]+)/g,'');
const byPath=p=>{let e=document.body;for(const i of p.split('/').slice(1)){e=e&&e.children[+i]}return e};
for(const [p,fam] of items){const el=byPath(p);if(!el)continue;for(const m of man){if(!fam.includes(m.prop))continue;let ok=false;try{ok=el.matches(strip(m.sel))}catch(e){}
 if(ok){if(m.media){try{if(!matchMedia(m.media.replace(/^media /,'')).matches)continue}catch(e){}} res.add(m.id)}}}return [...res]}"""
async def main():
  keep=set(json.load(open('keep-important.json'))) if __import__('os').path.exists('keep-important.json') else set()
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    for k,items in diffs.items():
      name,w=k.split('@'); w=int(w)
      ctx=await b.new_context(viewport={"width":w,"height":900 if w>500 else 844},reduced_motion="reduce"); pg=await ctx.new_page()
      await pg.goto(f"http://127.0.0.1:8765/v2/{name}",wait_until="networkidle"); await pg.wait_for_timeout(1000)
      H=await pg.evaluate("document.documentElement.scrollHeight")
      for yy in range(0,H,700): await pg.evaluate(f"scrollTo(0,{yy})"); await pg.wait_for_timeout(50)
      await pg.evaluate("scrollTo(0,0)"); await pg.wait_for_timeout(300)
      # remonter aussi aux parents pour les écarts de position (_r)
      its=[]
      for (pp,q) in items:
        its.append([pp,FAM.get(q,[q])])
        if q in ('font-size','font-family','font-weight','line-height','letter-spacing','color','text-transform'):
          parts=pp.split('/')
          for j in range(1,min(10,len(parts))): its.append(['/'.join(parts[:-j]),FAM.get(q,[q])])
        if q in ('width','height','max-width','margin-top','gap','display'):
          parts=pp.split('/')
          for j in range(1,min(3,len(parts))): its.append(['/'.join(parts[:-j]),FAM['_r']+FAM.get(q,[q])+['display','grid-template-columns','flex-direction','padding','gap','font','font-size']])
        if q=='_r':
          parts=pp.split('/')
          for j in range(1,min(4,len(parts))): its.append(['/'.join(parts[:-j]),FAM['_r']])
      ids=await pg.evaluate(JS,[its,man]); keep|=set(ids); print(k,len(items),'->',len(ids))
      await ctx.close()
    await b.close()
  json.dump(sorted(keep),open('keep-important.json','w')); print('keep total',len(keep))
asyncio.run(main())
