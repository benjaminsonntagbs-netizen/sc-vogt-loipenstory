"""Postet die Bilder eines Ordners als Instagram-Story, jedes höchstens einmal.
python posten.py --pruefen            Zugang testen
python posten.py storys/<ordner> URL  URL = öffentliche Adresse des Projektstands"""
import json, os, pathlib, sys, time, urllib.error, urllib.parse, urllib.request
API = os.environ.get('IG_API', 'https://graph.instagram.com/v27.0')
WARTEN = float(os.environ.get('IG_WARTEN', '5'))

def ruf(pfad, daten=None):
    a = urllib.request.Request(f'{API}/{pfad}', data=urllib.parse.urlencode(daten).encode() if daten else None,
                               headers={'Authorization': 'Bearer ' + os.environ['IG_TOKEN'].strip()})
    try:
        with urllib.request.urlopen(a, timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        raise SystemExit(f'Instagram meldet {e.code}: {e.read().decode(errors="replace")[:400]}')

def konto():
    d = ruf('me?fields=user_id,username')
    d = d['data'][0] if 'data' in d else d
    print('Verbunden mit @' + d['username']); return d['user_id']

def main():
    if not os.environ.get('IG_TOKEN', '').strip(): raise SystemExit('IG_TOKEN fehlt')
    ig = konto()
    if sys.argv[1] == '--pruefen': return
    ordner = pathlib.Path(sys.argv[1]); basis = sys.argv[2].rstrip('/')
    bilder = sorted(ordner.glob('story_*.jpg'), key=lambda p: int(p.stem.split('_')[1]))
    if not bilder: raise SystemExit('Keine Bilder in ' + str(ordner))
    datei = ordner / 'gepostet.json'
    stand = json.loads(datei.read_text()) if datei.exists() else {}
    def merke(n, w): stand[n] = w; datei.write_text(json.dumps(stand, indent=1))
    for b in bilder:
        if b.name in stand:
            print(b.name, 'übersprungen:', stand[b.name]); continue
        c = ruf(f'{ig}/media', {'media_type': 'STORIES', 'image_url': f'{basis}/storys/{ordner.name}/{b.name}'})['id']
        for _ in range(24):
            s = ruf(f'{c}?fields=status_code')['status_code']
            if s != 'IN_PROGRESS': break
            time.sleep(WARTEN)
        if s != 'FINISHED': raise SystemExit(f'{b.name}: Bild nicht angenommen ({s})')
        merke(b.name, 'unklar, bitte in Instagram nachsehen')   # Absturz ab hier darf nie doppelt posten
        merke(b.name, ruf(f'{ig}/media_publish', {'creation_id': c})['id'])
        print(b.name, 'gepostet')
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); main()
