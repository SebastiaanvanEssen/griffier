# griffier.eu: opzet voor de testperiode

Statische site zonder afhankelijkheden (alleen Python 3). Artikelen zijn markdownbestanden in `content/`.

## Onderdelen
- `build.py`: bouwt `dist/` (index, artikelen, colofon, meldpagina, rss.xml, sitemap.xml, robots.txt).
- `checks.py`: de automatische poort. Elk artikel moet slagen voordat het in `content/` komt: `python3 checks.py artikel.md bron.json`.
- `site.json`: instellingen. Zolang `colofon_ingevuld` op `false` staat, is de site niet indexeerbaar (noindex en robots Disallow). Vul `verantwoordelijke` en `contact` in en zet `colofon_ingevuld` op `true` om open te gaan.
- Noodknop: een leeg bestand `OFFLINE` in de root van de repository en opnieuw bouwen, dan toont de site alleen een onderhoudspagina.
- `tests/`: een voorbeeldartikel en zes opzettelijk foute varianten (zie hieronder).

## Wat de poort controleert
1. Verplichte velden; ECLI klopt met de brontekst; bron-URL bevat de ECLI.
2. Uitspraakdatum in het bericht gelijk aan de bron; uitspraak niet meer dan 28 dagen ouder dan publicatie door de rechtbank.
3. Natuurlijke persoon in de uitspraak (gepseudonimiseerde rolaanduidingen zoals [appellante], of woorden als verdachte, kind): alleen variant A. In strafzaken met zo'n persoon: nooit.
4. Uitgesloten onderwerpen in de brontekst (minderjarigen, vreemdelingen, zeden, huiselijk geweld).
5. Elk getal, elke datum (altijd met jaar) en elke naam in het bericht moet letterlijk in de uitspraak staan.
6. Kort geding: het bericht moet zeggen dat het voorlopig is.
7. Geen afgeronde bedragen ("ruim", "ongeveer", "circa").
8. Variant A maximaal circa 260 woorden.

Deze poort is deterministisch en vangt vooral feitelijke afwijkingen. Een tweede, onafhankelijke beoordeling op inhoud (komt elke bewering overeen met de uitspraak? is er iets herleidbaar?) hoort als aparte stap in de dagelijkse taak en is nog niet gebouwd.

## Wat nog moet
1. GitHub koppelen aan Claude, zodat de dagelijkse taak artikelen in de repository kan zetten; repository aanmaken (privé).
2. Repository in Vercel importeren; buildcommando `python3 build.py`, uitvoermap `dist`.
3. DNS van griffier.eu naar Vercel.
4. Colofon invullen in `site.json` (verantwoordelijke en contactadres).
5. Dagelijkse taak uitbreiden met: schrijven van het artikel met frontmatter, poort draaien, tweede beoordeling, en alleen bij slagen een commit in `content/`.

## Dagelijkse automatische plaatsing
Het dagelijkse taakje (Claude, werkdagen 06:47) schrijft conceptberichten en roept per bericht `python3 -I publiceer.py <concept.md>` aan.
Dat script haalt de metadata zelf uit de bron, draait `checks.py` (de poort) en schrijft alleen bij slagen naar `content/` en `bronnen/`.
`build.py` draait de poort bij elke bouw opnieuw en laat berichten die niet slagen weg (fail-closed).
Noodknop: een bestand `OFFLINE` in de root.
