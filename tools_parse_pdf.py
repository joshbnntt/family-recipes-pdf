import fitz, re, json, html, sys, subprocess
fitz.TOOLS.mupdf_display_errors(False)
d=fitz.open('/home/claude/dl/in.pdf')
# titles by category from contents pages 3-7 (pdf pages index 2..6)
CATS=['Soups & Chili','Main Dishes','Breads & Breakfast','Sides & Snacks','Desserts']
catmap={}
order=[]
for pn in range(2,7):
    lines=[l.strip() for l in d[pn].get_text().split('\n') if l.strip()]
    cat=None;ts=[]
    # first lines: CONTENTS, A–Z, CATEGORY, <cat>, then titles, then page number
    c=[l for l in lines if l in CATS][0]
    body=lines[lines.index(c)+1:]
    body=[b for b in body if not re.fullmatch(r'\d+',b)]
    for t in body: catmap[t]=c; order.append(t)
print(len(order),file=sys.stderr)
def esc(t): return html.escape(t,quote=False)
def span_html(s):
    t=esc(s['text']); f=s['font']
    if 'Bold' in f and 'Lora' in f: return '<b>'+t+'</b>'
    if 'Italic' in f and 'Lora' in f: return '<i>'+t+'</i>'
    return t
recs=[];cur=None;sec=None
img_out=[]
for pn in range(9,76):
    page=d[pn]
    items=[];markers=[];imgs=[]
    for b in page.get_text('dict')['blocks']:
        if b['type']==1:
            imgs.append(b);continue
        for l in b['lines']:
            for s in l['spans']:
                t=s['text']
                if not t.strip(): continue
                y=s['bbox'][1];x=s['bbox'][0]
                if y<45 or y>545: continue
                if 'Sans' in s['font'] and abs(s['size']-10.0)<0.1: continue  # nav buttons
                if t.strip()=='□': markers.append((y,'ing')); continue
                if t.strip()=='•' and x<70: markers.append((y,'note')); continue
                if 'Bold' in s['font'] and 'Sans' in s['font'] and re.fullmatch(r'\d+',t.strip()) and x<60: markers.append((y,'step')); continue
                items.append((y,x,s))
    # group into lines
    items.sort(key=lambda a:(round(a[0]),a[1]))
    # better grouping: cluster by y within 3
    lines=[]
    for it in sorted(items,key=lambda a:a[0]):
        if lines and abs(it[0]-lines[-1]['y'])<3.0:
            lines[-1]['spans'].append(it[2])
        else:
            lines.append({'y':it[0],'spans':[it[2]]})
    for l in lines:
        l['spans'].sort(key=lambda sp:sp['bbox'][0])
        l['x0']=l['spans'][0]['bbox'][0]; l['x1']=l['spans'][-1]['bbox'][2]
    # interleave images
    stream=[('L',l['y'],l) for l in lines]+[('I',b['bbox'][1],b) for b in imgs]
    stream.sort(key=lambda a:a[1])
    for kind,y,obj in stream:
        if kind=='I':
            xr=obj['number'] if 'number' in obj else None
            # extract image
            pix=obj
            ext=obj.get('ext','jpeg'); data=obj['image']
            fn=f'img_{len(img_out)}.{ext}'
            open('/home/claude/build/'+fn,'wb').write(data); img_out.append(fn)
            cur['steps'][-1]['img']=fn; cur['steps'][-1]['imgw']=round(obj['bbox'][2]-obj['bbox'][0],1)
            continue
        l=obj;s0=l['spans'][0];x0=l['x0'];f=s0['font']
        text=''.join(s['text'] for s in l['spans']).strip()
        h=''.join(span_html(s) for s in l['spans']).strip()
        # merge adjacent tags
        h=h.replace('</b><b>','').replace('</i><i>','')
        SEP=' '
        if cur is not None and cur.get('_lx1') is not None and cur['_lx1']<335 and cur.get('_ltxt','')[-1:] in '.:!?)”"' : SEP='<br>'
        _x1=max(sp['bbox'][2] for sp in l['spans'])
        if 'Semi-Bold' in f and abs(s0['size']-22)<0.5:
            title_part=text
            if cur and cur.get('_ttl_open') and abs(y-cur['_ty'])<40:
                cur['title']+=' '+title_part; cur['_ty']=y
            else:
                cur={'title':title_part,'_ttl_open':True,'_ty':y,'meta':[],'desc':[],'ing':[],'steps':[],'notes':[]};recs.append(cur);sec='intro'
            continue
        if cur is None: continue
        cur['_ttl_open']=False
        if 'Sans' in f and abs(s0['size']-9.5)<0.1: continue
        if 'Sans-3-Bold' in f and abs(s0['size']-10.5)<0.1 and text in('INGREDIENTS','METHOD','NOTES'):
            sec=text;continue
        if 'Sans-3-Bold' in f and abs(s0['size']-11.5)<0.1 and x0<60:
            (cur['ing'] if sec=='INGREDIENTS' else cur['steps']).append({'t':'h','html':h});continue
        m=[mk for mk in markers if abs(mk[0]-y)<4]
        if sec=='intro':
            if 'Sans' in f: 
                if cur['meta'] and cur.get('_lastintro')=='meta': cur['meta'][-1]+=' '+h
                else: cur['meta'].append(h)
                cur['_lastintro']='meta'
            else:
                if cur['desc'] and cur.get('_lastintro')=='desc': cur['desc'][-1]+=' '+h
                else: cur['desc'].append(h)
                cur['_lastintro']='desc'
        elif sec=='INGREDIENTS':
            if any(k=='ing' for _,k in m): cur['ing'].append({'t':'i','html':h})
            else: cur['ing'][-1]['html']+=' '+h
        elif sec=='METHOD':
            if any(k=='step' for _,k in m): cur['steps'].append({'t':'s','html':h})
            else:
                if not cur['steps'] or cur['steps'][-1]['t']!='s': print('ODD',cur['title'],h,file=sys.stderr);cur['steps'].append({'t':'s','html':h})
                else: cur['steps'][-1]['html']+=SEP+h
        elif sec=='NOTES':
            if any(k=='note' for _,k in m): cur['notes'].append(h)
            else: cur['notes'][-1]+=SEP+h
        cur['_lx1']=_x1; cur['_ltxt']=text
for r in recs:
    for k in('_lx1','_ltxt','_ttl_open','_ty','_lastintro'): r.pop(k,None)
    assert r['title'] in catmap,(r['title'])
    r['cat']=catmap[r['title']]
print(len(recs),[r['title'] for r in recs if r['title'] not in order],file=sys.stderr)
print([t for t in order if t not in [r['title'] for r in recs]],file=sys.stderr)
json.dump(recs,open('recipes.json','w'),ensure_ascii=False,indent=1)
for r in recs:
    print(r['cat'][:5],'|',r['title'],'| meta',r['meta'],'| desc',[x[:40] for x in r['desc']],'| ing',len(r['ing']),'steps',sum(1 for s in r['steps'] if s['t']=='s'),'h',sum(1 for s in r['steps'] if s['t']=='h'),'notes',len(r['notes']))
