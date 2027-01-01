#!/usr/bin/env python3
"""Una zona che stanotte non si riesce a preparare non deve sparire dall'app: questo script riprende dal sito la copia pubblicata la notte prima
(fermate, orari dei giorni gia' calcolati, tracciati, luoghi) e la rimette fra i file da pubblicare. I giorni che la copia non ha mancano:
li' l'app dice che i mezzi locali non si scaricano e mostra treni e linee nazionali. Fermate e orari vengono dalla stessa pubblicazione, quindi
vanno d'accordo fra loro. La griglia delle zone la rimette zone.py, che ricorda dove passano i mezzi di ogni zona (stato/celle-ZONA.json).
Uso: tieni_zona.py cartella_di_lavoro ZONA giorno [giorno...]   (esce con 1 se la copia non c'e' o e' rotta)"""
import gzip, json, os, shutil, sys, time, urllib.request
SITO = os.environ.get('SITO', 'https://sviluppoitaliadigitale.github.io/castelli-in-bus'); UA = {'User-Agent': 'italia-mobilita (aggiornamento orari; github.com/SviluppoItaliaDigitale/castelli-in-bus)'}
def prendi(u):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=180).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            if i == 2: raise
        except Exception:
            if i == 2: raise
        time.sleep(5)
def tieni(D, Z, giorni):
    T = f'{D}/tieni-{Z}'; shutil.rmtree(T, ignore_errors=True); os.makedirs(T)
    def salva(nome, u, bin_):
        b = prendi(f'{SITO}/{u}')
        if b is None: return False
        gzip.decompress(b) if bin_ else json.loads(b)          # il file deve essere intero: gzip per gli orari, JSON per il resto
        open(f'{T}/{nome}', 'wb').write(b); return True
    if not salva(f'{Z}-fermate.bin', f'dati/{Z}-fermate.bin', True) or not salva(f'luoghi-{Z}.json', f'luoghi-{Z}.json', False): return 0
    n = sum(salva(f'{Z}-o-{g}.bin', f'dati/{Z}-o-{g}.bin', True) for g in giorni)
    if not n: return 0
    salva(f'{Z}-calendari.json', f'dati/{Z}-calendari.json', False)   # se non c'e' (copia di una versione di prima) la zona resta, senza gli stati delle fermate
    for k in range(8): salva(f'{Z}-tracciati-{k}.json', f'dati/{Z}-tracciati-{k}.json', False)
    os.makedirs(f'{D}/zone/dati', exist_ok=True)
    for f in os.listdir(T): shutil.copyfile(f'{T}/{f}', f'{D}/zone/{f}' if f.startswith('luoghi-') else f'{D}/zone/dati/{f}')
    open(f'{D}/zone-tenute.txt', 'a').write(Z + '\n'); return n
if __name__ == '__main__':
    D, Z, *giorni = sys.argv[1:]
    try: n = tieni(D, Z, giorni)
    except Exception as e: print(f'zona {Z}: copia pubblicata non ripresa:', str(e)[:160]); sys.exit(1)
    if not n: print(f'zona {Z}: sul sito non c\'e\' una copia da tenere'); sys.exit(1)
    print(f'zona {Z}: resta la copia pubblicata la notte prima ({n} giorni su {len(giorni)})')
