import json, csv, re, collections, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(f'{ROOT}/.research/competitors.json'))
fix = {'Uk': 'United Kingdom', 'Usa': 'United States', 'Uae': 'United Arab Emirates',
       'In Norway': 'Norway', 'The Netherlands': 'Netherlands', 'In Cambodia': 'Cambodia'}
for key in ['epr', 'cd']:
    for r in d[key]:
        r['country'] = fix.get(r.get('country'), r.get('country'))
for r in d['epr']:
    r['region'] = re.sub(r'^cycling-', '', r.get('country_slug', '')).replace('-', ' ')
for r in d['cd']:
    p = r['path']
    r['region'] = p[1].replace('-', ' ') if len(p) > 1 else ''
    r['level'] = {1: 'country', 2: 'region', 3: 'place'}[len(p)]

os.makedirs(f'{ROOT}/docs/data', exist_ok=True)
with open(f'{ROOT}/docs/data/competitor-locations.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['competitor', 'level', 'country', 'region', 'name', 'url'])
    for r in sorted(d['epr'], key=lambda x: (x['country'], x['kind'] != 'country', x['name'])):
        w.writerow(['Epic Road Rides', 'country hub' if r['kind'] == 'country' else 'place',
                    r['country'], r['region'], r['name'], r['url']])
    for r in sorted(d['cd'], key=lambda x: (x['country'], len(x['path']), x['name'])):
        w.writerow(['Cycling Destination', r['level'], r['country'], r['region'], r['name'], r['url']])

epr_c = collections.Counter(r['country'] for r in d['epr'])
epr_p = collections.Counter(r['country'] for r in d['epr'] if r['kind'] == 'place')
cd_c = collections.Counter(r['country'] for r in d['cd'])
cd_p = collections.Counter(r['country'] for r in d['cd'] if r['level'] == 'place')
sam = {'Taiwan', 'Spain', 'Australia'}
rows = []
for c in sorted(set(epr_c) | set(cd_c) | sam):
    rows.append((c, epr_c[c], epr_p[c], cd_c[c], cd_p[c], 'yes' if c in sam else '—'))
rows.sort(key=lambda x: (-(x[1] + x[3]), x[0]))
summary = ['| Country / group | Epic Road Rides | of which places | Cycling Destination | of which third-level | samuraibike |',
           '|---|---:|---:|---:|---:|:--:|']
for c, e, ep, cd, cdp, s in rows:
    summary.append(f'| {c} | {e} | {ep} | {cd} | {cdp} | {s} |')
summary.append(f'| **Total pages** | **{len(d["epr"])}** | **{sum(epr_p.values())}** | **{len(d["cd"])}** | **{sum(cd_p.values())}** | **4** |')
open('/tmp/summary_table.md', 'w').write('\n'.join(summary))


def epr_list():
    out = []
    for c in sorted(set(r['country'] for r in d['epr'])):
        rs = [r for r in d['epr'] if r['country'] == c]
        rs.sort(key=lambda x: (x['kind'] != 'country', x['name']))
        parts = []
        for r in rs:
            tag = ' (hub)' if r['kind'] == 'country' else ''
            parts.append(f'[{r["name"]}]({r["url"]}){tag}')
        out.append(f'- **{c}** ({len(rs)}) — ' + '; '.join(parts))
    return '\n'.join(out)


open('/tmp/epr_list.md', 'w').write(epr_list())


def cd_list():
    out = []
    for c in sorted(set(r['country'] for r in d['cd'])):
        rs = [r for r in d['cd'] if r['country'] == c]
        rs.sort(key=lambda x: (len(x['path']), x['name']))
        parts = []
        for r in rs:
            parts.append(f'[{r["name"]}]({r["url"]}) ({r["level"]})')
        out.append(f'- **{c}** ({len(rs)}) — ' + '; '.join(parts))
    return '\n'.join(out)


open('/tmp/cd_list.md', 'w').write(cd_list())

S = [
    ('Switzerland', 'SwitzerlandMobility', 'https://www.schweizmobil.ch/en/cycling-in-switzerland.html', '200', 'Nine national routes, regional routes, signposting, stage planning, GPX and bike-friendly services.', 'High', 'National tourism / route agency'),
    ('Austria', 'Holidays in Austria', 'https://www.austria.info/en-us/activities/cycling', '200', 'National cycling hub split into road, leisure, mountain, gravel and e-bike; links the Danube, Alpe Adria and Via Claudia routes.', 'High', 'National tourism board'),
    ('Germany', 'Germany Travel (DZT)', 'https://www.germany.travel/en/nature-outdoor-activities/cycling.html', '200', 'More than 320 long-distance routes, the 14-route D-network, certified CycleTravelRegions and Bett+Bike accommodation.', 'High', 'National tourism board'),
    ('France', 'France Vélo Tourisme', 'https://www.francevelotourisme.com/', '200', 'National véloroutes portal with stages, services, maps and GPX; the entry point for Loire, Véloscénic and the major French routes.', 'High', 'National tourism board'),
    ('Spain', 'Spain by Bike (Ministry of Transport)', 'https://www.spainbybike.es/en/', '200', 'State aggregator of Vías Verdes, Caminos Naturales, EuroVelo and regional routes, with per-route GPX and a condition disclaimer.', 'High', 'Government agency'),
    ('Spain', 'Turespaña / spain.info', 'https://www.spain.info/en/', '200', 'National tourism content and the Cicloturismo brochure; broader travel planning rather than route files.', 'Medium', 'National tourism board'),
    ('Portugal', 'Visit Portugal', 'https://www.visitportugal.com/en/experiences/cycling', '200', 'Cycling experiences and regional route inspiration, including the Alentejo and Algarve.', 'Medium', 'National tourism board'),
    ('Italy', 'Italia.it', 'https://www.italia.it/en/italy/things-to-do/bycicle-touring-italy', '200', 'National cycling tourism hub covering the Alps, Dolomites, Tuscany, Sardinia and the south. The publisher spells the URL “bycicle”.', 'High', 'National tourism board'),
    ('Flanders', 'Visit Flanders', 'https://www.visitflanders.com/en/cycle-routes', '200', 'The Flemish node network, themed routes and the classic cobbled climbs; one of the best regional cycling sites in Europe.', 'High', 'Regional tourism board'),
    ('Denmark', 'VisitDenmark', 'https://www.visitdenmark.com/denmark/things-do/cycling/cycling-routes-denmark', '200', 'National cycling routes, coastal and family routes, and the Danish “cycling holiday” product.', 'High', 'National tourism board'),
    ('Netherlands', 'Nederland Fietsland', 'https://www.nederlandfietsland.nl/english/', '200', 'The national fietsknooppunten node network and route planner; the model for signed junction cycling.', 'High', 'National route organisation'),
    ('Ireland', 'Discover Ireland', 'https://www.discoverireland.ie/things-to-do/cycling', '200', 'Greenways, the Wild Atlantic Way by bike and regional route guides.', 'Medium', 'National tourism board'),
    ('Slovenia', 'I feel Slovenia', 'https://www.slovenia.info/en/things-to-do/active-holidays/biking', '200', 'Road, mountain, trekking, long-distance and family biking, plus bike parks and Slovenia Green routes.', 'High', 'National tourism board'),
    ('Croatia', 'Croatia.hr', 'https://www.croatia.hr/en-gb/outdoors-and-active-holidays/cycling', '200', 'Coastal and inland cycling, including Istria, Dalmatia and the islands.', 'Medium', 'National tourism board'),
    ('Türkiye', 'GoTürkiye', 'https://goturkiye.com/cycling', '200', 'National cycling routes and experiences, including the Aegean and Anatolian routes.', 'Medium', 'National tourism board'),
    ('Cyprus', 'Visit Cyprus', 'https://www.visitcyprus.com/uncategorised/cycling/', '200', 'Island road and mountain routes, with winter riding as the selling point.', 'Medium', 'National tourism board'),
    ('Taiwan', 'Taiwan Bike (Tourism Administration)', 'https://taiwanbike.tw/en/travel/country/', '200', 'Cycling Route No. 1, the national route network, supply stations, rental points and open data.', 'High', 'Government agency'),
    ('New Zealand', 'NZ Cycle Trail', 'https://www.nzcycletrail.com/', '200', 'The Great Rides network with trail grades, services, shuttles and trip planning.', 'High', 'Government-backed route body'),
    ('Canada', 'Route Verte (Québec)', 'https://www.routeverte.com/en/', '200', 'Québec’s 5,300 km signed network, with route sections, services and maps.', 'High', 'Regional route organisation'),
    ('Canada', 'Destination Canada Media Centre', 'https://media.canada.travel/en-US/experiences/cycling-routes', '200', 'National cycling-route inspiration: Cabot Trail, Vancouver Seawall, the Great Trail. A media centre, not a consumer planner.', 'Low', 'National tourism board'),
    ('Sweden', 'Visit Sweden', 'https://visitsweden.com/what-to-do/nature-outdoors/biking/swedens-best-cycling-routes', '200', 'National and regional routes, including the Göta Canal Trail (European Cycle Route of the Year 2025).', 'High', 'National tourism board'),
    ('Scotland', 'VisitScotland', 'https://www.visitscotland.com/things-to-do/active-adventure/cycling', '200', 'National Cycle Network routes, about 700 miles of traffic-free path, railway paths and the Hebridean Way.', 'Medium', 'National tourism board'),
    ('Wales', 'Visit Wales', 'https://www.visitwales.com/things-do/adventure-and-activities/cycling-mountain-biking', '200', 'Road, family, mountain-bike and long-distance routes, including Lôn Las Cymru and the Taff Trail.', 'Medium', 'National tourism board'),
    ('Czechia', 'VisitCzechia', 'https://www.visitczechia.com/en-us/things-to-do/category-group-pages/active-holiday/summer-activities/cycling-experiences', '200', 'More than 40,000 km of marked routes, four EuroVelo routes, Cyclists Welcome accommodation and e-bike stations.', 'High', 'National tourism board'),
    ('Poland', 'Poland Travel', 'https://www.poland.travel/en/cycle-the-summer', '200', 'Regional routes, Green Velo, Velo Baltica, Velo Dunajec and Małopolska; a good long-tail source rather than one national map.', 'High', 'National tourism board'),
    ('Estonia', 'Visit Estonia', 'https://visitestonia.com/en/what-to-do/a-complete-guide-to-cycling-in-estonia', '200', 'EuroVelo 10, 11 and 13, the islands, bikepacking, rentals, train and bus bike carriage.', 'High', 'National tourism board'),
    ('Japan', 'JNTO — Japan Cycling', 'https://www.japan.travel/en/sports/cycling', '200', 'National Cycle Routes, a course list by region, rules of the road, rentals and touring guides.', 'High', 'National tourism board'),
    ('Luxembourg', 'Visit Luxembourg', 'https://www.visitluxembourg.com/experience-luxembourg/nature-outdoors/cycling', '200', 'About 600 km of signed cycling routes, 700 km of MTB, the PC network and GPX downloads.', 'High', 'National tourism board'),
    ('Iceland', 'Visit Iceland', 'https://www.visiticeland.com/article/cycling', '200', 'Ring Road and highland cycling, with honest warnings about weather, gravel and unbridged rivers.', 'High', 'National tourism board'),
    ('Australia', 'Queensland.com', 'https://www.queensland.com/in/en/things-to-do/adventure/cycling', '200', 'Brisbane Valley Rail Trail, Brisbane, Gold Coast, Sunshine Coast, Cairns MTB and bike hire.', 'High', 'State tourism board'),
    ('Greece', 'Visit Greece', 'https://www.visitgreece.gr/en/experiences/nature/cycling', '200', 'National cycling experiences and regional routes.', 'Medium', 'National tourism board'),
    ('Europe', 'EuroVelo', 'https://en.eurovelo.com/', '200', '17 certified long-distance routes, about 90,000 km, with stage maps and country-by-country guidance.', 'High', 'Route consortium'),
    ('Europe', 'EuroVelo 6 — Atlantic–Black Sea', 'https://en.eurovelo.com/ev6', '200', 'The Loire, Rhine and Danube corridor; the backbone for France, Germany, Austria and beyond.', 'High', 'Route consortium'),
    ('Europe', 'EuroVelo 7 — Sun Route', 'https://en.eurovelo.com/ev7', '200', 'Norway to Malta, including the Elbe and the Czech sections.', 'High', 'Route consortium'),
    ('Europe', 'EuroVelo 8 — Mediterranean Route', 'https://en.eurovelo.com/ev8', '200', 'Spain, France, Italy, Slovenia, Croatia, Greece and Cyprus.', 'High', 'Route consortium'),
    ('Europe', 'EuroVelo 15 — Rhine Route', 'https://en.eurovelo.com/ev15', '200', 'Switzerland, Germany, France and the Netherlands along the Rhine.', 'High', 'Route consortium'),
    ('Alps–Adriatic', 'Alpe Adria Radweg', 'https://www.alpe-adria-radweg.com/en/', '200', 'Salzburg to Grado, 410 km, with stages, GPX and a route-specific service directory.', 'High', 'Route consortium'),
    ('Alps', 'Via Claudia Augusta', 'https://www.viaclaudia.org/en/', '200', 'Danube to the Po and the Adriatic, 700 km, with variants and GPX.', 'High', 'Route consortium'),
    ('Austria', 'Danube Cycle Path (Donau Österreich)', 'https://www.donau-oesterreich.at/en/danube-cycle-path', '200', 'Passau to Vienna stages, maps, current closures and Bett+Bike accommodation.', 'High', 'Regional tourism board'),
    ('Germany / Czechia', 'Elbe Cycle Route', 'https://www.elberadweg.de/', '200', 'The 1,300 km Elbe route, with stage maps and a service directory.', 'High', 'Route organisation'),
    ('France', 'Loire à Vélo', 'https://www.loireavelo.fr/', '200', '900 km from Cuffy to Saint-Brevin, with GPS, services and the Accueil Vélo label. French-first, with an English menu.', 'High', 'Route consortium'),
    ('France', 'Véloscénic', 'https://www.veloscenic.com/', '200', 'Paris to Mont-Saint-Michel, 450 km, with stages and GPX.', 'High', 'Route consortium'),
    ('Austria / Germany', 'Inn Cycle Path', 'https://www.innradweg.com/', '200', 'About 520 km from the Engadin to Passau, with stages and services.', 'High', 'Route organisation'),
    ('Germany / Austria / Switzerland', 'Lake Constance Cycle Path', 'https://www.bodensee-radweg.com/', '200', 'The 260 km lake loop, with stages, ferries and bike-friendly stays.', 'High', 'Route organisation'),
    ('New Zealand', 'Otago Central Rail Trail', 'https://www.otagocentralrailtrail.co.nz/', '200', '152 km, grade 1–2, with shuttles, hire and accommodation.', 'High', 'Route organisation'),
    ('United States', 'Erie Canalway Trail', 'https://www.eriecanalway.org/', '200', 'About 360 miles across New York State, with maps, services and trail conditions.', 'High', 'Route organisation'),
    ('United States', 'Adventure Cycling Association', 'https://www.adventurecycling.org/routes/', '200', 'The US national route network and printed maps; a nonprofit, not a tourism board.', 'Medium', 'National cycling organisation'),
    ('South Korea', 'Korea By Bike', 'https://www.koreabybike.com/', '403', 'Korea Tourism Organization route and booking site; the checker is blocked, so the URL is manually confirmed but not content-verified.', 'High', 'National tourism organisation'),
    ('Norway', 'Visit Norway', 'https://www.visitnorway.com/things-to-do/active-holidays/cycling/', '403', 'National cycling hub; bot-blocked, so the URL is manually confirmed but not content-verified.', 'Medium', 'National tourism board'),
    ('England', 'VisitEngland', 'https://www.visitengland.com/things-to-do/cycling', '403', 'National cycling hub; bot-blocked, so the URL is manually confirmed but not content-verified.', 'Medium', 'National tourism board'),
    ('New Zealand', 'NewZealand.com', 'https://www.newzealand.com/int/cycling/', '403', 'National cycling hub; bot-blocked. The NZ Cycle Trail is the better-verified source anyway.', 'Medium', 'National tourism board'),
    ('Malta', 'Visit Malta', 'https://www.visitmalta.com/en/cycling/', '403', 'National cycling hub; bot-blocked, so the URL is manually confirmed but not content-verified.', 'Low', 'National tourism board'),
]

with open(f'{ROOT}/docs/data/official-cycling-sources.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['country_or_region', 'publisher', 'url', 'http_status', 'what_it_covers', 'editorial_value', 'source_type'])
    for row in S:
        w.writerow(row)


def table(rows):
    out = ['| Country / region | Publisher | Source | Status | What it covers | Editorial value |',
           '|---|---|---|---:|---|---|']
    for c, p, u, st, what, val, kind in rows:
        status = f'{st}' if st == '200' else f'{st} (bot-blocked)'
        out.append(f'| {c} | {p} | [link]({u}) | {status} | {what} | {val} |')
    return '\n'.join(out)


route_kinds = ('Route consortium', 'Route organisation', 'National cycling organisation')
nat = [r for r in S if r[6] not in route_kinds]
routes = [r for r in S if r[6] in route_kinds]
open('/tmp/source_table.md', 'w').write(table(nat))
open('/tmp/route_table.md', 'w').write(table(routes))
print('EPR', len(d['epr']), 'CD', len(d['cd']), 'countries', len(rows))
print('national', len(nat), 'route', len(routes), 'sources', len(S))
print('CSV rows written')
