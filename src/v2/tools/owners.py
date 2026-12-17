"""Trouve, dans le CSS hérité, les déclarations qui ne servent qu'à des éléments dont le socle possède la propriété.
Sortie : tools/owned.json = liste de [media, selecteur, propriété longue] à retirer du CSS hérité (appliquée par codemod.mjs).
usage: owners.py SITE_DIR"""
import json, sys, asyncio
from playwright.async_api import async_playwright
site=sys.argv[1]
PAGES="index.html,about.html,assets-os.html,assets-os-v2.html,contact.html,work.html,fr/index.html,fr/assets-os-v2.html,assetsos.html,styleguide.html".split(',')
JS=r"""()=>{
const BOOST=':not(#_):not(#__)';
const STATE=/:(hover|focus|focus-visible|focus-within|active|checked|target|disabled)|::?(before|after|placeholder|selection|marker|-webkit|-moz)/;
const rules=[];const walk=(list,media)=>{for(const r of list){if(r.type===1)rules.push([media,r]);else if(r.cssRules&&r.type!==7)walk(r.cssRules,r.media?media+'@'+r.media.mediaText:r.conditionText?media+'@'+r.conditionText:media);}};
for(const s of document.styleSheets){try{if((s.href||'').includes('app.css'))walk(s.cssRules,'')}catch(e){}}
const owned=new Map();
for(const [m,r] of rules){if(!r.selectorText.includes(BOOST))continue;if(m&&!matchMedia(m.slice(1).split('@').join(') and (').replace(/^/,'')).matches){}
  const active=!m||m.slice(1).split('@').every(q=>matchMedia(q).matches);if(!active)continue;
  let els;try{els=document.querySelectorAll(r.selectorText.split(BOOST).join(''))}catch(e){continue}
  const props=[...r.style];for(const e of els){if(!owned.has(e))owned.set(e,new Set());props.forEach(p=>owned.get(e).add(p))}}
const out={};
for(const [m,r] of rules){if(r.selectorText.includes(BOOST)||r.selectorText.startsWith(':root'))continue;
  if(STATE.test(r.selectorText))continue;
  const active=!m||m.slice(1).split('@').every(q=>matchMedia(q).matches);
  let els;try{els=document.querySelectorAll(r.selectorText)}catch(e){continue}
  for(const p of r.style){const k=m+'|'+r.selectorText+'|'+p;const o=out[k]||(out[k]={own:0,shared:0,active:0});
    if(active)o.active=1;
    for(const e of els){const s=owned.get(e);if(s&&s.has(p))o.own++;else o.shared++;}}}
return out}"""
async def main():
  agg={}
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    for w in (1440,900,390):
      ctx=await b.new_context(viewport={"width":w,"height":900},reduced_motion="reduce"); pg=await ctx.new_page()
      for name in PAGES:
        await pg.goto(f"http://127.0.0.1:8765/{site}/{name}",wait_until="networkidle",timeout=45000); await pg.wait_for_timeout(800)
        for k,v in (await pg.evaluate(JS)).items():
          a=agg.setdefault(k,{"own":0,"shared":0})
          # une règle de media inactive à cette largeur ne compte que là où elle est active
          if v["active"]: a["own"]+=v["own"]; a["shared"]+=v["shared"]
      await ctx.close()
    await b.close()
  rm=[k.split('|') for k,v in agg.items() if v["own"]>0 and v["shared"]==0]
  json.dump(rm,open("owned.json","w"),indent=0)
  print(len(rm),"déclarations héritées possédées par le socle")
asyncio.run(main())
