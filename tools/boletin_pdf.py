"""Genera el PDF descargable de un boletín de prácticas a partir del material web.

Uso:
  python3 tools/boletin_pdf.py <pagina.html> <id del punto> "<título de la actividad>" \
      "<h3 de Recursos con la chuleta>" <salida.pdf> "<título del documento>"

Ejemplo:
  python3 tools/boletin_pdf.py ra5.html p1 "Actividad 1." \
      "Docker, Podman, registro y Compose" assets/ra5/boletin-punto1.pdf \
      "Unidad 5 · Punto 1. Herramientas del despliegue en contenedores"
"""
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

pagina, punto, actividad, chuleta, salida, titulo = sys.argv[1:7]
t = Path(pagina).read_text(encoding="utf-8")

# Panel del punto
ini = t.index(f'id="p-{punto}"')
fin = t.index('</section>', ini)
panel = t[ini:fin]

# Bloque de la actividad (desde su <div class="actividad"> hasta el siguiente)
h4 = panel.index(f"<h4>{actividad}")
a_ini = panel.rfind('<div class="actividad">', 0, h4)
sig = panel.find('<div class="actividad">', h4)
a_fin = sig if sig != -1 else len(panel)
bloque = panel[a_ini:a_fin].strip()
bloque = re.sub(r'<p class="pdf">.*?</p>', '', bloque, flags=re.S)  # el propio enlace al PDF
bloque = re.sub(r'\s*\(pestaña Recursos\)', '', bloque)
bloque = re.sub(r'<a href="#recursos">([^<]*)</a> de la pestaña Recursos', r'<i>\1</i> del final de este boletín', bloque)
bloque = re.sub(r'<a href="(?!http)[^"]*">([^<]*)</a>', r'\1', bloque)
entrega = re.search(r'<p class="entrega">(.*?)</p>', bloque, flags=re.S)
bloque = re.sub(r'<p class="entrega">.*?</p>', '', bloque, flags=re.S).strip()
if bloque.endswith('</div>'):
    bloque = bloque[: -len('</div>')]

# Chuleta de Recursos
rec = t[t.index('id="p-recursos"'):]
c_ini = rec.index(f"<h3>{chuleta}</h3>")
c_fin = rec.index('<h3>', c_ini + 5)
tabla = rec[c_ini:c_fin].replace(f"<h3>{chuleta}</h3>", "").replace("<h4>", "<h3>").replace("</h4>", "</h3>")

css = """
@page { size: A4; margin: 18mm 17mm 18mm 17mm; }
body { font-family: Inter, sans-serif; font-size: 10.5pt; line-height: 1.5; color: #1a1a1a; }
.cabecera { font-size: 8.5pt; color: #555; border-bottom: 1px solid #ccc; padding-bottom: 4px; margin-bottom: 14px; }
h1 { font-size: 17pt; margin: 0 0 4px; color: #000; }
h2 { font-size: 13pt; margin: 26px 0 8px; color: #000; break-after: avoid; padding-top: 10px; border-top: 2px solid #ccc; }
h4 { display: none; } h3 { font-size: 11pt; margin: 12px 0 6px; color: #000; } pre { background:#f2f2f2; padding:6px 8px; border-radius:4px; font-size:8.8pt; white-space:pre-wrap; } pre code { background:none; padding:0 }
p, li { text-align: justify; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 8.8pt; background: #f2f2f2; padding: 0 3px; border-radius: 3px; }
ol.casos { list-style: none; counter-reset: c; padding: 0; }
ol.casos > li { counter-increment: c; position: relative; padding: 8px 10px 8px 40px; margin: 0 0 8px;
  border: 1px solid #ddd; border-radius: 6px; break-inside: avoid; }
ol.casos > li::before { content: counter(c, lower-alpha) ")"; position: absolute; left: 12px; top: 8px; font-weight: 700; }
.nota { border-left: 3px solid #999; padding: 2px 10px; margin: 10px 0; background: #f7f7f7; }
table { border-collapse: collapse; width: 100%; font-size: 8.8pt; }
th, td { border: 1px solid #ccc; padding: 4px 6px; text-align: left; vertical-align: top; }
th { background: #eee; }
tr { break-inside: avoid; } table, pre, .tabla { break-inside: avoid; } h3, p:has(> b:only-child) { break-after: avoid; }
.entrega { margin-top: 14px; padding: 8px 10px; border: 1px solid #ccc; border-radius: 6px; }
.respuestas { margin-top: 6px; }
"""
html = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="cabecera">Módulo 5165. Metodología DevOps: preparación de entornos de despliegue · Curso de especialización en Despliegue de productos software en contenedores</div>
<h1>{re.sub('<[^>]+>', '', panel[h4:panel.index('</h4>', h4)]).replace(actividad, '').strip()}</h1>
<p class="cabecera" style="border:0;margin:0 0 10px">{titulo}</p>
{bloque}
{f'<div class="entrega"><b>Entrega.</b> {entrega.group(1).replace("Entrega en Aules: ", "En Aules: ")}</div>' if entrega else ''}
<h2>{chuleta}</h2>
{tabla}
</body></html>"""

Path("/tmp/boletin.html").write_text(html, encoding="utf-8")
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page()
    pg.goto("file:///tmp/boletin.html")
    pg.pdf(path=salida, format="A4", print_background=True, prefer_css_page_size=True,
           display_header_footer=True, header_template="<span></span>",
           footer_template='<div style="font-size:8px;width:100%;text-align:center;color:#777"><span class="pageNumber"></span> / <span class="totalPages"></span></div>',
           margin={"top": "18mm", "bottom": "18mm", "left": "17mm", "right": "17mm"})
    b.close()
print("PDF generado:", salida)
