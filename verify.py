"""Checks for a rebuilt Family Recipes PDF.
usage: python3 verify.py new.pdf [previous.pdf]
Prints page count, link/bookmark counts, pages that hold only a PREV/NEXT row,
and (with previous.pdf) any words that were in the old book but are missing now."""
import sys, re, collections, warnings
warnings.filterwarnings('ignore')
import pypdf, fitz
new = sys.argv[1]; old = sys.argv[2] if len(sys.argv) > 2 else None
r = pypdf.PdfReader(new)
links = sum(1 for p in r.pages for a in (p.get('/Annots') or []) if '/Dest' in a.get_object() or '/D' in a.get_object().get('/A', {}))
print('pages', len(r.pages), '| internal links', links, '| top bookmarks', len(r.outline))
d = fitz.open(new)
for i, pg in enumerate(d):
    t = re.sub(r'\s+', ' ', pg.get_text()).strip()
    t = re.sub(r'CONTENTS A–Z|\d+$', '', t).strip()
    if i > 9 and re.fullmatch(r'(‹ PREV )?[A-Z &]+ (NEXT ›)?|‹ PREV [A-Z &]+ NEXT ›', t):
        print('WARNING: page', i + 1, 'holds only the PREV/NEXT row')
if old:
    def words(path):
        t = ' '.join(p.get_text() for p in fitz.open(path)[9:])
        t = re.sub(r'CONTENTS\s+A–Z|‹ PREV|NEXT ›', ' ', t)
        return collections.Counter(w for w in re.findall(r"[\w’'½¼¾⅓⅔⅛°″×–-]+", t) if len(w) > 1)
    a, b = words(old), words(new)
    miss = {k: v - b[k] for k, v in a.items() if b[k] < v}
    print('words missing vs previous:', miss or 'none')
