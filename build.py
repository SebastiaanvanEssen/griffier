#!/usr/bin/env python3
"""Statische generator voor griffier.eu. Geen afhankelijkheden.
Gebruik: python3 build.py   -> schrijft dist/
Noodknop: bestand OFFLINE in de root -> alleen een onderhoudspagina.
Beveiliging: publiceren (indexeerbaar) kan pas als site.json colofon_ingevuld=true heeft."""
import json,html,re,os,sys,shutil,datetime as dt,glob
R=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,R); S=json.load(open(f"{R}/site.json",encoding="utf8"))
D=f"{R}/dist"; e=html.escape
CSS="body{font:18px/1.6 Georgia,serif;max-width:42rem;margin:2rem auto;padding:0 1rem;color:#1a1a1a}h1,h2{line-height:1.2}a{color:#0a4a8a}.meta{color:#555;font:14px system-ui}.label{display:inline-block;background:#eef;border:1px solid #99c;border-radius:4px;padding:.1rem .5rem;font:13px system-ui}table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:.3rem .6rem;font:14px system-ui}footer{margin-top:3rem;border-top:1px solid #ccc;padding-top:1rem;font:14px system-ui;color:#555}"
def page(titel,body,noindex,canon="",desc=""):
    robots='<meta name="robots" content="noindex,nofollow">' if noindex else ""
    c=f'<link rel="canonical" href="{S["domein"]}{canon}">' if canon and not noindex else ""
    return f'''<!doctype html><html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(titel)} | {S["naam"]}</title><meta name="description" content="{e(desc or S["omschrijving"])}">{robots}{c}<link rel="alternate" type="application/rss+xml" href="/rss.xml"><style>{CSS}</style></head><body><header><a href="/"><strong>{S["naam"]}</strong></a> <span class="meta">uitspraken, automatisch verslagen</span></header><main>{body}</main><footer><a href="/colofon/">Colofon</a> · <a href="/melden/">Fout of verzoek melden</a> · <a href="/rss.xml">RSS</a><br>Alle berichten op deze site zijn automatisch gemaakt uit openbare uitspraken en kunnen fouten bevatten. De uitspraak zelf is leidend.</footer></body></html>'''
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
    body=f'<p class="meta">{e(fm["instantie"])} · uitspraak {nl(fm["uitspraakdatum"])} · gepubliceerd door de rechtbank {nl(fm["bron_gepubliceerd"])} · bericht op Griffier {nl(fm["gepubliceerd_op"])}</p><h1>{e(fm["titel"])}</h1><p><span class="label">Automatisch gemaakt{" · beknopte weergave" if var=="A" else ""}</span></p>{md(b)}<p>Bron: <a href="{e(fm["bron_url"])}" rel="noopener">{e(fm["ecli"])}</a></p>'
    w(f"{slug}/index.html",page(fm["titel"],body,noindex,f"/{slug}/",fm.get("samenvatting","")))
def _item(f): return f'<li><a href="/{e(f["slug"])}/">{e(f["titel"])}</a> <span class="meta">uitspraak {nl(f["uitspraakdatum"])} · {e(f["instantie"])}</span></li>'
def maandkop(d):
    try: y,m,_=d.split("-"); return f"{MAANDEN[int(m)-1].capitalize()} {y}"
    except Exception: return "Onbekende datum"
li="";_kop=None;_open=False
for f,_ in arts:
    k=maandkop(f["uitspraakdatum"])
    if k!=_kop:
        if _open: li+="</ul>"
        li+=f"<h2>{e(k)}</h2><ul>";_kop=k;_open=True
    li+=_item(f)
