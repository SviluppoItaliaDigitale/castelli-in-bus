// Trasforma il GTFS unito nei file giornalieri letti dal motore minotor (MIT) dentro l'app.
// Uso: node genera_orari.mjs unito.zip cartella AAAA-MM-GG numero_giorni
import { GtfsParser, StraightLineTransferGenerator } from 'minotor/parser';
import fs from 'node:fs'; import zlib from 'node:zlib';
const [, , zip, out, dal, n] = process.argv; fs.mkdirSync(out, { recursive: true });
const [y, m, d] = dal.split('-').map(Number); const giorni = [];
for (let i = 0; i < +n; i++) {
  const g = new Date(y, m - 1, d + i), id = `${g.getFullYear()}-${String(g.getMonth()+1).padStart(2,'0')}-${String(g.getDate()).padStart(2,'0')}`;
  const p = new GtfsParser(zip, undefined, new StraightLineTransferGenerator({ maxDistanceMeters: 450 }));
  const t0 = Date.now(), tt = await p.parseTimetable(g), st = await p.parseStops();
  const a = tt.serialize(), b = st.serialize(), za = zlib.gzipSync(a, { level: 9 }), zb = zlib.gzipSync(b, { level: 9 });
  fs.writeFileSync(`${out}/o-${id}.bin`, za); fs.writeFileSync(`${out}/f-${id}.bin`, zb);
  giorni.push(id); console.log(id, a.length, za.length, b.length, zb.length, zlib.brotliCompressSync(a).length, Date.now() - t0 + 'ms');
}
fs.writeFileSync(`${out}/giorni.json`, JSON.stringify(giorni));
