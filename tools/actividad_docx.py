"""Extrae una actividad (y una chuleta de Recursos) del material web y la pasa a JSON
para que tools/actividad_docx.js genere el Word.

Uso:
  python3 tools/actividad_docx.py <pagina.html> <punto> "<Actividad N.>" "<h3 de la chuleta o ''>" \
      "<subtítulo>" <salida.docx>
"""
import json, re, subprocess, sys
from html.parser import HTMLParser
from pathlib import Path

pagina, punto, actividad, chuleta, subtitulo, salida = sys.argv[1:7]
t = Path(pagina).read_text(encoding="utf-8")
ini = t.index(f'id="p-{punto}"'); fin = t.index('</section>', ini); panel = t[ini:fin]
h4 = panel.index(f"<h4>{actividad}")
a_ini = panel.rfind('<div class="actividad">', 0, h4)
sig = panel.find('<div class="actividad">', h4)
bloque = panel[a_ini:(sig if sig != -1 else len(panel))]
bloque = re.sub(r'<p class="pdf">.*?</p>', '', bloque, flags=re.S)
bloque = re.sub(r'\s*\(pestaña Recursos\)', '', bloque)
bloque = re.sub(r'<a href="#recursos">([^<]*)</a> de la pestaña Recursos', r'<i>\1</i> del final de este documento', bloque)
bloque = re.sub(r'En la pestaña <a href="#recursos">Recursos</a>', 'Al final de este documento', bloque)
chu = ''
if chuleta:
    rec = t[t.index('id="p-recursos"'):]
    c = rec.index(f"<h3>{chuleta}</h3>")
    chu = rec[c:rec.index('<h3>', c + 5)]


class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.blocks = []; s.cur = None; s.fmt = []; s.lst = []; s.table = None; s.row = None; s.cell = None; s.pre = None; s.skip = 0
    def runs(s):
        return s.cell if s.cell is not None else s.cur
    def start_par(s, tipo, **kw):
        s.cur = {"t": tipo, "runs": [], **kw}; s.blocks.append(s.cur)
    def handle_starttag(s, tag, a):
        a = dict(a)
        if tag == 'pre':
            s.pre = {"t": "code", "text": "", "indent": len(s.lst)}; s.blocks.append(s.pre); return
        if s.pre is not None: return
        if tag in ('h3', 'h4'): s.start_par('h' + ('title' if tag == 'h4' else '3'))
        elif tag == 'p': s.start_par('p', cls=a.get('class', ''))
        elif tag in ('ul', 'ol'): s.lst.append('alpha' if 'casos' in (a.get('class') or '') else ('num' if tag == 'ol' else 'bullet'))
        elif tag == 'li': s.start_par('li', kind=s.lst[-1], level=len(s.lst) - 1)
        elif tag == 'table': s.table = {"t": "table", "rows": []}; s.blocks.append(s.table)
        elif tag == 'tr': s.row = []; s.table['rows'].append(s.row)
        elif tag in ('td', 'th'): s.cell = []; s.row.append({"h": tag == 'th', "runs": s.cell})
        elif tag in ('b', 'strong', 'i', 'em', 'code'): s.fmt.append({'strong': 'b', 'em': 'i'}.get(tag, tag))
        elif tag == 'br': s.text('\n')
    def handle_endtag(s, tag):
        if tag == 'pre': s.pre = None; return
        if s.pre is not None: return
        if tag in ('ul', 'ol'): s.lst.pop(); s.cur = None
        elif tag in ('td', 'th'): s.cell = None
        elif tag == 'table': s.table = None
        elif tag in ('p', 'h3', 'h4', 'li'): s.cur = None
        elif tag in ('b', 'strong', 'i', 'em', 'code') and s.fmt: s.fmt.pop()
    def text(s, d):
        tgt = s.runs()
        if tgt is None:
            if not d.strip(): return
            s.start_par('p', cls=''); tgt = s.cur
        lst = tgt if isinstance(tgt, list) else tgt['runs']
        lst.append({"text": d, "b": 'b' in s.fmt, "i": 'i' in s.fmt, "code": 'code' in s.fmt})
    def handle_data(s, d):
        if s.pre is not None: s.pre['text'] += d; return
        d = re.sub(r'\s+', ' ', d)
        if d: s.text(d)

p = P(); p.feed(bloque); blocks = p.blocks
p2 = P(); p2.feed(re.sub(r'<h3>.*?</h3>', '', chu, count=1, flags=re.S).replace('<h4>', '<h3>').replace('</h4>', '</h3>')); chu_blocks = p2.blocks
# limpiar espacios al principio y final de cada párrafo
def clean(runs):
    if runs: runs[0]['text'] = runs[0]['text'].lstrip(); runs[-1]['text'] = runs[-1]['text'].rstrip()
for b in blocks + chu_blocks:
    if 'runs' in b: clean(b['runs'])
    if b['t'] == 'table':
        for r in b['rows']:
            for c in r: clean(c['runs'])
data = {"modulo": "Módulo 5165. Metodología DevOps: preparación de entornos de despliegue",
        "subtitulo": subtitulo, "blocks": blocks, "chuleta_titulo": chuleta, "chuleta": chu_blocks}
Path('/tmp/actividad.json').write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
subprocess.run(['node', str(Path(__file__).with_name('actividad_docx.js')), '/tmp/actividad.json', salida], check=True)
