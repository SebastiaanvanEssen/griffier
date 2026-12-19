#!/usr/bin/env python3
"""Zet één concept-bericht om in een Griffier-bericht en laat het door de poort lopen.
Gebruik: python3 -I publiceer.py <concept.md>
Het concept bevat alleen frontmatter met: titel, ecli, variant (A of B). Daaronder de tekst van het bericht.
Alle andere metadata (instantie, datums, bron-url) haalt dit script zelf uit de bron bij rechtspraak.nl.
Geslaagd: schrijft content/<slug>.md en bronnen/<slug>.json en meldt OK (exit 0). Afgekeurd: schrijft niets, toont redenen (exit 1)."""
import sys,re,os,json,unicodedata,urllib.request,urllib.parse,datetime as dt
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo
R=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,R)
import checks
B="https://data.rechtspraak.nl";RS="{http://www.rechtspraak.nl/schema/rechtspraak-1.0}"
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"griffier/1.0"}),timeout=90).read()
def txt(e): return " ".join("".join(e.itertext()).split()) if e is not None else ""
def slug(s):
    s=unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+","-",s).strip("-")[:70]
def bron(ecli):
    root=ET.fromstring(get(f"{B}/uitspraken/content?id={urllib.parse.quote(ecli)}"))
    u=next(root.iter(RS+"uitspraak"),None)
    if u is None: u=next(root.iter(RS+"conclusie"),None)
    f=lambda n: next((x.text for x in root.iter() if x.tag.endswith("}"+n) and x.text),"")
    sub=" ".join(x.text for x in root.iter() if x.tag.endswith("}subject") and x.text)
    return {"ecli":ecli,"uitspraakdatum":f("date"),"issued":f("issued"),"instantie":f("creator"),"rechtsgebied":sub,"tekst":txt(u)}
AB="https://www.acm.nl/nl/publicaties/"
def acm(url):
    """Haalt een ACM-publicatie op. Brontekst = hoofdtekst tot 'Gerelateerde onderwerpen' (zonder gerelateerde lijst) + publicatiekenmerken."""
    import html as H
    h=get(url).decode("utf8","replace")
    h=re.sub(r"<script.*?</script>|<style.*?</style>|<nav.*?</nav>|<header.*?</header>|<footer.*?</footer>","",h,flags=re.S|re.I)
    m=re.search(r"<main.*?</main>",h,flags=re.S|re.I)
    t=" ".join(H.unescape(re.sub(r"<[^>]+>"," ",m.group(0) if m else h)).split())
    d=re.search(r"Publicatiedatum (\d{2})-(\d{2})-(\d{4})",t)
    if not d: return None
    iso=f"{d.group(3)}-{d.group(2)}-{d.group(1)}"
    kern=re.split(r"Gerelateerde onderwerpen|Meer in deze zaak|Publicatie kenmerken",t)[0].strip()
    z=re.search(r"Zaaknummer: (\S+)",t); b=re.search(r"Beslisdatum (\d{2}-\d{2}-\d{4})",t)
    kern+=f" Publicatiedatum: {d.group(1)}-{d.group(2)}-{d.group(3)}."
    if z: kern+=f" Zaaknummer: {z.group(1)}."
    if b: kern+=f" Beslisdatum: {b.group(1)}."
    return {"ecli":"ACM:"+url.rsplit("/",1)[1],"uitspraakdatum":iso,"issued":iso,"instantie":"Autoriteit Consument & Markt","rechtsgebied":"toezicht","tekst":kern}
