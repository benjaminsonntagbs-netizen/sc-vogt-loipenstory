"""Prüft den Loipenbericht des SC Vogt und erstellt nur bei einem neuen Bericht Story-Bilder.
Postet nichts. Aufruf: python loipenstory.py [--vorschau] [--datei seite.html] [--ordner ziel]
Exitcode: 0 = in Ordnung, 2 = Seite nicht lesbar oder Aufbau geändert (keine Story, Stand bleibt)."""
import argparse, datetime, time, hashlib, html, json, pathlib, re, subprocess, sys, tempfile, urllib.request
from PIL import Image, ImageFont
import build_design as design

URL = 'https://www.sc-vogt.de/langlauf.html'
START = 'Loipenbericht Vogt und News'
ENDE = 'Flutlicht täglich'          # ab hier steht der immer gleiche Standardtext
SCHRIFT = r'C:\Windows\Fonts\bahnschrift.ttf'

class Pruefen(Exception): pass

def lade(datei):
    if datei: return pathlib.Path(datei).read_text(encoding='utf-8')
    anfrage = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0 (Loipenbericht-Pruefung)'})
    for versuch in range(3):
        try:
            with urllib.request.urlopen(anfrage, timeout=20) as r: return r.read().decode('utf-8')
        except OSError:
            if versuch == 2: raise
            time.sleep(10)

def lies(seite):
    m = re.search(r'<h1>\s*' + START + r'\s*</h1>.*?<div class="rte">(.*?)</div>', seite, re.S)
    if not m: raise Pruefen('Abschnitt "%s" nicht gefunden' % START)
    t = re.sub(r'(?i)<br\s*/?>|</(p|h\d|li)>', '\n', m[1])
    t = html.unescape(re.sub(r'<[^>]+>', '', t)).replace('\u00ad', '')
    zeilen = [z for z in (re.sub(r'\s+', ' ', z).strip() for z in t.split('\n')) if z]
    ende = next((i for i, z in enumerate(zeilen) if z.startswith(ENDE)), None)
    if ende is None: raise Pruefen('Standardtext "%s" nicht gefunden' % ENDE)
    zeilen = zeilen[:ende]
    if not zeilen: raise Pruefen('Loipenbericht ist leer')
    datum = 'Neu'
    d = re.match(r'(\d{1,2})\.\s?(\d{1,2})\.(\s?\d{4}|\d{2})?\s*:?\s*', zeilen[0])
    if d:
        datum = f'{int(d[1])}.{int(d[2])}.'
        zeilen[0] = zeilen[0][d.end():]
    zeilen = [z for z in zeilen if z]
    if not zeilen: raise Pruefen('Bericht enthält nur ein Datum')
    return datum, zeilen

def kennung(datum, zeilen):
    return hashlib.sha256('\n'.join([datum] + zeilen).encode()).hexdigest()

def ist_gespurt(text):
    """Loipenfoto nur, wenn es eindeutig dasteht. Im Zweifel die neutrale rote Vorlage."""
    for satz in re.split(r'(?<=[.!?])\s+', text):
        if re.search(r'\bgespurt\b', satz, re.I) and not re.search(
            r'\b(sobald|wenn|falls|nicht|noch|kein\w*|leider|gesperrt|wird|werden|morgen|haben seht)\b', satz, re.I):
            return not re.search(r'\b(gesperrt|nicht (mehr )?(gespurt|laufbar)|geschlossen)\b', text, re.I)
    return False

def umbruch(text, groesse, breite=750):
    f = ImageFont.truetype(SCHRIFT, groesse); zeilen = ['']
    for w in text.split():
        neu = (zeilen[-1] + ' ' + w).strip()
        if f.getlength(neu) * 1.04 > breite and zeilen[-1]: zeilen.append(w)
        else: zeilen[-1] = neu
    return zeilen

def seiten(text):
    """Nie kürzen: Was nicht auf eine Karte passt, kommt auf die nächste."""
    if len(umbruch(text, 43)) <= 6: return [text], 43
    if len(umbruch(text, 38)) <= 7: return [text], 38
    ergebnis = ['']
    for satz in re.split(r'(?<=[.!?])\s+', text):
        teile = umbruch(satz, 38)
        for stueck in ([satz] if len(teile) <= 7 else [' '.join(teile[i:i+7]) for i in range(0, len(teile), 7)]):
            neu = (ergebnis[-1] + ' ' + stueck).strip()
            if ergebnis[-1] and len(umbruch(neu, 38)) > 7: ergebnis.append(stueck)
            else: ergebnis[-1] = neu
    return ergebnis, 38

def erstelle(datum, zeilen, ordner):
    inhalt = [z for z in zeilen if not re.match(r'(Liebe\b.*,$|Hallo\b.*,$|(Sportliche|Viele|Liebe|Herzliche) Grüße)', z)] or zeilen
    voll = ' '.join(inhalt)
    titel = 'Neuer Loipenbericht'
    s = re.split(r'(?<=[!.])\s+', voll, maxsplit=1)
    if len(s) == 2 and len(s[0]) <= 45 and max(map(len, s[0].split())) <= 15: titel, voll = s
    karten, groesse = seiten(voll)
    ordner.mkdir(parents=True, exist_ok=True)
    foto = ist_gespurt(' '.join(inhalt)); dateien = []
    for i, k in enumerate(karten, 1):
        ziel = ordner / f'story_{i}.jpg'
        zusatz = f' · Teil {i} von {len(karten)}' if len(karten) > 1 else ''
        design.bild(ziel, foto, 'Loipenbericht Vogt' + zusatz, titel, datum, k, groesse)
        dateien.append(ziel)
    (ordner / 'bericht.txt').write_text('\n'.join([datum] + zeilen), encoding='utf-8')
    return dateien

def main():
    a = argparse.ArgumentParser()
    a.add_argument('--vorschau', action='store_true'); a.add_argument('--datei')
    a.add_argument('--ordner', default=str(pathlib.Path(__file__).resolve().parent / 'daten'))
    o = a.parse_args(); basis = pathlib.Path(o.ordner); basis.mkdir(parents=True, exist_ok=True)
    jetzt = datetime.datetime.now(); stand = basis / 'stand.json'
    def melde(t):
        print(t)
    try: datum, zeilen = lies(lade(o.datei))
    except (Pruefen, OSError, UnicodeDecodeError) as e:
        melde(f'BITTE PRÜFEN: {e}'); return 2
    if o.vorschau:
        d = erstelle(datum, zeilen, basis / 'vorschau'); melde(f'Vorschau: {len(d)} Bild(er)'); return 0
    k = kennung(datum, zeilen)
    bekannt = json.loads(stand.read_text(encoding='utf-8')) if stand.exists() else None
    if bekannt is None: melde(f'Erster Lauf: Bericht vom {datum} gemerkt, keine Story'); bekannt = []
    elif k in bekannt: melde('Nichts Neues, keine Story'); return 0
    else:
        ziel = basis.parent / 'storys' / f'{jetzt:%Y-%m-%d_%H%M%S}'
        d = erstelle(datum, zeilen, ziel); melde(f'NEUER BERICHT {datum}: {len(d)} Story-Bild(er) in {ziel.name}')
    neu = stand.with_suffix('.tmp'); neu.write_text(json.dumps(bekannt + [k]), encoding='utf-8'); neu.replace(stand)
    return 0

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); sys.exit(main())
