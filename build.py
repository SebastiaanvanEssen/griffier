#!/usr/bin/env python3
"""Statische generator voor griffier.eu. Geen afhankelijkheden.
Gebruik: python3 build.py   -> schrijft dist/
Noodknop: bestand OFFLINE in de root -> alleen een onderhoudspagina.
Beveiliging: publiceren (indexeerbaar) kan pas als site.json colofon_ingevuld=true heeft."""
import json,html,re,os,sys,shutil,datetime as dt,glob
R=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,R); S=json.load(open(f"{R}/site.json",encoding="utf8"))
D=f"{R}/dist"; e=html.escape
LOGO='<svg class="mark" viewBox="0 0 40 40" width="40" height="40" role="img" aria-label="Griffier"><rect width="40" height="40" rx="9" fill="var(--navy)"/><rect x="9" y="19" width="5" height="12" rx="1" fill="#fff"/><rect x="17.5" y="14" width="5" height="17" rx="1" fill="#fff"/><rect x="26" y="8" width="5" height="23" rx="1" fill="#fff"/><rect x="7" y="33" width="26" height="2.2" rx="1.1" fill="var(--brass)"/></svg>'
FAV="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'%3E%3Crect width='40' height='40' rx='9' fill='%230c2d48'/%3E%3Crect x='9' y='19' width='5' height='12' rx='1' fill='%23fff'/%3E%3Crect x='17.5' y='14' width='5' height='17' rx='1' fill='%23fff'/%3E%3Crect x='26' y='8' width='5' height='23' rx='1' fill='%23fff'/%3E%3Crect x='7' y='33' width='26' height='2.2' rx='1.1' fill='%23b8893b'/%3E%3C/svg%3E"
CSS=""":root{--paper:#faf8f3;--ink:#1b1b1b;--muted:#5d5a52;--rule:#d9d3c4;--navy:#0c2d48;--brass:#b8893b;--link:#0c4a7a;--chip:#efe9d8}
@media(prefers-color-scheme:dark){:root{--paper:#14181d;--ink:#ece8de;--muted:#a39e90;--rule:#2d333b;--navy:#274f73;--brass:#d2a553;--link:#8fbbe0;--chip:#232a32}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{background:var(--paper);color:var(--ink);font:18px/1.65 "Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Georgia,serif;max-width:44rem;margin:0 auto;padding:0 1.25rem 2rem}
header{display:flex;align-items:center;gap:.8rem;padding:1.6rem 0 1.1rem;border-bottom:3px double var(--rule);margin-bottom:2rem}
header a{text-decoration:none;color:var(--ink);display:flex;align-items:center;gap:.7rem}
.mark{flex:none}
.word{font:700 2rem/1 "Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;letter-spacing:.01em;color:var(--ink)}
.tag{font:600 .68rem/1.2 system-ui,-apple-system,"Segoe UI",sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin-left:auto;text-align:right}
h1,h2{font-family:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;line-height:1.2;color:var(--ink)}
h1{font-size:2rem;margin:.4rem 0 1rem;letter-spacing:-.01em}
h2{font-size:1.15rem;margin:2.4rem 0 .6rem;padding-bottom:.35rem;border-bottom:1px solid var(--rule);color:var(--navy);text-transform:uppercase;letter-spacing:.08em;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;font-weight:700;font-size:.85rem}
@media(prefers-color-scheme:dark){h2{color:var(--brass)}}
a{color:var(--link);text-underline-offset:.18em}
main ul{list-style:none;padding:0;margin:0}main li{padding:.7rem 0;border-bottom:1px solid var(--rule)}main li a{font-size:1.08rem;font-weight:600;text-decoration:none;color:var(--ink)}main li a:hover{color:var(--link);text-decoration:underline}
main li .meta{display:block;margin-top:.15rem}
.meta{color:var(--muted);font:.82rem/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
.label{display:inline-block;background:var(--chip);border-left:3px solid var(--brass);padding:.15rem .6rem;font:600 .72rem system-ui,sans-serif;letter-spacing:.04em;color:var(--muted)}
table{border-collapse:collapse;width:100%}td,th{border:1px solid var(--rule);padding:.35rem .6rem;font:14px system-ui,sans-serif;text-align:left}
footer{margin-top:3.5rem;border-top:3px double var(--rule);padding-top:1rem;font:.82rem/1.6 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--muted)}
.hero{position:relative;overflow:hidden;border-radius:10px;background:linear-gradient(135deg,var(--navy),#071b2c);height:11rem;margin:0 0 1.4rem}
.hero>svg{position:absolute;inset:0;width:100%;height:100%}
.herotxt{position:absolute;left:1.2rem;top:1.1rem;display:flex;gap:.8rem;align-items:center;color:#fff;font:700 .78rem/1.35 system-ui,sans-serif;letter-spacing:.14em;text-transform:uppercase}
.herotxt small{font-weight:500;letter-spacing:.06em;text-transform:none;font-size:.9rem;opacity:.85}
.foto{margin:0 0 1.4rem}.foto img{width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-radius:10px;display:block}.foto.contain img{object-fit:contain;background:#f4efd2}.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}.cats{display:flex;flex-wrap:wrap;gap:.5rem;margin:-.9rem 0 1.8rem}.cats a{font:600 .8rem system-ui,-apple-system,"Segoe UI",sans-serif;letter-spacing:.04em;text-decoration:none;color:var(--ink);background:var(--chip);border:1px solid var(--rule);border-radius:999px;padding:.3rem .9rem}.cats a:hover{border-color:var(--brass);color:var(--link)}.catlink{font:600 .72rem system-ui,sans-serif;margin-left:.5rem}.cover{margin:0 0 2.2rem}.cover .hero,.cover .foto{margin:0 0 .4rem}.coverimg{display:block}h2.covertitel{font:700 1.7rem/1.2 "Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;text-transform:none;letter-spacing:-.01em;border:0;padding:0;margin:.3rem 0 .5rem;color:var(--ink)}h2.covertitel a{color:var(--ink);text-decoration:none}h2.covertitel a:hover{text-decoration:underline}.coverintro{margin:0;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.credit{font:.72rem system-ui,sans-serif;color:var(--muted);margin-top:.3rem}
main li{display:flex;gap:.9rem;align-items:flex-start}
.thumb{flex:none;width:2.6rem;height:2.6rem;border-radius:8px;background:var(--navy);display:flex;align-items:center;justify-content:center;margin-top:.15rem}
@media(max-width:34rem){body{font-size:17px}.tag{display:none}h1{font-size:1.65rem}.word{font-size:1.7rem}}"""
CATS=[("civiel","civiel","Civiel recht"),("bestuursrecht","bestuur","Bestuursrecht"),("strafrecht","straf","Strafrecht"),("toezicht","toezicht","Toezicht")]
NAV='<nav class="cats" aria-label="Rubrieken"><a href="/">Alles</a>'+"".join(f'<a href="/{s}/">{n}</a>' for s,_,n in CATS)+'</nav>'
def categorie(fm):
    return fm.get("rechtsgebied","civiel")
