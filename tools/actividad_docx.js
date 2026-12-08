// Genera el Word de una actividad a partir del JSON de tools/actividad_docx.py
const fs = require('fs');
const d = require('docx');
const [, , entrada, salida] = process.argv;
const data = JSON.parse(fs.readFileSync(entrada, 'utf8'));

const FONT = 'Calibri', MONO = 'Courier New';
const ANCHO = 11906 - 2 * 1418; // A4 con márgenes de 2,5 cm

function runs(rs, extra = {}) {
  return rs.filter(r => r.text).map(r => new d.TextRun({
    text: r.text, bold: r.b || extra.bold, italics: r.i,
    font: r.code ? MONO : undefined, size: r.code ? 20 : undefined,
  }));
}
const soloNegrita = b => b.runs.length && b.runs.every(r => r.b || !r.text.trim());

let instancia = 0, enLista = false;
function bloques(bs) {
  const out = [];
  for (const b of bs) {
    if (b.t !== 'li') enLista = false;
    if (b.t === 'htitle') continue; // el título va aparte
    if (b.t === 'h3') { out.push(new d.Paragraph({ heading: d.HeadingLevel.HEADING_2, children: runs(b.runs) })); continue; }
    if (b.t === 'p') {
      if (!b.runs.some(r => r.text.trim())) continue;
      if (soloNegrita(b)) { out.push(new d.Paragraph({ heading: d.HeadingLevel.HEADING_2, children: runs(b.runs.map(r => ({ ...r, b: false }))) })); continue; }
      const entrega = (b.cls || '').includes('entrega');
      out.push(new d.Paragraph({ alignment: d.AlignmentType.JUSTIFIED, spacing: entrega ? { before: 240 } : undefined, children: runs(b.runs, { }) }));
      continue;
    }
    if (b.t === 'li') {
      if (!enLista) { instancia++; enLista = true; }
      const ref = b.kind === 'alpha' ? 'alfa' : b.kind === 'num' ? 'num' : 'vinetas';
      out.push(new d.Paragraph({ alignment: d.AlignmentType.JUSTIFIED, numbering: { reference: ref, level: Math.min(b.level, 1), instance: instancia }, children: runs(b.runs) }));
      continue;
    }
    if (b.t === 'code') {
      const lineas = b.text.replace(/^\n/, '').replace(/\n$/, '').split('\n');
      lineas.forEach((l, k) => out.push(new d.Paragraph({
        indent: { left: b.indent ? 720 : 0 }, spacing: { after: k === lineas.length - 1 ? 160 : 0, line: 240 },
        children: [new d.TextRun({ text: l, font: MONO, size: 18 })],
      })));
      enLista = b.indent > 0 && enLista;
      continue;
    }
    if (b.t === 'table') out.push(tabla(b), new d.Paragraph({ children: [] }));
  }
  return out;
}

function tabla(b) {
  const ncol = Math.max(...b.rows.map(r => r.length));
  const largo = Array(ncol).fill(4);
  b.rows.forEach(r => r.forEach((c, j) => { const n = c.runs.map(x => x.text).join('').length; largo[j] = Math.max(largo[j], Math.min(n, 45)); }));
  // columnas para rellenar (vacías salvo la cabecera): más anchas
  for (let j = 0; j < ncol; j++) if (b.rows.slice(1).every(r => !(r[j] && r[j].runs.some(x => x.text.trim())))) largo[j] = Math.max(largo[j], 18);
  const total = largo.reduce((a, x) => a + x, 0);
  let anchos = largo.map(x => Math.max(1000, Math.round(ANCHO * x / total)));
  const s = anchos.reduce((a, x) => a + x, 0); anchos[anchos.length - 1] += ANCHO - s;
  const borde = { style: d.BorderStyle.SINGLE, size: 4, color: '000000' };
  return new d.Table({
    width: { size: ANCHO, type: d.WidthType.DXA }, columnWidths: anchos,
    rows: b.rows.map((r, i) => new d.TableRow({
      tableHeader: i === 0, cantSplit: true,
      children: Array.from({ length: ncol }, (_, j) => {
        const c = r[j] || { runs: [], h: false };
        return new d.TableCell({
          width: { size: anchos[j], type: d.WidthType.DXA },
          borders: { top: borde, bottom: borde, left: borde, right: borde },
          margins: { top: 60, bottom: 60, left: 100, right: 100 },
          children: [new d.Paragraph({ keepNext: b.rows.length <= 15 && i < b.rows.length - 1, spacing: { after: 0 }, children: runs(c.runs, { bold: c.h }) })],
        });
      }),
    })),
  });
}

const titulo = (data.blocks.find(b => b.t === 'htitle') || { runs: [] }).runs.map(r => r.text).join('');
const cuerpo = [
  new d.Paragraph({ children: [new d.TextRun({ text: data.modulo, size: 18, color: '595959' })] }),
  new d.Paragraph({ heading: d.HeadingLevel.TITLE, children: [new d.TextRun(titulo.replace(/^Actividad \d+\.\s*/, ''))] }),
  new d.Paragraph({ spacing: { after: 240 }, children: [new d.TextRun({ text: data.subtitulo, size: 20, color: '595959' })] }),
  ...bloques(data.blocks),
];
if (data.chuleta_titulo) {
  enLista = false;
  cuerpo.push(new d.Paragraph({ heading: d.HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new d.TextRun(data.chuleta_titulo)] }));
  cuerpo.push(...bloques(data.chuleta));
}

const nivel = (fmt, txt) => [0, 1].map(l => ({ level: l, format: fmt, text: txt(l), alignment: d.AlignmentType.LEFT,
  style: { paragraph: { indent: { left: 720 * (l + 1), hanging: 360 } } } }));
const doc = new d.Document({
  creator: 'Departamento de Informática',
  styles: {
    default: { document: { run: { font: FONT, size: 22 }, paragraph: { spacing: { after: 120, line: 276 } } } },
    paragraphStyles: [
      { id: 'Title', name: 'Title', basedOn: 'Normal', next: 'Normal', run: { font: FONT, size: 40, bold: true }, paragraph: { spacing: { before: 120, after: 60 }, keepNext: true } },
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 32, bold: true, color: '1F3864' }, paragraph: { spacing: { before: 240, after: 120 }, keepNext: true, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 26, bold: true, color: '2F5496' }, paragraph: { spacing: { before: 240, after: 80 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [
    { reference: 'vinetas', levels: nivel(d.LevelFormat.BULLET, l => (l ? '◦' : '•')) },
    { reference: 'num', levels: nivel(d.LevelFormat.DECIMAL, l => `%${l + 1}.`) },
    { reference: 'alfa', levels: nivel(d.LevelFormat.LOWER_LETTER, l => `%${l + 1})`) },
  ] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1418, bottom: 1418, left: 1418, right: 1418 } } },
    footers: { default: new d.Footer({ children: [new d.Paragraph({ alignment: d.AlignmentType.RIGHT, children: [new d.TextRun({ children: [d.PageNumber.CURRENT], size: 18 })] })] }) },
    children: cuerpo,
  }],
});
d.Packer.toBuffer(doc).then(buf => { fs.writeFileSync(salida, buf); console.log('Word generado:', salida); });
