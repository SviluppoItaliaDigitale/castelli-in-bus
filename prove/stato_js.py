"""Fa calcolare gli stati a www/stati.js, lo stesso codice dell'app: cosi' gli script della notte e l'app si provano insieme."""
import json, os, subprocess
QUI = os.path.dirname(os.path.abspath(__file__))
JS = """const fs = require('fs'), vm = require('vm'), q = JSON.parse(fs.readFileSync(0, 'utf8')), S = vm.runInNewContext(fs.readFileSync(process.argv[1], 'utf8') + ';STATI');
const c = S.apri(q.c, q.l); if (!c) { console.error('calendario rifiutato'); process.exit(1); } console.log(JSON.stringify(q.l.map((_, i) => S.stato(c, c.di[i], q.g)?.s ?? null)));"""
def stati(l, c, giorno):
    r = subprocess.run(['node', '-e', JS, os.path.join(QUI, '..', 'www', 'stati.js')], input=json.dumps(dict(l=l, c=c, g=giorno)), capture_output=True, text=True)
    if r.returncode: raise AssertionError(r.stderr[-2000:])
    return json.loads(r.stdout)