if _open: li+="</ul>"
w("index.html",page("Uitspraken",f"<h1>Uitspraken</h1><p>{e(S['omschrijving'])}</p><p class='meta'>Griffier leest rechtspraak zoals een financiële krant dat doet: welke uitspraak raakt geld, bedrijven, markten of overheidsbeleid? Denk aan grote bedragen, bekende of grote organisaties, en uitspraken die duidelijk maken hoe een rechter een lastige rechtsvraag beantwoordt. Gewone zaken zonder dat economische gewicht blijven buiten beeld. Er wordt gekeken naar civiele zaken, bestuursrecht (waaronder belasting) en strafrecht.</p>{li or '<p>Nog geen berichten.</p>'}",noindex,"/"))
col=f"<h1>Colofon</h1><h2>Wat voor nieuws is dit?</h2><p>Griffier is een nieuwssite met een financieel-economisch karakter. Uit de uitspraken die de rechtspraak publiceert, kiest een geautomatiseerde selectie de zaken die een lezer van een financiële krant zouden interesseren: zaken met grote geldbedragen, bekende of grote bedrijven en instellingen, gevolgen voor markten of sectoren, of een duidelijke lijn die voor veel partijen van belang is. Deze selectie kijkt naar civiel recht, bestuursrecht (waaronder belasting- en toezichtzaken) en strafrecht. Het Hof van Justitie van de EU volgt later. Zaken zonder dat economische gewicht worden niet gebracht, ook niet als ze voor de betrokkenen ingrijpend zijn. In strafzaken waarin een natuurlijke persoon verdachte is, plaatst Griffier niets. Dat een zaak ontbreekt zegt dus niets over het belang ervan.</p><h2>Verantwoordelijkheid</h2><p><strong>Verantwoordelijke:</strong> {e(S['verantwoordelijke']) or 'nog niet ingevuld'}<br><strong>Contact:</strong> {e(S['contact']) or 'nog niet ingevuld'}</p><p>Berichten worden automatisch gemaakt uit uitspraken die zijn gepubliceerd op rechtspraak.nl en uit uitspraken van het Hof van Justitie van de EU. Elk bericht gaat door geautomatiseerde controles op bedragen, data, namen en herleidbaarheid. Er is geen redactionele controle vooraf. Berichten over zaken waarin natuurlijke personen voorkomen zijn beperkt tot een beknopte weergave zonder duiding.</p><p>Uitspraken zijn de officiele bron. Een bericht is geen juridisch advies.</p>"
w("colofon/index.html",page("Colofon",col,noindex,"/colofon/"))
mel=f"<h1>Fout of verzoek melden</h1><p>Zie je een fout, wil je een correctie of verwijdering van een bericht? Mail naar <strong>{e(S['contact']) or 'nog niet ingevuld'}</strong> met de link naar het bericht en wat er moet veranderen. Een bericht waarover een serieuze melding binnenkomt, wordt direct offline gehaald in afwachting van beoordeling.</p>"
w("melden/index.html",page("Melden",mel,noindex,"/melden/"))
items="".join(f'<item><title>{e(f["titel"])}</title><link>{S["domein"]}/{e(f["slug"])}/</link><guid>{S["domein"]}/{e(f["slug"])}/</guid><pubDate>{dt.datetime.fromisoformat(f["gepubliceerd_op"]).strftime("%a, %d %b %Y 06:00:00 +0100")}</pubDate><description>{e(f.get("samenvatting",""))}</description></item>' for f,_ in arts[:50])
w("rss.xml",f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{S["naam"]}</title><link>{S["domein"]}</link><description>{e(S["omschrijving"])}</description>{items}</channel></rss>')
w("robots.txt","User-agent: *\nDisallow: /\n" if noindex else f"User-agent: *\nAllow: /\nSitemap: {S['domein']}/sitemap.xml\n")
urls="".join(f'<url><loc>{S["domein"]}/{e(f["slug"])}/</loc><lastmod>{f["gepubliceerd_op"]}</lastmod></url>' for f,_ in arts)
w("sitemap.xml",f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{S["domein"]}/</loc></url>{urls}</urlset>')
print(f"{len(arts)} berichten; indexeerbaar={'nee (colofon niet ingevuld of publiek=false)' if noindex else 'ja'}")
