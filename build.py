import json, re, html, sys
from weasyprint import HTML
CATS=[('Soups & Chili','soups'),('Main Dishes','mains'),('Breads & Breakfast','breads'),('Sides & Snacks','sides'),('Desserts','desserts')]
NBSP='\u00a0'
def fixmeta(s): return re.sub(r'\s+·\s+',NBSP+' ·'+NBSP+' ',s)
def fixdesc(s): return s.replace('</i> <i>',' ')
DATA=json.load(open('recipes.json'))['recipes']
recs=[dict(r) for r in DATA]
for n,r in enumerate(recs): r['id']=f'r{n+1}'
cats={c:[r for r in recs if r['cat']==c] for c,_ in CATS}
slug=dict(CATS)
def e(t): return html.escape(t,quote=False)
AZ=[r['title'] for r in sorted(recs,key=lambda r:r['sort'])]
byt={r['title']:r for r in recs}
CSS=open('style.css').read()
def labelsp(t): return e(t)
out=[]
A=out.append
total=len(recs)
A('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Family Recipes</title><style>'+CSS+'</style></head><body>')
A('<div id="nav"><a href="#contents">Contents</a><a href="#index">A–Z</a></div>')
# cover
A(f'<section class="cover"><div class="orn">❖</div><h1 class="ct">Family<br>Recipes</h1><div class="crule"></div><div class="sub">The Bennett Family Kitchen</div><div class="cnt">{total} RECIPES</div><a class="open" href="#contents">OPEN CONTENTS</a><div class="foot">Collected from Basecamp · November 2026</div></section>')
# contents
A('<section class="page" id="contents"><div class="lab">Contents</div><h1>Browse</h1>')
for c,sl in CATS:
    n=len(cats[c]); A(f'<a class="card" href="#cat-{sl}"><span class="ct1">{e(c)}</span><span class="ct2">{n} RECIPES</span></a>')
A('<a class="card" href="#index"><span class="ct1">A–Z Index</span><span class="ct2">EVERY RECIPE, ALPHABETICAL</span></a></section>')
for c,sl in CATS:
    A(f'<section class="page" id="cat-{sl}"><div class="lab">Category</div><h1>{e(c)}</h1><div class="rows">')
    for r in cats[c]: A(f'<a class="row" href="#{r["id"]}">{e(r["title"])}</a>')
    A('</div></section>')
A('<section class="page" id="index"><div class="lab">Index</div><h1>A – Z</h1><div class="rows az">')
for t in AZ: A(f'<a class="row" href="#{byt[t]["id"]}">{e(t)}</a>')
A('</div></section>')
for c,sl in CATS:
    lst=cats[c]
    for i,r in enumerate(lst):
        A(f'<section class="page recipe" id="{r["id"]}"><div class="lab">{e(c)}</div><div class="thead"><h1 class="rt">{e(r["title"])}</h1>')
        for m in r['meta']: A(f'<div class="meta">{fixmeta(m)}</div>')
        for dsc in r['desc']: A(f'<div class="desc">{fixdesc(dsc)}</div>')
        A('</div>')
        if r['ing']:
            A('<div class="sec">Ingredients</div>')
            ul=False
            for it in r['ing']:
                if it['t']=='h':
                    if ul: A('</ul>');ul=False
                    A(f'<div class="grp">{it["html"]}</div>')
                else:
                    if not ul: A('<ul class="ing">');ul=True
                    A(f'<li>{it["html"]}</li>')
            if ul: A('</ul>')
        if r['steps']:
            A('<div class="sec">Method</div>')
            n=0;ol=False
            for it in r['steps']:
                if it['t']=='h':
                    if ol: A('</ol>');ol=False
                    A(f'<div class="grp">{it["html"]}</div>');n=0
                else:
                    if not ol: A('<ol class="steps">');ol=True
                    n+=1
                    img=f'<div class="fig"><img src="{it["img"]}" style="width:{it["imgw"]}pt"></div>' if it.get('img') else ''
                    A(f'<li><span class="n">{n}</span>{it["html"]}{img}</li>')
            if ol: A('</ol>')
        if r['notes']:
            A('<div class="sec">Notes</div><ul class="notes">')
            for nt in r['notes']: A(f'<li>{nt}</li>')
            A('</ul>')
        for j in range(len(out)-1,-1,-1):
            if out[j].startswith('<li'):
                out[j]=out[j].replace('<li','<li class="keep"',1); break
        prev=f'<a class="pn" href="#{lst[i-1]["id"]}">‹ PREV</a>' if i>0 else '<span class="pn off">‹ PREV</span>'
        nxt=f'<a class="pn" href="#{lst[i+1]["id"]}">NEXT ›</a>' if i<len(lst)-1 else '<span class="pn off">NEXT ›</span>'
        A(f'<div class="pnrow">{prev}<a class="mid" href="#cat-{sl}">{e(c.upper())}</a>{nxt}</div></section>')
A('</body></html>')
open('book.html','w').write('\n'.join(out))
HTML('book.html',base_url='.').write_pdf(sys.argv[1] if len(sys.argv)>1 else 'out.pdf')
print('built',total)
