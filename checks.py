#!/usr/bin/env python3
"""Automatische poort voor griffier.eu. Gebruik: python3 checks.py <artikel.md> <bron.json>
bron.json: lijst van {ecli, uitspraakdatum, tekst} (zoals dc.py 'full' schrijft) of een enkel object.
Exitcode 0 = geslaagd, 1 = afgekeurd. Elke afkeuring heeft een reden; bij twijfel keurt de poort af."""
import sys,json,re,datetime as dt
MND="januari februari maart april mei juni juli augustus september oktober november december".split()
PERS=re.compile(r"\[(?:appellant|appellante|eiser|eiseres|verweerder|verweerster|gedaagde|verdachte|geïntimeerde|geintimeerde|requirant|requiranten|verzoeker|verzoekster|werknemer|werkneemster|slachtoffer|getuige|naam[^\]]*|voornaam[^\]]*|achternaam[^\]]*|geboortedatum[^\]]*|woonplaats[^\]]*|adres[^\]]*|bsn[^\]]*|persoon[^\]]*)\]",re.I)
PERSWOORD=re.compile(r"\b(verdachte|slachtoffer|minderjarige?|kind(?:eren)?|echtgeno[ot]t?e?)\b",re.I)
VERPLICHT="titel slug ecli instantie uitspraakdatum bron_gepubliceerd bron_url gepubliceerd_op variant rechtsgebied status samenvatting".split()
def load(p):
    t=open(p,encoding="utf8").read();m=re.match(r"---\n(.*?)\n---\n(.*)",t,re.S)
    if not m: raise SystemExit("AFGEKEURD: geen frontmatter")
    fm={}
    for l in m.group(1).split("\n"):
        k,_,v=l.partition(":");fm[k.strip()]=v.strip()
    return fm,m.group(2)
NUM=re.compile(r"(?<![\w/])(?:(ruim|ongeveer|circa|zo'n|bijna|meer dan)\s+)?(?:€\s*)?(\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+,\d+|\d+)(?:\s*(miljard|miljoen|duizend)\b)?",re.I)
def tofloat(x): return float(x.replace(".","").replace(",","."))
LAND={"deense":"denemarken","franse":"frankrijk","japanse":"japan","amerikaanse":"verenigde staten","duitse":"duitsland","belgische":"belgië","spaanse":"spanje","italiaanse":"italië","britse":"verenigd koninkrijk","engelse":"engeland","chinese":"china","zweedse":"zweden","noorse":"noorwegen","poolse":"polen","ierse":"ierland","oostenrijkse":"oostenrijk","zwitserse":"zwitserland","canadese":"canada","russische":"rusland","turkse":"turkije"}
def nrm(s): return re.sub(r"\s+"," ",s.lower())
def nums(t):
    out=set()
    for m in re.finditer(r"(?<![\w/])\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+,\d+|\d{3,}",t): out.add(m.group(0))
    return out
def dates(t):
    out=set()
    for m in re.finditer(r"\b(\d{1,2}) ("+"|".join(MND)+r") (\d{4})\b",t,re.I): out.add((int(m.group(1)),MND.index(m.group(2).lower())+1,int(m.group(3))))
    return out
def src_dates(t):
    out=dates(t)
    for m in re.finditer(r"\b(\d{1,2})[-/](\d{1,2})[-/](\d{4})\b",t): out.add((int(m.group(1)),int(m.group(2)),int(m.group(3))))
    for m in re.finditer(r"\b(\d{4})-(\d{2})-(\d{2})\b",t): out.add((int(m.group(3)),int(m.group(2)),int(m.group(1))))
    return out
