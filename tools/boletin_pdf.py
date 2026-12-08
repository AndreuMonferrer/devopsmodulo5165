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
@page { size: A4; margin: 25.4mm; }
body { font-family: Arial, 'Liberation Sans', sans-serif; font-size: 11pt; line-height: 1.15; color: #000; }
.cabecera { font-size: 9pt; color: #666; margin-bottom: 14pt; }
h1 { font-size: 20pt; font-weight: 400; margin: 0 0 6pt; color: #000; }
h2 { font-size: 16pt; font-weight: 400; margin: 20pt 0 6pt; color: #000; break-after: avoid; }
h3 { font-size: 14pt; font-weight: 400; margin: 16pt 0 4pt; color: #434343; break-after: avoid; }
h4 { display: none; }
p { margin: 0 0 8pt; text-align: justify; }
li { margin: 0 0 3pt; text-align: justify; }
ul, ol { margin: 0 0 8pt; padding-left: 26pt; }
code, pre { font-family: 'Courier New', 'Liberation Mono', monospace; font-size: 10pt; }
pre { margin: 4pt 0 10pt; white-space: pre; text-align: left; font-size: 9pt; }
ol.casos { list-style: lower-alpha; }
.nota { margin: 8pt 0; }
table { border-collapse: collapse; width: 100%; font-size: 11pt; margin: 4pt 0 10pt; }
th, td { border: 1px solid #000; padding: 5pt; text-align: left; vertical-align: top; font-weight: 400; }
th { font-weight: 700; }
tr { break-inside: avoid; } table, pre { break-inside: avoid; } p:has(> b:only-child) { break-after: avoid; }
.entrega { margin-top: 10pt; }
"""
html = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><style>{css}</style></head><body>
<div class="cabecera">Módulo 5165. Metodología DevOps: preparación de entornos de despliegue · Curso de especialización en Despliegue de productos software en contenedores</div>
<h1>{re.sub('<[^>]+>', '', panel[h4:panel.index('</h4>', h4)]).replace(actividad, '').strip()}</h1>
<p class="cabecera">{titulo}</p>
{bloque}
{f'<p class="entrega"><b>Entrega.</b> {entrega.group(1).replace("Entrega en Aules: ", "En Aules: ")}</p>' if entrega else ''}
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
           footer_template='<div style="font-family:Arial,sans-serif;font-size:9px;width:100%;text-align:right;padding-right:25mm;color:#000"><span class="pageNumber"></span></div>',
           margin={"top": "25.4mm", "bottom": "25.4mm", "left": "25.4mm", "right": "25.4mm"})
    b.close()
print("PDF generado:", salida)