def catlink(fm):
    g=categorie(fm); s,_,n=next(c for c in CATS if c[1]==g); return f'<a class="catlink" href="/{s}/">{n}</a>'
def page(titel,body,noindex,canon="",desc=""):
    robots='<meta name="robots" content="noindex,nofollow">' if noindex else ""
    c=f'<link rel="canonical" href="{S["domein"]}{canon}">' if canon and not noindex else ""
    return f'''<!doctype html><html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(titel)} | {S["naam"]}</title><meta name="description" content="{e(desc or S["omschrijving"])}">{robots}{c}<meta name="color-scheme" content="light dark"><link rel="icon" href="{FAV}"><link rel="alternate" type="application/rss+xml" href="/rss.xml"><style>{CSS}</style></head><body><header><a href="/" aria-label="{S["naam"]}, naar de voorpagina">{LOGO}<span class="word">{S["naam"]}</span></a><span class="tag">Rechtspraak met<br>een financiële blik</span></header>{NAV}<main>{body}</main><footer><a href="/colofon/">Colofon</a> · <a href="/melden/">Fout of verzoek melden</a> · <a href="/rss.xml">RSS</a><br>Alle berichten op deze site zijn automatisch gemaakt uit openbare uitspraken en besluiten en kunnen fouten bevatten. De uitspraak of het besluit zelf is leidend.</footer></body></html>'''