def main(a,s):
    fm,b=load(a); src=json.load(open(s,encoding="utf8"))
    src=src if isinstance(src,list) else [src]
    src=[x for x in src if x["ecli"]==fm.get("ecli")]
    F=[]
    for k in VERPLICHT:
        if not fm.get(k): F.append(f"ontbrekend veld: {k}")
    if not src: F.append(f"brontekst voor {fm.get('ecli')} niet aangeleverd"); return F
    src=src[0]; T=src["tekst"]; TN=nrm(T)
    ident=fm.get("ecli","")
    if ident.startswith("ACM:"):
        if not re.fullmatch(r"https://www\.acm\.nl/nl/publicaties/[a-z0-9-]+",fm.get("bron_url","")) or fm["bron_url"].rsplit("/",1)[1]!=ident[4:]: F.append("bron_url hoort niet bij de ACM-publicatie")
    elif ident not in fm.get("bron_url",""): F.append("bron_url bevat de ECLI niet")
    if fm.get("variant") not in("A","B"): F.append("variant moet A of B zijn")
    sd=src["uitspraakdatum"]
    try:
        d=dt.date.fromisoformat(sd); fd=fm["uitspraakdatum"]
        if fd!=sd: F.append(f"uitspraakdatum in bericht ({fd}) wijkt af van bron ({sd})")
        pub=dt.date.fromisoformat(fm["bron_gepubliceerd"])
        if (pub-d).days>28: F.append(f"uitspraak is {(pub-d).days} dagen ouder dan publicatie: geen nieuws meer")
        if fm.get("backfill")!="true":
            op=dt.date.fromisoformat(fm["gepubliceerd_op"])
            if (op-d).days>28: F.append(f"uitspraak is {(op-d).days} dagen oud op de dag van plaatsing: geen nieuws meer")
    except Exception as ex: F.append(f"datumcontrole mislukt: {ex}")
    # variantregel
    pm=PERS.findall(T); pw=PERSWOORD.findall(T)
    if fm.get("rechtsgebied")=="straf" and (pm or pw): F.append("strafzaak met natuurlijke persoon: nooit publiceren")
    if (pm or pw) and fm.get("variant")!="A": F.append(f"natuurlijke persoon in de uitspraak ({', '.join(sorted(set(pm+pw))[:4])}): alleen variant A toegestaan")
    for t,n in (("minderjarig",3),("vreemdeling",3),("asiel",3),("zedelijk",1),("ontucht",1),("huiselijk",1)):
        if TN.count(t)>=n: F.append(f"uitgesloten onderwerp in brontekst: {t} ({TN.count(t)}x)")
    # geen nota's, plaatshouders of relatieve tijdsaanduidingen
    if re.search(r"[\[\]]",b): F.append("blokhaken in de tekst: nota's of plaatshouders horen niet in een bericht")
    for m in re.finditer(r"\b(deze week|vorige week|afgelopen week|vandaag|gisteren|eergisteren|morgen|vanochtend|vanmiddag|vanavond|zojuist|onlangs|deze maand|vorige maand|dit jaar)\b",b,re.I): F.append(f"relatieve tijdsaanduiding niet toegestaan: {m.group(0)}")
    WD=["maandag","dinsdag","woensdag","donderdag","vrijdag","zaterdag","zondag"]
    try:
        okd={d.weekday(),dt.date.fromisoformat(fm["bron_gepubliceerd"]).weekday()}
        for m in re.finditer(r"\b("+"|".join(WD)+r")\b",b,re.I):
            if WD.index(m.group(1).lower()) not in okd: F.append(f"weekdag klopt niet met uitspraak- of publicatiedatum: {m.group(1)}")
    except Exception: pass
    # bedragen en getallen (exact, of bij benadering met voorzetsel als de brontekst het getal zo bevestigt)
    body=fm["titel"]+" "+b
    srcf=set(); srcs=set()
    for m in NUM.finditer(T):
        srcs.add(m.group(2)); srcs.add(re.sub(r"[.,]","",m.group(2))); srcf.add(tofloat(m.group(2)))
    MULT={"miljard":1e9,"miljoen":1e6,"duizend":1e3}
    for m in NUM.finditer(body):
        q,raw,mu=(m.group(1) or "").lower(),m.group(2),m.group(3)
        digits=re.sub(r"\D","",raw)
        if not mu and not q and len(digits)<3 and "," not in raw and "." not in raw: continue
        exact= raw in srcs or re.sub(r"[.,]","",raw) in srcs
        v=tofloat(raw)*(MULT[mu] if mu else 1)
        if not q and not mu:
            if not exact: F.append(f"getal niet in uitspraak: {raw}")
            continue
        if q and not mu and exact: F.append(f"'{q}' vóór een bedrag dat exact in de uitspraak staat: gebruik het exacte getal ({raw})"); continue
        dec=len(raw.split(",")[1]) if "," in raw else 0
        if mu: tol=MULT[mu]*0.5*10**(-dec)
        elif q.startswith("ruim") or q.startswith("meer"): tol=None
        else: tol=0.05*v
        if tol is None: ok=any(v<=x<=1.05*v and x!=v for x in srcf)
        else: ok=any(abs(x-v)<=tol for x in srcf)
        if not ok: F.append(f"bedrag niet in uitspraak, ook niet bij benadering: {(q+' ') if q else ''}{raw}{(' '+mu) if mu else ''}")
    sdates=src_dates(T)|{(int(sd[8:10]),int(sd[5:7]),int(sd[:4]))}
    for dd in dates(b):
        if dd not in sdates and dd!=(int(fm["gepubliceerd_op"][8:10]),int(fm["gepubliceerd_op"][5:7]),int(fm["gepubliceerd_op"][:4])) and dd!=(int(fm["bron_gepubliceerd"][8:10]),int(fm["bron_gepubliceerd"][5:7]),int(fm["bron_gepubliceerd"][:4])):
            F.append(f"datum niet in uitspraak: {dd[0]} {MND[dd[1]-1]} {dd[2]}")
    allowed=set(sdates)|{(int(fm["gepubliceerd_op"][8:10]),int(fm["gepubliceerd_op"][5:7]),int(fm["gepubliceerd_op"][:4])),(int(fm["bron_gepubliceerd"][8:10]),int(fm["bron_gepubliceerd"][5:7]),int(fm["bron_gepubliceerd"][:4]))}
    sy=int(sd[:4])
    for m in re.finditer(r"\b(\d{1,2}) ("+"|".join(MND)+r")\b(?! \d{4})",b,re.I):
        d0,mo=int(m.group(1)),[x.lower() for x in MND].index(m.group(2).lower())+1
        jr={y for (dd0,mm0,y) in allowed if dd0==d0 and mm0==mo}
        if len(jr)!=1 or not (jr<= {sy,sy+1}): F.append(f"datum zonder jaartal die niet eenduidig in de uitspraak staat: {m.group(0)}")
    # namen: hoofdletterwoorden die niet aan zinsbegin staan
    ok=set("Hof Hoge Raad Staat Nederland Nederlandse Europese Unie EU Rabobank Het De Een In Op Bij Volgens Dat Dit Er Ook Daarbij Daarvoor Maar Als Is Zijn Wwft IVR Bron ECLI Gerechtshof Rechtbank Voorlopig".split())
    zinnen=re.split(r"(?<=[.!?])\s+|\n",re.sub(r"[*|#\[\]()]"," ",body))
    for z in zinnen:
        ws=[]
        for t0 in re.findall(r"[A-Za-zÀ-ÿ0-9&'\-]+",z):
            ps=[x for x in t0.split("-") if x]
            ws.append(ps[0]) if ps else None
            ws+=ps[1:]
        for i,w in enumerate(ws):
            if i==0 or not w[0].isupper() or w in ok or len(w)<3 or w.isdigit(): continue
            wl=w.lower()
            if wl in TN: continue
            if wl in LAND and LAND[wl] in TN: continue
            # afgeleide bijvoeglijke naamwoorden (Amsterdamse, Noord-Hollandse): stam moet in de uitspraak staan
            st=re.sub(r"(sche|se|s|e)$","",wl)
            if len(st)>=6 and st in TN: continue
            F.append(f"naam of begrip niet in uitspraak: {w}")
    # kort geding
    if ("kort geding" in TN or "voorzieningenrechter" in TN) and not re.search(r"voorlopig|kort geding",body,re.I): F.append("kort geding maar het bericht noemt niet dat het voorlopig is")
    zz=re.split(r"(?<=[.!?])\s+",b)
    for i in range(1,len(zz)):
        if re.match(r"(Zij|Hij)\b",zz[i]) and re.search(r"rechter|hof\b|kamer|rechtbank",zz[i-1],re.I): F.append("mogelijk geslacht van de rechter aangenomen ('Zij/Hij' na een zin over de rechter): schrijf 'de rechter'")
    # onzekere hoeveelheden
    if len(F)==0 and fm.get("variant")=="A" and len(b.split())>260: F.append("variant A is te lang (max ~260 woorden)")
    return sorted(set(F))
if __name__=="__main__":
    r=main(sys.argv[1],sys.argv[2])
    if r: print("AFGEKEURD:"); [print(" -",x) for x in r]; sys.exit(1)
    print("GESLAAGD (alle geautomatiseerde controles)"); sys.exit(0)
