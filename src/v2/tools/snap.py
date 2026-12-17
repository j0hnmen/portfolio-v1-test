"""Snapshot computed styles of every element. usage: snap.py SITE_DIR OUT.json [pages] [widths]"""
import json, sys, asyncio
from playwright.async_api import async_playwright
site=sys.argv[1]; out=sys.argv[2]
PAGES=(sys.argv[3] if len(sys.argv)>3 and sys.argv[3] else "index.html,about.html,assets-os.html,assets-os-v2.html,contact.html,work.html,fr/index.html,fr/assets-os-v2.html").split(',')
WIDTHS=[int(x) for x in (sys.argv[4] if len(sys.argv)>4 and sys.argv[4] else "1440,390").split(',')]
PROPS=["font-size","font-family","font-weight","line-height","letter-spacing","text-transform","color","background-color","background-image","padding-top","padding-right","padding-bottom","padding-left","margin-top","margin-right","margin-bottom","margin-left","border-top-left-radius","border-top-width","border-top-color","box-shadow","gap","display","position","max-width","width","height","opacity","transform"]
JS="""(props)=>{const o={};let i=0;const walk=(e,p)=>{const k=p;const s=getComputedStyle(e);const r=e.getBoundingClientRect();const d={};for(const q of props)d[q]=s.getPropertyValue(q);d._r=[Math.round(r.left),Math.round(r.top+scrollY),Math.round(r.width),Math.round(r.height)];d._t=e.tagName+(e.className&&typeof e.className=='string'?'.'+e.className.trim().split(/\\s+/).slice(0,3).join('.'):'');o[k]=d;let j=0;for(const c of e.children){walk(c,p+'/'+(j++))}};walk(document.body,'b');return o}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--no-sandbox"])
    res={}
    for w in WIDTHS:
      ctx=await b.new_context(viewport={"width":w,"height":900 if w>500 else 844},reduced_motion="reduce")
      pg=await ctx.new_page()
      for name in PAGES:
        await pg.goto(f"http://127.0.0.1:8765/{site}/{name}",wait_until="networkidle",timeout=45000)
        await pg.wait_for_timeout(1200)
        H=await pg.evaluate("document.documentElement.scrollHeight")
        for yy in range(0,H,700):
          await pg.evaluate(f"scrollTo(0,{yy})"); await pg.wait_for_timeout(60)
        await pg.evaluate("scrollTo(0,0)"); await pg.wait_for_timeout(500)
        await pg.add_style_tag(content="*,*::before,*::after{transition:none!important;animation:none!important}")
        await pg.wait_for_timeout(200)
        res[f"{name}@{w}"]=await pg.evaluate(JS,PROPS)
        if len(sys.argv)>5: await pg.screenshot(path=f"{sys.argv[5]}/{name.replace('/','_')}_{w}.jpg",full_page=True,type="jpeg",quality=50)
      await ctx.close()
    await b.close()
  json.dump(res,open(out,"w"))
asyncio.run(main())