def main(p):
    t=open(p,encoding="utf8").read(); m=re.match(r"---\n(.*?)\n---\n(.*)",t,re.S)
    if not m: print("AFGEKEURD: concept mist frontmatter"); return 1
    c={}
    for l in m.group(1).split("\n"):
        k,_,v=l.partition(":"); c[k.strip()]=v.strip()
    tekst=m.group(2).strip(); ecli=c.get("ecli",""); titel=c.get("titel",""); burl=c.get("bron_url","")
    if burl.startswith(AB):
        if not re.fullmatch(re.escape(AB)+r"[a-z0-9-]+",burl): print("AFGEKEURD: ongeldige ACM-url"); return 1
        ecli="ACM:"+burl.rsplit("/",1)[1]
    if not (re.fullmatch(r"ECLI:NL:[A-Z]+:\d{4}:\d+",ecli) or re.fullmatch(r"ACM:[a-z0-9-]+",ecli)) or not titel or c.get("variant") not in ("A","B") or not tekst:
        print("AFGEKEURD: concept mist een geldige ecli, titel, variant (A/B) of tekst"); return 1
    for f in os.listdir(f"{R}/content"):
        if f.endswith(".md") and re.search(r"^ecli: "+re.escape(ecli)+"$",open(f"{R}/content/{f}",encoding="utf8").read(),re.M):
            print(f"OVERGESLAGEN: {ecli} staat al op de site"); return 2
    s=acm(burl) if ecli.startswith("ACM:") else bron(ecli)
    if s is None: print("AFGEKEURD: ACM-pagina niet leesbaar"); return 1
    if not s["tekst"]: print("AFGEKEURD: brontekst niet beschikbaar"); return 1
    sub=s["rechtsgebied"]; rg="toezicht" if ecli.startswith("ACM:") else "straf" if re.search(r"strafrecht",sub,re.I) else ("bestuur" if re.search(r"bestuursrecht|belasting",sub,re.I) else "civiel")
    sl=slug(titel); vandaag=dt.datetime.now(ZoneInfo("Europe/Amsterdam")).date().isoformat()
    eerste=re.split(r"(?<=[.!?])\s",tekst)[0].replace("\n"," ")
    fm=f"""---
titel: {titel}
slug: {sl}
ecli: {ecli}
instantie: {s['instantie'] or 'Rechtbank'}
uitspraakdatum: {s['uitspraakdatum']}
bron_gepubliceerd: {s['issued'] or s['uitspraakdatum']}
bron_url: {burl if ecli.startswith('ACM:') else 'https://uitspraken.rechtspraak.nl/details?id='+ecli}
gepubliceerd_op: {vandaag}
{'backfill: true'+chr(10) if c.get('backfill')=='true' else ''}{'prioriteit: '+c['prioriteit']+chr(10) if c.get('prioriteit') in ('1','2','3','4','5') else ''}variant: {c['variant']}
rechtsgebied: {rg}
status: gepubliceerd
samenvatting: {eerste[:200]}
---
"""
    tmp=f"/tmp/griffier-{sl}"; os.makedirs(tmp,exist_ok=True)
    open(f"{tmp}/a.md","w",encoding="utf8").write(fm+tekst+"\n"); json.dump([s],open(f"{tmp}/b.json","w",encoding="utf8"),ensure_ascii=False)
    F=checks.main(f"{tmp}/a.md",f"{tmp}/b.json")
    if F:
        print("AFGEKEURD:"); [print(" -",x) for x in F]; return 1
    open(f"{R}/content/{sl}.md","w",encoding="utf8").write(fm+tekst+"\n"); json.dump([s],open(f"{R}/bronnen/{sl}.json","w",encoding="utf8"),ensure_ascii=False)
    print(f"OK: {sl} gepubliceerd in content/ (nog committen en pushen)"); return 0
if __name__=="__main__":
    if sys.argv[1]=="--bron" and sys.argv[2].startswith(AB):
        x=acm(sys.argv[2]); print(f"ID: {x['ecli']}\nPublicatiedatum: {x['uitspraakdatum']}\nWoorden: {len(x['tekst'].split())}\n\n{x['tekst']}"); sys.exit(0)
    if sys.argv[1]=="--bron":
        x=bron(sys.argv[2]); print(f"ECLI: {x['ecli']}\nInstantie: {x['instantie']}\nUitspraakdatum: {x['uitspraakdatum']}\nGepubliceerd door de rechtbank: {x['issued']}\nWoorden: {len(x['tekst'].split())}\n\n{x['tekst']}"); sys.exit(0)
    sys.exit(main(sys.argv[1]))