def md(t):
    out=[];tab=[]
    def flush():
        nonlocal tab
        if tab:
            rows=[r for r in tab if not re.match(r"^\|[\s:|-]+\|$",r)]
            h="<table>"+"".join("<tr>"+"".join(f"<{'th' if i==0 else 'td'}>{inl(c.strip())}</{'th' if i==0 else 'td'}>" for c in r.strip("|").split("|"))+"</tr>" for i,r in enumerate(rows))+"</table>"
            out.append(h);tab=[]
    for l in t.split("\n"):
        if l.startswith("|"): tab.append(l);continue
        flush()
        if l.startswith("## "): out.append(f"<h2>{inl(l[3:])}</h2>")
        elif l.strip(): out.append(f"<p>{inl(l)}</p>")
    flush();return "\n".join(out)
def inl(s):
    s=e(s);s=re.sub(r"\*\*(.+?)\*\*",r"<strong>\1</strong>",s);return re.sub(r"\[(.+?)\]\((https?://[^)\s]+)\)",r'<a href="\2" rel="noopener">\1</a>',s)
def load(p):
    t=open(p,encoding="utf8").read();m=re.match(r"---\n(.*?)\n---\n(.*)",t,re.S);fm={}
    for l in m.group(1).split("\n"):
        k,_,v=l.partition(":");fm[k.strip()]=v.strip()
    return fm,m.group(2).strip()
def w(path,txt):
    os.makedirs(os.path.dirname(f"{D}/{path}"),exist_ok=True);open(f"{D}/{path}","w",encoding="utf8").write(txt)
if os.path.exists(D): shutil.rmtree(D)
os.makedirs(D)
if os.path.exists(f"{R}/OFFLINE"):
    w("index.html",page("Tijdelijk offline","<h1>Tijdelijk offline</h1><p>Deze site is tijdelijk niet beschikbaar.</p>",True));w("robots.txt","User-agent: *\nDisallow: /\n");print("OFFLINE-modus");raise SystemExit

import hashlib
ICON={"civiel":'<path d="M12 3v17M6 20h12M4 7h16M4 7l-2.5 6a3 3 0 0 0 5 0zM20 7l-2.5 6a3 3 0 0 0 5 0z"/>',"bestuur":'<path d="M3 10l9-6 9 6M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18"/>',"toezicht":'<path d="M4 20h16M6 20V9l6-5 6 5v11M9 20v-6h6v6M12 9.5v.01"/>',"straf":'<path d="M13.5 4.5l6 6-3 3-6-6zM12 12L4 20M3 21h9"/>'}
GEBIED={"civiel":"Civiel recht","bestuur":"Bestuursrecht","straf":"Strafrecht","toezicht":"Toezicht · ACM"}
def icon(g,sz,col="#fff"): return f'<svg viewBox="0 0 24 24" width="{sz}" height="{sz}" fill="none" stroke="{col}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON.get(g,ICON["civiel"])}</svg>'
def bars(slug):
    h=hashlib.md5(slug.encode()).digest(); n=14; out=""
    for i in range(n):
        v=30+(h[i]%70)+i*4; v=min(v,150); out+=f'<rect x="{20+i*52}" y="{190-v}" width="34" height="{v}" rx="3" fill="#fff" fill-opacity="{.05+.012*i:.3f}"/>'
    return out
def hero(fm,credit=True):
    g=fm.get("rechtsgebied","civiel"); foto=BEELDEN.get(fm["instantie"])
    if foto:
        c=f'<figcaption class="credit">{e(foto.get("label","Foto"))}: {e(foto["auteur"])}, <a href="{e(foto["bron"])}" rel="noopener">{e(foto["licentie"])}</a></figcaption>'
        return f'<figure class="foto{" contain" if foto.get("contain") else ""}"><img src="/beeld/{e(foto["bestand"])}" alt="{e(foto["alt"])}"{(' style="background:'+e(foto["achtergrond"])+'"') if re.fullmatch(r"#[0-9a-fA-F]{6}",foto.get("achtergrond","")) else ""}>{c if credit else ""}</figure>'
    return f'<div class="hero"><svg viewBox="0 0 760 190" preserveAspectRatio="xMidYMax slice" aria-hidden="true">{bars(fm["slug"])}<rect x="0" y="186" width="760" height="4" fill="var(--brass)"/></svg><div class="herotxt">{icon(g,34)}<span>{GEBIED.get(g,"")}<br><small>{e(fm["instantie"])}</small></span></div></div>'
