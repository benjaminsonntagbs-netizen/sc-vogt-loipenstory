"""Story-Design des SC Vogt Langlauf (1080 x 1920)."""
import html,pathlib,subprocess,tempfile
from PIL import Image
R=pathlib.Path(__file__).resolve().parent
EDGE=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
CSS='''*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;position:relative;overflow:hidden;font-family:Bahnschrift,sans-serif;color:#fff}
.bg{position:absolute;inset:0;width:1080px;height:1920px}
.head{position:absolute;left:90px;right:90px;top:262px}
.k{font-size:42px;font-weight:600;margin-bottom:18px}
h1{font-size:118px;line-height:.98;font-weight:700;letter-spacing:-3px}
.bib{position:absolute;left:90px;width:900px;bottom:350px;background:#fff;color:#14233a;border-radius:14px;overflow:hidden;box-shadow:0 18px 50px #0b1a3055}
.bar{background:#d3122a;color:#fff;height:92px;display:flex;align-items:center;justify-content:center;font-size:42px;font-weight:700}
.red .bar{background:#14233a}
.bib i{position:absolute;width:26px;height:26px;border-radius:50%;background:#14233a;box-shadow:inset 0 0 0 5px #c9d2dd}
.num{font-size:240px;line-height:1;font-weight:700;text-align:center;letter-spacing:-6px;padding-top:34px}
.txt{font-size:43px;line-height:1.32;padding:12px 64px 0;text-align:center}
.web{font-size:38px;font-weight:700;text-align:center;padding:26px 0 44px;color:#d3122a}
.ex{position:absolute;right:90px;top:266px;font-size:32px;font-weight:700;background:#ffd23c;color:#14233a;padding:8px 18px;border-radius:6px}'''
def tracks(snow,groove):
    s=f'<path d="M0 1010 Q540 940 1080 1010V1920H0Z" fill="{snow}"/>'
    for a,b in((-330,-250),(-150,-70),(70,150),(250,330)):
        s+=f'<path d="M{540+a*.09} 975L{540+b*.09} 975L{540+b*2.2} 1920L{540+a*2.2} 1920Z" fill="{groove}"/>'
    return s
svg=lambda x:f'<svg class="bg" viewBox="0 0 1080 1920">{x}</svg>'
photo='<img class="bg" src="assets/loipe_story.jpg"><div class="bg" style="background:linear-gradient(#0d2f63cc,#0d2f6388 28%,#0d2f6300 42%)"></div>'
red=svg('<rect width="1080" height="1920" fill="#d3122a"/>'+tracks('#f4f7fb','#cfd9e6'))

def bild(ziel,foto,oben,titel,datum,text,groesse=43):
    e=html.escape
    loch=''.join(f'<i style="{x}:32px;{y}"></i>' for x in('left','right') for y in('top:33px','bottom:32px'))
    seite=f'<!doctype html><html lang="de"><meta charset="utf-8"><base href="{R.as_uri()}/"><style>{CSS}</style><body class="{"" if foto else "red"}">{photo if foto else red}<div class="head"><div class="k">{e(oben)}</div><h1>{e(titel)}</h1></div><div class="bib"><div class="bar">SC Vogt Langlauf</div>{loch}<div class="num">{e(datum)}</div><div class="txt" style="font-size:{groesse}px">{e(text)}</div><div class="web">sc-vogt.de</div></div></body></html>'
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as u:
        p=pathlib.Path(u)/'s.html'; png=pathlib.Path(u)/'s.png'; p.write_text(seite,encoding='utf-8')
        subprocess.run([EDGE,'--headless=new','--disable-gpu','--hide-scrollbars','--no-first-run','--force-device-scale-factor=1',f'--user-data-dir={u}/p','--window-size=1080,1920',f'--screenshot={png}',p.as_uri()],timeout=45,capture_output=True,check=True)
        with Image.open(png) as im:
            if im.size!=(1080,1920): raise RuntimeError(f'Bildgroesse {im.size}')
            im.convert('RGB').save(ziel,quality=93)