def credit_line(fm):
    foto=BEELDEN.get(fm["instantie"])
    return f'<p class="credit">{e(foto.get("label","Foto"))}: {e(foto["auteur"])}, <a href="{e(foto["bron"])}" rel="noopener">{e(foto["licentie"])}</a></p>' if foto else ""
def thumb(fm):
    g=fm.get("rechtsgebied","civiel"); return f'<span class="thumb">{icon(g,24)}</span>'
BEELDEN={}
if os.path.exists(f"{R}/beelden.json"): BEELDEN=json.load(open(f"{R}/beelden.json",encoding="utf8"))
if os.path.isdir(f"{R}/beeld"): shutil.copytree(f"{R}/beeld",f"{D}/beeld")
noindex=not(S["publiek"] and S["colofon_ingevuld"])
arts=[]
MAANDEN="januari februari maart april mei juni juli augustus september oktober november december".split()
def nl(d):
    try: y,m,dd=d.split("-"); return f"{int(dd)} {MAANDEN[int(m)-1]} {y}"
    except Exception: return d
for p in sorted(glob.glob(f"{R}/content/*.md")):
    fm,b=load(p)
    if fm.get("status")!="gepubliceerd": continue
    # fail-closed: alleen berichten die (opnieuw) door de poort komen worden gebouwd
    import checks as _c
    try: _f=_c.main(p,f"{R}/bronnen/{os.path.basename(p)[:-3]}.json")
    except Exception as _e: _f=[f"poort kon niet draaien: {_e}"]
    if _f: print(f"GEBLOKKEERD door poort: {os.path.basename(p)}: {'; '.join(_f)[:200]}"); continue
    arts.append((fm,b))
arts.sort(key=lambda x:(x[0]["uitspraakdatum"],x[0]["bron_gepubliceerd"]),reverse=True)
for fm,b in arts:
    slug=fm["slug"]; var=fm["variant"]
    acm=fm["ecli"].startswith("ACM:")
    metaregel=f'{e(fm["instantie"])} · publicatie {nl(fm["bron_gepubliceerd"])} · bericht op Griffier {nl(fm["gepubliceerd_op"])}' if acm else f'{e(fm["instantie"])} · uitspraak {nl(fm["uitspraakdatum"])} · gepubliceerd door de rechtbank {nl(fm["bron_gepubliceerd"])} · bericht op Griffier {nl(fm["gepubliceerd_op"])}'
    bronlabel="ACM-publicatie (besluit van de toezichthouder, geen rechterlijke uitspraak; bezwaar of beroep kan mogelijk zijn)" if acm else fm["ecli"]
    body=f'<p class="meta">{metaregel}</p>{hero(fm)}<h1>{e(fm["titel"])}</h1><p><span class="label">Automatisch gemaakt{" · beknopte weergave" if var=="A" else ""}</span>{catlink(fm)}</p>{md(b)}<p>Bron: <a href="{e(fm["bron_url"])}" rel="noopener">{e(bronlabel if not acm else "acm.nl")}</a>{" — "+e(bronlabel) if acm else ""}</p>'
    w(f"{slug}/index.html",page(fm["titel"],body,noindex,f"/{slug}/",fm.get("samenvatting","")))
def kies_uitgelicht(arts):
    """Meest recente nieuws (laatste publicatiedatum van de bron); bij meerdere gegadigden telt de prioriteit (1-5, door de gatekeeper-schrijver gezet), daarna de uitspraakdatum."""
    top=max(f["bron_gepubliceerd"] for f,_ in arts)
    cand=[(f,t) for f,t in arts if f["bron_gepubliceerd"]==top]
    def pr(f):
        try: return int(f.get("prioriteit","0"))
        except ValueError: return 0
    return max(cand,key=lambda x:(pr(x[0]),x[0]["uitspraakdatum"]))
def cover(arts):
    if not arts: return ""
    f,t=kies_uitgelicht(arts)
    eerste=next((p for p in t.split("\n") if p.strip() and not p.startswith(("|","#"))),"")
    eerste=re.sub(r"\*\*(.+?)\*\*",r"\1",re.sub(r"\[(.+?)\]\(https?://[^)\s]+\)",r"\1",eerste))
    u=f"/{e(f['slug'])}/"
    return f'<section class="cover" aria-label="Uitgelicht"><a class="coverimg" href="{u}" tabindex="-1" aria-hidden="true">{hero(f,False)}</a>{credit_line(f)}<p class="meta">Uitgelicht · {e(f["instantie"])} · {nl(f["bron_gepubliceerd"])}</p><h2 class="covertitel"><a href="{u}">{e(f["titel"])}</a></h2><p class="coverintro">{e(eerste)}</p></section>'
def _item(f): return f'<li>{thumb(f)}<div><a href="/{e(f["slug"])}/">{e(f["titel"])}</a> <span class="meta">{"publicatie" if f["ecli"].startswith("ACM:") else "uitspraak"} {nl(f["uitspraakdatum"])} · {e(f["instantie"])}</span></div></li>'
def maandkop(d):
    try: y,m,_=d.split("-"); return f"{MAANDEN[int(m)-1].capitalize()} {y}"
    except Exception: return "Onbekende datum"
def maandlijst(items):
    li="";_kop=None;_open=False
    for f,_ in items:
        k=maandkop(f["uitspraakdatum"])
        if k!=_kop:
            if _open: li+="</ul>"
            li+=f"<h2>{e(k)}</h2><ul>";_kop=k;_open=True
        li+=_item(f)
    if _open: li+="</ul>"
    return li
PERPAGINA=int(S.get("per_pagina",20)) if str(S.get("per_pagina",20)).isdigit() and int(S.get("per_pagina",20))>0 else 20
PAGINAS=[]
def pager(base,n,totaal):
    if totaal<=1: return ""
    def u(i): return base if i==1 else f"{base}pagina/{i}/"
    a=[]
    if n>1: a.append(f'<a rel="prev" href="{u(n-1)}">&larr; Nieuwere berichten</a>')
    for i in range(1,totaal+1): a.append(f'<strong aria-current="page">{i}</strong>' if i==n else f'<a href="{u(i)}">{i}</a>')
    if n<totaal: a.append(f'<a rel="next" href="{u(n+1)}">Oudere berichten &rarr;</a>')
    return '<nav class="pager" aria-label="Paginering" style="display:flex;flex-wrap:wrap;gap:.8em;margin:1.5em 0">'+" ".join(a)+'</nav>'
def pagineer(titel,base,items,voor,leeg,desc="",na=""):
    """Schrijft pagina 1 op base en vervolgpagina's op base+pagina/N/; voor/na alleen op pagina 1 resp. koptekst."""
    totaal=max(1,-(-len(items)//PERPAGINA))
    for n in range(1,totaal+1):
        sl=items[(n-1)*PERPAGINA:n*PERPAGINA]
        lijst=maandlijst(sl) or leeg
        kop=voor if n==1 else f"<h1>{e(titel)}</h1><p class='meta'>Pagina {n} van {totaal}</p>"
        path=base if n==1 else f"{base}pagina/{n}/"
        t=titel if n==1 else f"{titel}, pagina {n}"
        w(path.strip("/")+"/index.html" if path!="/" else "index.html",page(t,kop+lijst+pager(base,n,totaal),noindex,path,desc))
        if n>1: PAGINAS.append(path)
for s,g,n in CATS:
    sub=[x for x in arts if categorie(x[0])==g]
    txt={"civiel":"Civiele uitspraken: geschillen tussen bedrijven, werkgevers, banken en andere partijen, waaronder ondernemingsrecht, arbeidsrecht en aanbesteding.","bestuur":"Bestuursrecht: uitspraken over belasting, overheidsbesluiten en andere bestuursrechtelijke zaken.","straf":"Strafrecht: uitspraken in strafzaken. Zaken waarin een natuurlijke persoon verdachte is, plaatst Griffier niet.","toezicht":"Besluiten van toezichthouders, zoals de Autoriteit Consument & Markt. Dit zijn geen rechterlijke uitspraken; bezwaar of beroep is meestal mogelijk."}[g]
    pagineer(n,f"/{s}/",sub,f"<h1>{n}</h1><p class='meta'>{txt}</p>","<p>Nog geen berichten in deze rubriek.</p>",txt)
_uit=kies_uitgelicht(arts)[0]["slug"] if arts else None
pagineer("Uitspraken","/",[x for x in arts if x[0]["slug"]!=_uit],f"{cover(arts)}<h1 class='sr'>Griffier: financieel-economisch rechtspraaknieuws</h1>","<p>Nog geen berichten.</p>")
col=f"<h1>Colofon</h1><h2>Wat voor nieuws is dit?</h2><p>Griffier is een nieuwssite met een financieel-economisch karakter. Uit de uitspraken die de rechtspraak publiceert, kiest een geautomatiseerde selectie de zaken die een lezer van een financiële krant zouden interesseren: zaken met grote geldbedragen, bekende of grote bedrijven en instellingen, gevolgen voor markten of sectoren, of een duidelijke lijn die voor veel partijen van belang is. Deze selectie kijkt naar civiel recht, bestuursrecht (waaronder belasting- en toezichtzaken) en strafrecht. Daarnaast brengt Griffier een selectie besluiten van de Autoriteit Consument & Markt (ACM), zoals boetes, fusietoezicht en tarieven. Dat zijn besluiten van een toezichthouder, geen rechterlijke uitspraken; bezwaar en beroep zijn meestal mogelijk. Zaken zonder dat economische gewicht worden niet gebracht, ook niet als ze voor de betrokkenen ingrijpend zijn. In strafzaken waarin een natuurlijke persoon verdachte is, plaatst Griffier niets. Dat een zaak ontbreekt zegt dus niets over het belang ervan.</p><h2>Verantwoordelijkheid</h2><p><strong>Verantwoordelijke:</strong> {e(S['verantwoordelijke']) or 'nog niet ingevuld'}<br><strong>Contact:</strong> {e(S['contact']) or 'nog niet ingevuld'}</p><p>Berichten worden automatisch gemaakt uit uitspraken die zijn gepubliceerd op rechtspraak.nl en uit uitspraken van het Hof van Justitie van de EU, en voor ACM-berichten uit publicaties op acm.nl. Elk bericht gaat door geautomatiseerde controles op bedragen, data, namen en herleidbaarheid. Er is geen redactionele controle vooraf. Berichten over zaken waarin natuurlijke personen voorkomen zijn beperkt tot een beknopte weergave zonder duiding.</p><p>Uitspraken zijn de officiele bron. Een bericht is geen juridisch advies.</p>"
w("colofon/index.html",page("Colofon",col,noindex,"/colofon/"))
mel=f"<h1>Fout of verzoek melden</h1><p>Zie je een fout, wil je een correctie of verwijdering van een bericht? Mail naar <strong>{e(S['contact']) or 'nog niet ingevuld'}</strong> met de link naar het bericht en wat er moet veranderen. Een bericht waarover een serieuze melding binnenkomt, wordt direct offline gehaald in afwachting van beoordeling.</p>"
w("melden/index.html",page("Melden",mel,noindex,"/melden/"))
items="".join(f'<item><title>{e(f["titel"])}</title><link>{S["domein"]}/{e(f["slug"])}/</link><guid>{S["domein"]}/{e(f["slug"])}/</guid><pubDate>{dt.datetime.fromisoformat(f["gepubliceerd_op"]).strftime("%a, %d %b %Y 06:00:00 +0100")}</pubDate><description>{e(f.get("samenvatting",""))}</description></item>' for f,_ in arts[:50])
w("rss.xml",f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{S["naam"]}</title><link>{S["domein"]}</link><description>{e(S["omschrijving"])}</description>{items}</channel></rss>')
w("robots.txt","User-agent: *\nDisallow: /\n" if noindex else f"User-agent: *\nAllow: /\nSitemap: {S['domein']}/sitemap.xml\n")
urls="".join(f'<url><loc>{S["domein"]}/{e(f["slug"])}/</loc><lastmod>{f["gepubliceerd_op"]}</lastmod></url>' for f,_ in arts)
w("sitemap.xml",f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{S["domein"]}/</loc></url>{"".join(f'<url><loc>{S["domein"]}/{s}/</loc></url>' for s,_,_ in CATS)}{"".join(f'<url><loc>{S["domein"]}{q}</loc></url>' for q in PAGINAS)}{urls}</urlset>')
print(f"{len(arts)} berichten; indexeerbaar={'nee (colofon niet ingevuld of publiek=false)' if noindex else 'ja'}")
