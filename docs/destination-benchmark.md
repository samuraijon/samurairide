# Destination benchmark: where samuraibike matches, beats and trails

Checked 7 December 2026. This is a snapshot of two live sitemaps, not a permanent count. The
machine-readable lists are in [`data/competitor-locations.csv`](data/competitor-locations.csv)
and [`data/official-cycling-sources.csv`](data/official-cycling-sources.csv). The narrative below
is the argument; the CSVs are the evidence.

**The short verdict.** On breadth, we cannot match them and should stop implying we can: four
destination briefs against 288 destination pages. On depth per place, we already sell a different
product — a dated, structured, comparable brief with bases, costs, airports, month scores, map
pins and a register of official sources. The winnable claim is not “more destinations than Epic
Road Rides”. It is **“the most decision-ready brief for a short list of places, with official
sources you can check.”**

| Dimension | samuraibike | Epic Road Rides | Cycling Destination | Verdict |
|---|---|---|---|---|
| Destination pages | 4 | 137 | 151 | **Trail, badly** |
| Countries / groups | 3 | 54 | 24 | **Trail, badly** |
| Structured month scores | 12 per destination | Not counted here | Weather planner, not per-place scores | **Lead in comparability** |
| Cost bands | Per-day low–high, with basis | Not counted here | Not counted here | **Lead in explicitness** |
| Bases with notes and pins | 12 notes, 12 pins | Not structured in the sitemap | Not structured in the sitemap | **Lead in structure** |
| Route cards | 7 (6 Taiwan, 1 SEQ) | Route content exists | Route content exists | **Trail on volume; uneven** |
| Official-source register | 15 records, dated and licensed | Not counted here | Not counted here | **Lead in explicitness** |
| First-hand field notes | 0 published | Not counted; their core product | Not counted; their core product | **Trail, badly** |
| Taiwan | 1 deep brief | Country hub only, no places | Absent | **Lead** |
| South East Queensland | 1 deep brief | Australia hub + Sydney, Melbourne, Geelong; no Queensland | Absent | **Lead** |
| Mallorca | 1 deep brief | 1 page | 1 page | **Contested; parity at best** |
| Girona / Costa Brava | 1 deep brief | 1 page | 1 page | **Contested; parity at best** |

The honest reading: two of our four destinations are uncontested, two are contested by both
competitors, and the library around them is a fraction of the size. That is a niche, not a loss — but
only if we stop behaving like a smaller version of them.

---

## 1. Method and limits

- **Epic Road Rides (EPR).** Parsed `https://epicroadrides.com/sitemap_index.xml`, then the
  `tf_region` sitemap. It contains **137 destination pages: 54 country/group hubs and 83 places**.
  EPR publicly says “130+ destinations”; 137 is the page count, not a claim about how many are
  ridden or current.
- **Cycling Destination (CD).** Parsed `https://cyclingdestination.cc/sitemap_index.xml`, then the
  `bestemming` sitemap and kept the English `/en/` pages. It contains **151 English destination
  pages across 24 countries**: 24 country pages, 88 second-level region pages and 39 third-level
  place pages. The Dutch and German editions were not counted. The old `.com` domain is a parked
  lander; the live site is `.cc`.
- **Combined.** 288 pages, **257 distinct page names** (the difference is overlap: Spain, Mallorca,
  Girona and others appear on both sites), across **56 countries/groups**.
- **What was not done.** No competitor page text or images were copied. No claim is made here about
  the quality, freshness or first-hand status of an individual competitor page; that requires
  reading it, and the prior teardown in [`competitors.md`](competitors.md) is the place where that
  was done. This document counts coverage and compares structure.
- **Official sources.** 52 sources were checked from this workspace on 7 December 2026 with a
  browser user-agent. The CSV is regenerated from the saved sitemaps by
  `.research/build_benchmark.py`; the statuses are a point-in-time check, not a guarantee. 47 returned HTTP 200. Five returned 403 to the checker and are marked
  “bot-blocked”: Korea By Bike, Visit Norway, VisitEngland, NewZealand.com and Visit Malta. A 403
  means the URL is known but the page content was not verified here; it is not presented as a
  confirmed source. A few earlier URLs had rotted and were re-resolved (Slovenia, Austria and the
  Danube path), which is why the CSV carries current URLs rather than the first ones found.

---

## 2. What samuraibike actually has

The four briefs are not four pages. Each carries:

- 12 month scores and a note per month;
- a daily cost band with a stated basis;
- airports and a transfer description;
- bases with a reason, a price band and bike-storage notes;
- map pins for bases, airports, climbs and other places;
- route cards where they exist;
- a list of official route sources with a licence and a checked date.

| | Taiwan | Mallorca | Girona | South East Queensland |
|---|---|---|---|---|
| Country | Taiwan | Spain (Balearics) | Spain (Catalonia) | Australia (Queensland) |
| Bases: notes / pins | 4 / 4 | 4 / 4 | 1 / 1 | 3 / 3 |
| Route cards | 6 | 0 | 0 | 1 |
| Official source records | 4 | 4 | 4 | 5 |
| Month scores | 12 | 12 | 12 | 12 |
| Map pins | 15 | 6 | 5 | 6 |
| Daily cost (EUR) | 55–110 | 90–170 | 85–160 | 80–150 |
| Competitor presence | EPR hub only; CD absent | both, one page each | both, one page each | EPR Australia only; CD absent |

Two weaknesses are visible in that table and should not be hidden: **Girona and Mallorca have no
route cards**, and **Girona has one structured base**. The depth story is real for Taiwan and
SEQ, partial for Mallorca, and thin for Girona. If those two are the contested pages, they are the
ones that most need route cards and a second base before we claim to beat anyone there.

Across the four briefs: **4 destinations, 12 base notes, 7 route cards, 15 official-source records
(17 destination–source links), 48 month scores and 32 map pins.** That is the unit of production
the expansion plan below assumes.

---

## 3. The competitor inventory

### 3.1 Pages by country

| Country / group | Epic Road Rides | of which places | Cycling Destination | of which third-level | samuraibike |
|---|---:|---:|---:|---:|:--:|
| Spain | 17 | 16 | 22 | 7 | yes |
| Germany | 1 | 0 | 33 | 15 | — |
| France | 10 | 9 | 14 | 3 | — |
| Italy | 9 | 8 | 11 | 1 | — |
| Netherlands | 1 | 0 | 18 | 5 | — |
| United Kingdom | 13 | 12 | 6 | 2 | — |
| Portugal | 4 | 3 | 7 | 0 | — |
| Switzerland | 4 | 3 | 6 | 1 | — |
| Austria | 1 | 0 | 8 | 3 | — |
| Belgium | 3 | 2 | 6 | 2 | — |
| United States | 6 | 5 | 0 | 0 | — |
| Denmark | 2 | 1 | 3 | 0 | — |
| Slovenia | 4 | 3 | 1 | 0 | — |
| Australia | 4 | 3 | 0 | 0 | yes |
| Greece | 1 | 0 | 3 | 0 | — |
| Norway | 3 | 2 | 1 | 0 | — |
| Turkey | 1 | 0 | 3 | 0 | — |
| Colombia | 2 | 1 | 1 | 0 | — |
| Croatia | 2 | 1 | 1 | 0 | — |
| Cyprus | 3 | 2 | 0 | 0 | — |
| Tropical Islands | 3 | 2 | 0 | 0 | — |
| Uruguay | 3 | 2 | 0 | 0 | — |
| Andorra | 1 | 0 | 1 | 0 | — |
| Canada | 2 | 1 | 0 | 0 | — |
| Finland | 1 | 0 | 1 | 0 | — |
| Hungary | 2 | 1 | 0 | 0 | — |
| Iceland | 2 | 1 | 0 | 0 | — |
| Luxembourg | 1 | 0 | 1 | 0 | — |
| Malaysia | 2 | 1 | 0 | 0 | — |
| Mexico | 2 | 1 | 0 | 0 | — |
| Poland | 1 | 0 | 1 | 0 | — |
| Romania | 2 | 1 | 0 | 0 | — |
| Sweden | 1 | 0 | 1 | 0 | — |
| United Arab Emirates | 2 | 1 | 0 | 0 | — |
| Vietnam | 2 | 1 | 0 | 0 | — |
| Albania | 0 | 0 | 1 | 0 | — |
| Armenia | 1 | 0 | 0 | 0 | — |
| Cambodia | 1 | 0 | 0 | 0 | — |
| Chile | 1 | 0 | 0 | 0 | — |
| Cuba | 1 | 0 | 0 | 0 | — |
| Czechia | 0 | 0 | 1 | 0 | — |
| Egypt | 1 | 0 | 0 | 0 | — |
| Ethiopia | 1 | 0 | 0 | 0 | — |
| Georgia | 1 | 0 | 0 | 0 | — |
| India | 1 | 0 | 0 | 0 | — |
| Ireland | 1 | 0 | 0 | 0 | — |
| Japan | 1 | 0 | 0 | 0 | — |
| Mauritius | 1 | 0 | 0 | 0 | — |
| Namibia | 1 | 0 | 0 | 0 | — |
| New Zealand | 1 | 0 | 0 | 0 | — |
| Singapore | 1 | 0 | 0 | 0 | — |
| South Africa | 1 | 0 | 0 | 0 | — |
| South Korea | 1 | 0 | 0 | 0 | — |
| Sri Lanka | 1 | 0 | 0 | 0 | — |
| Taiwan | 1 | 0 | 0 | 0 | yes |
| Thailand | 1 | 0 | 0 | 0 | — |
| **Total pages** | **137** | **83** | **151** | **39** | **4** |

Read the table as follows: Spain is the only market where all three sites are present. Germany is
the biggest single gap (CD has 33 pages, EPR one hub), followed by France, Italy and the
Netherlands. The UK is EPR’s home market (13 pages) and CD has six. Asia is almost empty at CD;
EPR has a broad but shallow set of country hubs.

### 3.2 Epic Road Rides — all 137 pages

Grouped by country. “(hub)” is a country/group landing page, not a place page.

- **Andorra** (1) — [Andorra](https://epicroadrides.com/destinations/cycling-andorra/) (hub)
- **Armenia** (1) — [Armenia](https://epicroadrides.com/destinations/cycling-armenia/) (hub)
- **Australia** (4) — [Australia](https://epicroadrides.com/destinations/cycling-australia/) (hub); [Geelong Surf Coast](https://epicroadrides.com/destinations/cycling-australia/geelong-surf-coast/); [Melbourne](https://epicroadrides.com/destinations/cycling-australia/melbourne/); [Sydney](https://epicroadrides.com/destinations/cycling-australia/sydney/)
- **Austria** (1) — [Austria](https://epicroadrides.com/destinations/cycling-austria/) (hub)
- **Belgium** (3) — [Belgium](https://epicroadrides.com/destinations/cycling-belgium/) (hub); [Brussels](https://epicroadrides.com/destinations/cycling-belgium/brussels/); [Flanders](https://epicroadrides.com/destinations/cycling-belgium/flanders/)
- **Cambodia** (1) — [In Cambodia](https://epicroadrides.com/destinations/cycling-in-cambodia/) (hub)
- **Canada** (2) — [Canada](https://epicroadrides.com/destinations/cycling-canada/) (hub); [Quebec City](https://epicroadrides.com/destinations/cycling-canada/quebec-city/)
- **Chile** (1) — [Chile](https://epicroadrides.com/destinations/chile/) (hub)
- **Colombia** (2) — [Colombia](https://epicroadrides.com/destinations/cycling-colombia/) (hub); [Alto De Letras Region](https://epicroadrides.com/destinations/cycling-colombia/alto-de-letras-region/)
- **Croatia** (2) — [Croatia](https://epicroadrides.com/destinations/cycling-croatia/) (hub); [Zadar Region](https://epicroadrides.com/destinations/cycling-croatia/zadar-region/)
- **Cuba** (1) — [Cuba](https://epicroadrides.com/destinations/cycling-cuba/) (hub)
- **Cyprus** (3) — [Cyprus](https://epicroadrides.com/destinations/cycling-cyprus/) (hub); [Limassol](https://epicroadrides.com/destinations/cycling-cyprus/limassol/); [Paphos](https://epicroadrides.com/destinations/cycling-cyprus/paphos/)
- **Denmark** (2) — [Denmark](https://epicroadrides.com/destinations/cycling-denmark/) (hub); [Faroe Islands](https://epicroadrides.com/destinations/cycling-denmark/faroe-islands/)
- **Egypt** (1) — [Egypt](https://epicroadrides.com/destinations/cycling-egypt/) (hub)
- **Ethiopia** (1) — [Ethiopia](https://epicroadrides.com/destinations/cycling-ethiopia/) (hub)
- **Finland** (1) — [Finland](https://epicroadrides.com/destinations/cycling-finland/) (hub)
- **France** (10) — [France](https://epicroadrides.com/destinations/cycling-france/) (hub); [Alpe d'Huez Region](https://epicroadrides.com/destinations/cycling-france/alpe-d-huez-region/); [Col De Peyresourde Region French Pyrenees](https://epicroadrides.com/destinations/cycling-france/col-de-peyresourde-region-french-pyrenees/); [Col De l'Iseran Region](https://epicroadrides.com/destinations/cycling-france/col-de-l-iseran-region/); [Col Du Tourmalet Region French Pyrenees](https://epicroadrides.com/destinations/cycling-france/col-du-tourmalet-region-french-pyrenees/); [Corsica](https://epicroadrides.com/destinations/cycling-france/corsica/); [Ile De Re](https://epicroadrides.com/destinations/cycling-france/ile-de-re/); [Mont Ventoux Provence](https://epicroadrides.com/destinations/cycling-france/mont-ventoux-provence/); [Morzine](https://epicroadrides.com/destinations/cycling-france/morzine/); [Nice Cote d'Azur](https://epicroadrides.com/destinations/cycling-france/nice-cote-dazur/)
- **Georgia** (1) — [Georgia](https://epicroadrides.com/destinations/cycling-georgia/) (hub)
- **Germany** (1) — [Germany](https://epicroadrides.com/destinations/cycling-germany/) (hub)
- **Greece** (1) — [Greece](https://epicroadrides.com/destinations/cycling-greece/) (hub)
- **Hungary** (2) — [Hungary](https://epicroadrides.com/destinations/cycling-hungary/) (hub); [Budapest](https://epicroadrides.com/destinations/cycling-hungary/budapest/)
- **Iceland** (2) — [Iceland](https://epicroadrides.com/destinations/cycling-iceland/) (hub); [Westfjords](https://epicroadrides.com/destinations/cycling-iceland/westfjords/)
- **India** (1) — [India](https://epicroadrides.com/destinations/cycling-india/) (hub)
- **Ireland** (1) — [Ireland](https://epicroadrides.com/destinations/cycling-ireland/) (hub)
- **Italy** (9) — [Italy](https://epicroadrides.com/destinations/cycling-italy/) (hub); [Dolomites](https://epicroadrides.com/destinations/cycling-italy/dolomites/); [Friuli Venezia Giulia](https://epicroadrides.com/destinations/cycling-italy/friuli-venezia-giulia/); [Prosecco Hills](https://epicroadrides.com/destinations/cycling-italy/prosecco-hills/); [Sardinia](https://epicroadrides.com/destinations/cycling-italy/sardinia/); [Stelvio Pass Region](https://epicroadrides.com/destinations/cycling-italy/stelvio-pass-region/); [Turin And Cuneo Piedmont](https://epicroadrides.com/destinations/cycling-italy/turin-and-cuneo-piedmont/); [Tuscany](https://epicroadrides.com/destinations/cycling-italy/tuscany/); [Verona](https://epicroadrides.com/destinations/cycling-italy/verona/)
- **Japan** (1) — [Japan](https://epicroadrides.com/destinations/cycling-japan/) (hub)
- **Luxembourg** (1) — [Luxembourg](https://epicroadrides.com/destinations/cycling-luxembourg/) (hub)
- **Malaysia** (2) — [Malaysia](https://epicroadrides.com/destinations/cycling-malaysia/) (hub); [Sarawak Borneo](https://epicroadrides.com/destinations/cycling-malaysia/sarawak-borneo/)
- **Mauritius** (1) — [Mauritius](https://epicroadrides.com/destinations/cycling-mauritius/) (hub)
- **Mexico** (2) — [Mexico](https://epicroadrides.com/destinations/cycling-mexico/) (hub); [Puerto Vallarta Bucerias](https://epicroadrides.com/destinations/cycling-mexico/puerto-vallarta-bucerias/)
- **Namibia** (1) — [Namibia](https://epicroadrides.com/destinations/cycling-namibia/) (hub)
- **Netherlands** (1) — [The Netherlands](https://epicroadrides.com/destinations/cycling-the-netherlands/) (hub)
- **New Zealand** (1) — [New Zealand](https://epicroadrides.com/destinations/cycling-new-zealand/) (hub)
- **Norway** (3) — [In Norway](https://epicroadrides.com/destinations/cycling-in-norway/) (hub); [Hamar](https://epicroadrides.com/destinations/cycling-in-norway/hamar/); [Kristiansand Agder](https://epicroadrides.com/destinations/cycling-in-norway/kristiansand-agder/)
- **Poland** (1) — [Poland](https://epicroadrides.com/destinations/cycling-poland/) (hub)
- **Portugal** (4) — [Portugal](https://epicroadrides.com/destinations/cycling-portugal/) (hub); [Algarve](https://epicroadrides.com/destinations/cycling-portugal/algarve/); [Douro Valley](https://epicroadrides.com/destinations/cycling-portugal/douro-valley/); [Viana Do Castelo Northern Portugal](https://epicroadrides.com/destinations/cycling-portugal/viana-do-castelo-northern-portugal/)
- **Romania** (2) — [Romania](https://epicroadrides.com/destinations/cycling-romania/) (hub); [Bucharest](https://epicroadrides.com/destinations/cycling-romania/bucharest/)
- **Singapore** (1) — [Singapore](https://epicroadrides.com/destinations/cycling-singapore/) (hub)
- **Slovenia** (4) — [Slovenia](https://epicroadrides.com/destinations/cycling-slovenia/) (hub); [Julian Alps](https://epicroadrides.com/destinations/cycling-slovenia/julian-alps/); [Ljubljana](https://epicroadrides.com/destinations/cycling-slovenia/ljubljana/); [Vipava Valley](https://epicroadrides.com/destinations/cycling-slovenia/vipava-valley/)
- **South Africa** (1) — [South Africa](https://epicroadrides.com/destinations/south-africa/) (hub)
- **South Korea** (1) — [South Korea](https://epicroadrides.com/destinations/cycling-south-korea/) (hub)
- **Spain** (17) — [Spain](https://epicroadrides.com/destinations/cycling-spain/) (hub); [Andalucia](https://epicroadrides.com/destinations/cycling-spain/andalucia/); [Andalucia Costa Almeria](https://epicroadrides.com/destinations/cycling-spain/cycling-andalucia-costa-almeria/); [Barcelona Region](https://epicroadrides.com/destinations/cycling-spain/barcelona-region/); [Calpe Costa Blanca](https://epicroadrides.com/destinations/cycling-spain/calpe-costa-blanca/); [Catalonia](https://epicroadrides.com/destinations/cycling-spain/catalonia/); [Catalonia Terres De Lebre](https://epicroadrides.com/destinations/cycling-spain/cycling-catalonia-terres-de-lebre/); [Costa Daurada Spain](https://epicroadrides.com/destinations/cycling-spain/cycling-costa-daurada-spain/); [Girona Costa Brava](https://epicroadrides.com/destinations/cycling-spain/girona-costa-brava/); [Gran Canaria](https://epicroadrides.com/destinations/cycling-spain/gran-canaria/); [Granada](https://epicroadrides.com/destinations/cycling-spain/granada/); [In Catalonia Lleida](https://epicroadrides.com/destinations/cycling-spain/cycling-in-catalonia-lleida/); [Lanzarote](https://epicroadrides.com/destinations/cycling-spain/lanzarote/); [Mallorca](https://epicroadrides.com/destinations/cycling-spain/mallorca/); [Seville](https://epicroadrides.com/destinations/cycling-spain/seville/); [Sierra Nevada](https://epicroadrides.com/destinations/cycling-spain/sierra-nevada/); [Tenerife](https://epicroadrides.com/destinations/cycling-spain/tenerife/)
- **Sri Lanka** (1) — [Sri Lanka](https://epicroadrides.com/destinations/cycling-sri-lanka/) (hub)
- **Sweden** (1) — [Sweden](https://epicroadrides.com/destinations/cycling-sweden/) (hub)
- **Switzerland** (4) — [Switzerland](https://epicroadrides.com/destinations/cycling-switzerland/) (hub); [Bern](https://epicroadrides.com/destinations/cycling-switzerland/bern/); [St Moritz Engadin Valley](https://epicroadrides.com/destinations/cycling-switzerland/st-moritz-engadin-valley/); [Verbier](https://epicroadrides.com/destinations/cycling-switzerland/verbier/)
- **Taiwan** (1) — [Taiwan](https://epicroadrides.com/destinations/cycling-taiwan/) (hub)
- **Thailand** (1) — [Thailand](https://epicroadrides.com/destinations/cycling-thailand/) (hub)
- **Tropical Islands** (3) — [Tropical Islands](https://epicroadrides.com/destinations/cycling-tropical-islands/) (hub); [Barbados](https://epicroadrides.com/destinations/cycling-tropical-islands/barbados/); [Seychelles](https://epicroadrides.com/destinations/cycling-tropical-islands/seychelles/)
- **Turkey** (1) — [Turkey](https://epicroadrides.com/destinations/cycling-turkey/) (hub)
- **United Arab Emirates** (2) — [Uae](https://epicroadrides.com/destinations/cycling-uae/) (hub); [Dubai Uae](https://epicroadrides.com/destinations/cycling-uae/cycling-dubai-uae/)
- **United Kingdom** (13) — [Uk](https://epicroadrides.com/destinations/cycling-uk/) (hub); [Brecon Beacons Wales](https://epicroadrides.com/destinations/cycling-uk/brecon-beacons-wales/); [Cornwall Uk](https://epicroadrides.com/destinations/cycling-uk/cornwall-uk/); [Devon Dartmoor](https://epicroadrides.com/destinations/cycling-uk/devon-dartmoor/); [Dorset](https://epicroadrides.com/destinations/cycling-uk/dorset/); [Edinburgh Scotland](https://epicroadrides.com/destinations/cycling-uk/edinburgh-scotland/); [Falkirk](https://epicroadrides.com/destinations/cycling-uk/falkirk/); [Isle Of Man](https://epicroadrides.com/destinations/cycling-uk/isle-of-man/); [Isle Of Wight](https://epicroadrides.com/destinations/cycling-uk/isle-of-wight/); [Lake District](https://epicroadrides.com/destinations/cycling-uk/lake-district/); [Peak District](https://epicroadrides.com/destinations/cycling-uk/peak-district/); [Surrey Hills](https://epicroadrides.com/destinations/cycling-uk/surrey-hills/); [Yorkshire Dales](https://epicroadrides.com/destinations/cycling-uk/yorkshire-dales/)
- **United States** (6) — [Usa](https://epicroadrides.com/destinations/cycling-usa/) (hub); [Boulder Colorado](https://epicroadrides.com/destinations/cycling-usa/boulder-colorado/); [San Francisco](https://epicroadrides.com/destinations/cycling-usa/san-francisco/); [Santa Barbara County](https://epicroadrides.com/destinations/cycling-usa/santa-barbara-county/); [Santa Monica Mountains National Park](https://epicroadrides.com/destinations/cycling-usa/santa-monica-mountains-national-park/); [Tennessee](https://epicroadrides.com/destinations/cycling-usa/tennessee/)
- **Uruguay** (3) — [Uruguay](https://epicroadrides.com/destinations/cycling-uruguay/) (hub); [Maldonado](https://epicroadrides.com/destinations/cycling-uruguay/maldonado/); [Rocha](https://epicroadrides.com/destinations/cycling-uruguay/rocha/)
- **Vietnam** (2) — [Vietnam](https://epicroadrides.com/destinations/cycling-vietnam/) (hub); [Northern Vietnam](https://epicroadrides.com/destinations/cycling-vietnam/northern-vietnam/)

### 3.3 Cycling Destination — all 151 English pages

Grouped by country. “(country)”, “(region)” and “(place)” are the page’s level in CD’s own
hierarchy; a country page is not a destination in the same sense as a place page.

- **Albania** (1) — [Albania](https://cyclingdestination.cc/en/destinations/albania) (country)
- **Andorra** (1) — [Andorra](https://cyclingdestination.cc/en/destinations/andorra) (country)
- **Austria** (8) — [Austria](https://cyclingdestination.cc/en/destinations/austria) (country); [Karinthie](https://cyclingdestination.cc/en/destinations/austria/karinthie) (region); [Salzburgerland](https://cyclingdestination.cc/en/destinations/austria/salzburgerland) (region); [Tirol](https://cyclingdestination.cc/en/destinations/austria/tirol) (region); [Vorarlberg](https://cyclingdestination.cc/en/destinations/austria/vorarlberg) (region); [Grossglockner](https://cyclingdestination.cc/en/destinations/austria/salzburgerland/grossglockner) (place); [Innsbruck](https://cyclingdestination.cc/en/destinations/austria/tirol/innsbruck) (place); [Otztal](https://cyclingdestination.cc/en/destinations/austria/tirol/otztal) (place)
- **Belgium** (6) — [Belgium](https://cyclingdestination.cc/en/destinations/belgium) (country); [Flanders](https://cyclingdestination.cc/en/destinations/belgium/flanders) (region); [Ostbelgien](https://cyclingdestination.cc/en/destinations/belgium/ostbelgien) (region); [Wallonia](https://cyclingdestination.cc/en/destinations/belgium/wallonia) (region); [Flemish Ardennes](https://cyclingdestination.cc/en/destinations/belgium/flanders/flemish-ardennes) (place); [Heuvelland West Wing](https://cyclingdestination.cc/en/destinations/belgium/flanders/heuvelland-west-wing) (place)
- **Colombia** (1) — [Colombia](https://cyclingdestination.cc/en/destinations/colombia) (country)
- **Croatia** (1) — [Croatia](https://cyclingdestination.cc/en/destinations/croatia) (country)
- **Czechia** (1) — [Czechia](https://cyclingdestination.cc/en/destinations/czechia) (country)
- **Denmark** (3) — [Denmark](https://cyclingdestination.cc/en/destinations/denmark) (country); [Funen](https://cyclingdestination.cc/en/destinations/denmark/funen) (region); [Sjaelland](https://cyclingdestination.cc/en/destinations/denmark/sjaelland) (region)
- **Finland** (1) — [Finland](https://cyclingdestination.cc/en/destinations/finland) (country)
- **France** (14) — [France](https://cyclingdestination.cc/en/destinations/france) (country); [Ardeche](https://cyclingdestination.cc/en/destinations/france/ardeche) (region); [Corsica](https://cyclingdestination.cc/en/destinations/france/corsica) (region); [French Alps](https://cyclingdestination.cc/en/destinations/france/french-alps) (region); [French Flanders](https://cyclingdestination.cc/en/destinations/france/french-flanders) (region); [Jury](https://cyclingdestination.cc/en/destinations/france/jury) (region); [Mont Ventoux](https://cyclingdestination.cc/en/destinations/france/mont-ventoux) (region); [Provence](https://cyclingdestination.cc/en/destinations/france/provence) (region); [Pyrenees](https://cyclingdestination.cc/en/destinations/france/pyrenees) (region); [Vendee](https://cyclingdestination.cc/en/destinations/france/vendee) (region); [Vosges](https://cyclingdestination.cc/en/destinations/france/vosges) (region); [Alpe Dhuez Bourg Deuxans](https://cyclingdestination.cc/en/destinations/france/french-alps/alpe-dhuez-bourg-deuxans) (place); [Annecy Haute Savoie](https://cyclingdestination.cc/en/destinations/france/french-alps/annecy-haute-savoie) (place); [Savoie](https://cyclingdestination.cc/en/destinations/france/french-alps/savoie) (place)
- **Germany** (33) — [Germany](https://cyclingdestination.cc/en/destinations/germany) (country); [Allgau](https://cyclingdestination.cc/en/destinations/germany/allgau) (region); [Baden Wurttemberg](https://cyclingdestination.cc/en/destinations/germany/baden-wurttemberg) (region); [Bavaria](https://cyclingdestination.cc/en/destinations/germany/bavaria) (region); [Berlin](https://cyclingdestination.cc/en/destinations/germany/berlin) (region); [Brandenburg](https://cyclingdestination.cc/en/destinations/germany/brandenburg) (region); [Bremen](https://cyclingdestination.cc/en/destinations/germany/bremen) (region); [Hamburg](https://cyclingdestination.cc/en/destinations/germany/hamburg) (region); [Hesse](https://cyclingdestination.cc/en/destinations/germany/hesse) (region); [Lower Saxony](https://cyclingdestination.cc/en/destinations/germany/lower-saxony) (region); [Mecklenburg Western Pomerania](https://cyclingdestination.cc/en/destinations/germany/mecklenburg-western-pomerania) (region); [North Rhine Westphalia](https://cyclingdestination.cc/en/destinations/germany/north-rhine-westphalia) (region); [Rhineland Palatinate](https://cyclingdestination.cc/en/destinations/germany/rhineland-palatinate) (region); [Saarland](https://cyclingdestination.cc/en/destinations/germany/saarland) (region); [Saxony](https://cyclingdestination.cc/en/destinations/germany/saxony) (region); [Saxony Anhalt](https://cyclingdestination.cc/en/destinations/germany/saxony-anhalt) (region); [Schleswig Holstein](https://cyclingdestination.cc/en/destinations/germany/schleswig-holstein) (region); [Thuringen](https://cyclingdestination.cc/en/destinations/germany/thuringen) (region); [Bavarian Forest](https://cyclingdestination.cc/en/destinations/germany/bavaria/bavarian-forest) (place); [Berchtesgaden Land](https://cyclingdestination.cc/en/destinations/germany/bavaria/berchtesgaden-land) (place); [Black Forest](https://cyclingdestination.cc/en/destinations/germany/baden-wurttemberg/black-forest) (place); [Dusseldorf And The Lower Rhine](https://cyclingdestination.cc/en/destinations/germany/north-rhine-westphalia/dusseldorf-and-the-lower-rhine) (place); [Eifel](https://cyclingdestination.cc/en/destinations/germany/rhineland-palatinate/eifel) (place); [Fichtel Mountains](https://cyclingdestination.cc/en/destinations/germany/bavaria/fichtel-mountains) (place); [Harz](https://cyclingdestination.cc/en/destinations/germany/saxony-anhalt/harz) (place); [Kraichgau Stromberg](https://cyclingdestination.cc/en/destinations/germany/baden-wurttemberg/kraichgau-stromberg) (place); [Moezel](https://cyclingdestination.cc/en/destinations/germany/rhineland-palatinate/moezel) (place); [Mountainous Land](https://cyclingdestination.cc/en/destinations/germany/north-rhine-westphalia/mountainous-land) (place); [Munsterland](https://cyclingdestination.cc/en/destinations/germany/north-rhine-westphalia/munsterland) (place); [Sauerland](https://cyclingdestination.cc/en/destinations/germany/north-rhine-westphalia/sauerland) (place); [Saxon Switzerland](https://cyclingdestination.cc/en/destinations/germany/saxony/saxon-switzerland) (place); [Teutoburger Wald](https://cyclingdestination.cc/en/destinations/germany/north-rhine-westphalia/teutoburger-wald) (place); [Upper Bavaria](https://cyclingdestination.cc/en/destinations/germany/bavaria/upper-bavaria) (place)
- **Greece** (3) — [Greece](https://cyclingdestination.cc/en/destinations/greece) (country); [Crete](https://cyclingdestination.cc/en/destinations/greece/crete) (region); [Northern Greece](https://cyclingdestination.cc/en/destinations/greece/northern-greece) (region)
- **Italy** (11) — [Italy](https://cyclingdestination.cc/en/destinations/italy) (country); [Abruzzo 2](https://cyclingdestination.cc/en/destinations/italy/abruzzo-2) (region); [Bormio](https://cyclingdestination.cc/en/destinations/italy/bormio) (region); [Dolomites](https://cyclingdestination.cc/en/destinations/italy/dolomites) (region); [Friuli Venezia Giulia](https://cyclingdestination.cc/en/destinations/italy/friuli-venezia-giulia) (region); [Liguria](https://cyclingdestination.cc/en/destinations/italy/liguria) (region); [Piedmont](https://cyclingdestination.cc/en/destinations/italy/piedmont) (region); [Sardinia](https://cyclingdestination.cc/en/destinations/italy/sardinia) (region); [Sicily](https://cyclingdestination.cc/en/destinations/italy/sicily) (region); [Tuscany](https://cyclingdestination.cc/en/destinations/italy/tuscany) (region); [Land Of Pisa](https://cyclingdestination.cc/en/destinations/italy/tuscany/land-of-pisa) (place)
- **Luxembourg** (1) — [Luxembourg](https://cyclingdestination.cc/en/destinations/luxembourg) (country)
- **Netherlands** (18) — [Netherlands](https://cyclingdestination.cc/en/destinations/netherlands) (country); [Drenthe](https://cyclingdestination.cc/en/destinations/netherlands/drenthe) (region); [Flevoland](https://cyclingdestination.cc/en/destinations/netherlands/flevoland) (region); [Frisia](https://cyclingdestination.cc/en/destinations/netherlands/frisia) (region); [Gelderland](https://cyclingdestination.cc/en/destinations/netherlands/gelderland) (region); [Groningen](https://cyclingdestination.cc/en/destinations/netherlands/groningen) (region); [Limburg](https://cyclingdestination.cc/en/destinations/netherlands/limburg) (region); [North Brabant](https://cyclingdestination.cc/en/destinations/netherlands/north-brabant) (region); [North Holland](https://cyclingdestination.cc/en/destinations/netherlands/north-holland) (region); [Overijssel](https://cyclingdestination.cc/en/destinations/netherlands/overijssel) (region); [South Holland](https://cyclingdestination.cc/en/destinations/netherlands/south-holland) (region); [Utrecht](https://cyclingdestination.cc/en/destinations/netherlands/utrecht) (region); [Zeeland](https://cyclingdestination.cc/en/destinations/netherlands/zeeland) (region); [Achterhoek](https://cyclingdestination.cc/en/destinations/netherlands/gelderland/achterhoek) (place); [Nijmegen](https://cyclingdestination.cc/en/destinations/netherlands/gelderland/nijmegen) (place); [South Limburg](https://cyclingdestination.cc/en/destinations/netherlands/limburg/south-limburg) (place); [Utrechtse Heuvelrug](https://cyclingdestination.cc/en/destinations/netherlands/utrecht/utrechtse-heuvelrug) (place); [Veluwe](https://cyclingdestination.cc/en/destinations/netherlands/gelderland/veluwe) (place)
- **Norway** (1) — [Norway](https://cyclingdestination.cc/en/destinations/norway) (country)
- **Poland** (1) — [Poland](https://cyclingdestination.cc/en/destinations/poland) (country)
- **Portugal** (7) — [Portugal](https://cyclingdestination.cc/en/destinations/portugal) (country); [Alentejo](https://cyclingdestination.cc/en/destinations/portugal/alentejo) (region); [Algarve](https://cyclingdestination.cc/en/destinations/portugal/algarve) (region); [Central Portugal](https://cyclingdestination.cc/en/destinations/portugal/central-portugal) (region); [Lisbon](https://cyclingdestination.cc/en/destinations/portugal/lisbon) (region); [Madeira](https://cyclingdestination.cc/en/destinations/portugal/madeira) (region); [Northern Portugal](https://cyclingdestination.cc/en/destinations/portugal/northern-portugal) (region)
- **Slovenia** (1) — [Slovenia](https://cyclingdestination.cc/en/destinations/slovenia) (country)
- **Spain** (22) — [Spain](https://cyclingdestination.cc/en/destinations/spain) (country); [Andalusia](https://cyclingdestination.cc/en/destinations/spain/andalusia) (region); [Aragon](https://cyclingdestination.cc/en/destinations/spain/aragon) (region); [Asturias](https://cyclingdestination.cc/en/destinations/spain/asturias) (region); [Balearic Islands](https://cyclingdestination.cc/en/destinations/spain/balearic-islands) (region); [Catalonia](https://cyclingdestination.cc/en/destinations/spain/catalonia) (region); [Costa Blanca](https://cyclingdestination.cc/en/destinations/spain/costa-blanca) (region); [Galicia](https://cyclingdestination.cc/en/destinations/spain/galicia) (region); [Gran Canaria](https://cyclingdestination.cc/en/destinations/spain/gran-canaria) (region); [Lanzarote](https://cyclingdestination.cc/en/destinations/spain/lanzarote) (region); [Murcia](https://cyclingdestination.cc/en/destinations/spain/murcia) (region); [Picos De Europa](https://cyclingdestination.cc/en/destinations/spain/picos-de-europa) (region); [Tenerife](https://cyclingdestination.cc/en/destinations/spain/tenerife) (region); [The Basque Country](https://cyclingdestination.cc/en/destinations/spain/the-basque-country) (region); [Valencia](https://cyclingdestination.cc/en/destinations/spain/valencia) (region); [Costa Brava](https://cyclingdestination.cc/en/destinations/spain/catalonia/costa-brava) (place); [Costa Daurada](https://cyclingdestination.cc/en/destinations/spain/catalonia/costa-daurada) (place); [Girona](https://cyclingdestination.cc/en/destinations/spain/catalonia/girona) (place); [Granada Sierra Nevada](https://cyclingdestination.cc/en/destinations/spain/andalusia/granada-sierra-nevada) (place); [Ibiza](https://cyclingdestination.cc/en/destinations/spain/balearic-islands/ibiza) (place); [Lands Of Lleida](https://cyclingdestination.cc/en/destinations/spain/catalonia/lands-of-lleida) (place); [Mallorca](https://cyclingdestination.cc/en/destinations/spain/balearic-islands/mallorca) (place)
- **Sweden** (1) — [Sweden](https://cyclingdestination.cc/en/destinations/sweden) (country)
- **Switzerland** (6) — [Switzerland](https://cyclingdestination.cc/en/destinations/switzerland) (country); [Andermatt](https://cyclingdestination.cc/en/destinations/switzerland/andermatt) (region); [Graubunden](https://cyclingdestination.cc/en/destinations/switzerland/graubunden) (region); [Valais](https://cyclingdestination.cc/en/destinations/switzerland/valais) (region); [Vaud](https://cyclingdestination.cc/en/destinations/switzerland/vaud) (region); [Crans Montana](https://cyclingdestination.cc/en/destinations/switzerland/valais/crans-montana) (place)
- **Turkey** (3) — [Turkey](https://cyclingdestination.cc/en/destinations/turkey) (country); [Antalya](https://cyclingdestination.cc/en/destinations/turkey/antalya) (region); [Izmir](https://cyclingdestination.cc/en/destinations/turkey/izmir) (region)
- **United Kingdom** (6) — [United Kingdom](https://cyclingdestination.cc/en/destinations/united-kingdom) (country); [England](https://cyclingdestination.cc/en/destinations/united-kingdom/england) (region); [Scotland](https://cyclingdestination.cc/en/destinations/united-kingdom/scotland) (region); [Wales](https://cyclingdestination.cc/en/destinations/united-kingdom/wales) (region); [Scottish Borders](https://cyclingdestination.cc/en/destinations/united-kingdom/scotland/scottish-borders) (place); [Scottish Highlands](https://cyclingdestination.cc/en/destinations/united-kingdom/scotland/scottish-highlands) (place)

### 3.4 The full list as data

- [`data/competitor-locations.csv`](data/competitor-locations.csv) — 288 rows:
  competitor, level, country, region, name, URL.
- [`data/official-cycling-sources.csv`](data/official-cycling-sources.csv) — 52 official and
  tourism sources with HTTP status, coverage note, editorial value and source type.

---

## 4. Head to head on our four

### Taiwan — we lead, and it is not close

EPR has a Taiwan country hub and no place pages. CD has no Taiwan page at all. We have four
bases, six route cards, a full month table, costs, airports, 15 pins and four official sources
including Taiwan Bike’s Route No. 1 and two open-data records. This is the clearest “beat” in the
set. The risk is not competition; it is that the page is still a draft and no field note backs it.

### South East Queensland — we lead by default, but the lead is narrow

EPR covers Australia at country level and has Sydney, Melbourne and Geelong — not Queensland. CD
has no Australia page. We have the only structured SEQ brief in the set: Brisbane, the Gold Coast
hinterland and the Sunshine Coast, the Brisbane Valley Rail Trail and the hinterland climbs. But
we have **one route card** for the region, against six for Taiwan. The lead is real; the depth is
not yet consistent.

### Mallorca — contested, and we are at parity on coverage

Both competitors have a Mallorca page. We have four base notes (Port de Pollença, Sóller, Palma,
Alcúdia), four official source records, month scores and costs — but **no route cards**. On
structure we can win; on first-hand authority and route files we do not. The correct claim is
“more comparable”, not “better”.

### Girona — contested, and currently our weakest brief

Both competitors have Girona (EPR as “Girona Costa Brava”, CD as a place under Catalonia). We have
one base, no route cards, four official sources and a strong month table. Structurally it is still
a useful page, but it is the page most exposed to a head-to-head comparison. Before expansion,
Girona needs the same treatment as Taiwan: at least two more bases and three to five route cards.

**Verdict on the four:** 2 leads (Taiwan, SEQ), 2 parity contests (Mallorca, Girona). The library
does not “match” Epic Road Rides or Cycling Destination, and should not say it does. It matches
them on the two places where all three compete, and beats them on the two places they do not
cover properly.

---

## 5. Match, beat or trail by market

| Market | samuraibike | Epic Road Rides | Cycling Destination | Verdict |
|---|---|---|---|---|
| Taiwan | 1 deep brief | 1 country hub | none | **Beat** |
| Australia / Queensland | 1 deep brief | 4 pages, no Queensland | none | **Beat on SEQ; trail on Australia** |
| Spain / Balearics / Catalonia | 2 briefs | 17 pages | 22 pages | **Trail on breadth; parity on Mallorca/Girona** |
| France | none | 10 pages | 14 pages | **Trail** |
| Italy | none | 9 pages | 11 pages | **Trail** |
| Germany | none | 1 hub | 33 pages | **Trail, badly** |
| Netherlands / Belgium | none | 4 pages | 24 pages | **Trail, badly** |
| Switzerland / Austria | none | 5 pages | 14 pages | **Trail** |
| Nordics (DK, SE, NO, FI, IS) | none | 8 pages | 6 pages | **Trail** |
| Portugal | none | 4 pages | 7 pages | **Trail** |
| UK / Ireland | none | 14 pages | 6 pages | **Trail** |
| Asia outside Taiwan | none | ~10 country hubs | none | **Open field at CD; EPR shallow** |
| Americas | none | 10 pages | 1 page | **Trail, but CD is weak** |
| Africa / Middle East | none | 9 pages | 3 pages | **Trail; low priority** |

The pattern is clear. We lead where the competitors are absent or shallow (Taiwan, Queensland),
tie where all three have a page (Mallorca, Girona), and trail everywhere else. Expansion should
therefore be chosen for **where a structured brief can win**, not for where the competitors
already have the most pages.

---

## 6. Official and tourism cycling sources

This is the part the brief asked for: use as many official and tourism sources as possible, and
find the better-hidden ones. The atlas below is deliberately broader than the four current
destinations, because it is also the evidence base for expansion.

**The gold standard is still Switzerland.** SwitzerlandMobility publishes nine national routes,
regional routes, signposting, stage planning and GPX in one place. Austria, Germany, France and
Flanders are close. The better-hidden sources are not worse; they are simply less famous:

- **Flanders** — a signed node network and the classic climbs, with route pages that a road rider
  can actually use.
- **Denmark** — national routes and a family/coastal product, not just a list of bike paths.
- **Netherlands** — the fietsknooppunten node network, the model that Flanders and others copied.
- **Luxembourg** — 600 km of signed routes and 700 km of MTB in a country most riders skip.
- **Czechia** — 40,000 km of marked routes, four EuroVelo routes and Cyclists Welcome stays.
- **Slovenia** — road, MTB, trekking and long-distance pages, plus the Alpe Adria and Slovenia
  Green routes.
- **Poland** — Green Velo, Velo Baltica and Velo Dunajec, spread across regional pages rather than
  one national map.
- **Estonia** — EuroVelo 10, 11 and 13, the islands, bikepacking and train/bus bike carriage.
- **Japan** — JNTO’s National Cycle Routes and a full course list, in English.
- **Quebec** — Route Verte’s 5,300 km network, with services and maps.
- **Taiwan** — Route No. 1 plus open data; still the best official cycling source in Asia.
- **Queensland** — the Brisbane Valley Rail Trail, Gold Coast and Sunshine Coast in one state
  tourism source.
- **New Zealand** — the Great Rides, with grades and shuttles.
- **Otago Central Rail Trail** and the **Erie Canalway Trail** — single-route sources that are
  more useful than a national hub for the place they cover.

### 6.1 National, regional and government sources

| Country / region | Publisher | Source | Status | What it covers | Editorial value |
|---|---|---|---:|---|---|
| Switzerland | SwitzerlandMobility | [link](https://www.schweizmobil.ch/en/cycling-in-switzerland.html) | 200 | Nine national routes, regional routes, signposting, stage planning, GPX and bike-friendly services. | High |
| Austria | Holidays in Austria | [link](https://www.austria.info/en-us/activities/cycling) | 200 | National cycling hub split into road, leisure, mountain, gravel and e-bike; links the Danube, Alpe Adria and Via Claudia routes. | High |
| Germany | Germany Travel (DZT) | [link](https://www.germany.travel/en/nature-outdoor-activities/cycling.html) | 200 | More than 320 long-distance routes, the 14-route D-network, certified CycleTravelRegions and Bett+Bike accommodation. | High |
| France | France Vélo Tourisme | [link](https://www.francevelotourisme.com/) | 200 | National véloroutes portal with stages, services, maps and GPX; the entry point for Loire, Véloscénic and the major French routes. | High |
| Spain | Spain by Bike (Ministry of Transport) | [link](https://www.spainbybike.es/en/) | 200 | State aggregator of Vías Verdes, Caminos Naturales, EuroVelo and regional routes, with per-route GPX and a condition disclaimer. | High |
| Spain | Turespaña / spain.info | [link](https://www.spain.info/en/) | 200 | National tourism content and the Cicloturismo brochure; broader travel planning rather than route files. | Medium |
| Portugal | Visit Portugal | [link](https://www.visitportugal.com/en/experiences/cycling) | 200 | Cycling experiences and regional route inspiration, including the Alentejo and Algarve. | Medium |
| Italy | Italia.it | [link](https://www.italia.it/en/italy/things-to-do/bycicle-touring-italy) | 200 | National cycling tourism hub covering the Alps, Dolomites, Tuscany, Sardinia and the south. The publisher spells the URL “bycicle”. | High |
| Flanders | Visit Flanders | [link](https://www.visitflanders.com/en/cycle-routes) | 200 | The Flemish node network, themed routes and the classic cobbled climbs; one of the best regional cycling sites in Europe. | High |
| Denmark | VisitDenmark | [link](https://www.visitdenmark.com/denmark/things-do/cycling/cycling-routes-denmark) | 200 | National cycling routes, coastal and family routes, and the Danish “cycling holiday” product. | High |
| Netherlands | Nederland Fietsland | [link](https://www.nederlandfietsland.nl/english/) | 200 | The national fietsknooppunten node network and route planner; the model for signed junction cycling. | High |
| Ireland | Discover Ireland | [link](https://www.discoverireland.ie/things-to-do/cycling) | 200 | Greenways, the Wild Atlantic Way by bike and regional route guides. | Medium |
| Slovenia | I feel Slovenia | [link](https://www.slovenia.info/en/things-to-do/active-holidays/biking) | 200 | Road, mountain, trekking, long-distance and family biking, plus bike parks and Slovenia Green routes. | High |
| Croatia | Croatia.hr | [link](https://www.croatia.hr/en-gb/outdoors-and-active-holidays/cycling) | 200 | Coastal and inland cycling, including Istria, Dalmatia and the islands. | Medium |
| Türkiye | GoTürkiye | [link](https://goturkiye.com/cycling) | 200 | National cycling routes and experiences, including the Aegean and Anatolian routes. | Medium |
| Cyprus | Visit Cyprus | [link](https://www.visitcyprus.com/uncategorised/cycling/) | 200 | Island road and mountain routes, with winter riding as the selling point. | Medium |
| Taiwan | Taiwan Bike (Tourism Administration) | [link](https://taiwanbike.tw/en/travel/country/) | 200 | Cycling Route No. 1, the national route network, supply stations, rental points and open data. | High |
| New Zealand | NZ Cycle Trail | [link](https://www.nzcycletrail.com/) | 200 | The Great Rides network with trail grades, services, shuttles and trip planning. | High |
| Canada | Route Verte (Québec) | [link](https://www.routeverte.com/en/) | 200 | Québec’s 5,300 km signed network, with route sections, services and maps. | High |
| Canada | Destination Canada Media Centre | [link](https://media.canada.travel/en-US/experiences/cycling-routes) | 200 | National cycling-route inspiration: Cabot Trail, Vancouver Seawall, the Great Trail. A media centre, not a consumer planner. | Low |
| Sweden | Visit Sweden | [link](https://visitsweden.com/what-to-do/nature-outdoors/biking/swedens-best-cycling-routes) | 200 | National and regional routes, including the Göta Canal Trail (European Cycle Route of the Year 2025). | High |
| Scotland | VisitScotland | [link](https://www.visitscotland.com/things-to-do/active-adventure/cycling) | 200 | National Cycle Network routes, about 700 miles of traffic-free path, railway paths and the Hebridean Way. | Medium |
| Wales | Visit Wales | [link](https://www.visitwales.com/things-do/adventure-and-activities/cycling-mountain-biking) | 200 | Road, family, mountain-bike and long-distance routes, including Lôn Las Cymru and the Taff Trail. | Medium |
| Czechia | VisitCzechia | [link](https://www.visitczechia.com/en-us/things-to-do/category-group-pages/active-holiday/summer-activities/cycling-experiences) | 200 | More than 40,000 km of marked routes, four EuroVelo routes, Cyclists Welcome accommodation and e-bike stations. | High |
| Poland | Poland Travel | [link](https://www.poland.travel/en/cycle-the-summer) | 200 | Regional routes, Green Velo, Velo Baltica, Velo Dunajec and Małopolska; a good long-tail source rather than one national map. | High |
| Estonia | Visit Estonia | [link](https://visitestonia.com/en/what-to-do/a-complete-guide-to-cycling-in-estonia) | 200 | EuroVelo 10, 11 and 13, the islands, bikepacking, rentals, train and bus bike carriage. | High |
| Japan | JNTO — Japan Cycling | [link](https://www.japan.travel/en/sports/cycling) | 200 | National Cycle Routes, a course list by region, rules of the road, rentals and touring guides. | High |
| Luxembourg | Visit Luxembourg | [link](https://www.visitluxembourg.com/experience-luxembourg/nature-outdoors/cycling) | 200 | About 600 km of signed cycling routes, 700 km of MTB, the PC network and GPX downloads. | High |
| Iceland | Visit Iceland | [link](https://www.visiticeland.com/article/cycling) | 200 | Ring Road and highland cycling, with honest warnings about weather, gravel and unbridged rivers. | High |
| Australia | Queensland.com | [link](https://www.queensland.com/in/en/things-to-do/adventure/cycling) | 200 | Brisbane Valley Rail Trail, Brisbane, Gold Coast, Sunshine Coast, Cairns MTB and bike hire. | High |
| Greece | Visit Greece | [link](https://www.visitgreece.gr/en/experiences/nature/cycling) | 200 | National cycling experiences and regional routes. | Medium |
| Austria | Danube Cycle Path (Donau Österreich) | [link](https://www.donau-oesterreich.at/en/danube-cycle-path) | 200 | Passau to Vienna stages, maps, current closures and Bett+Bike accommodation. | High |
| South Korea | Korea By Bike | [link](https://www.koreabybike.com/) | 403 (bot-blocked) | Korea Tourism Organization route and booking site; the checker is blocked, so the URL is manually confirmed but not content-verified. | High |
| Norway | Visit Norway | [link](https://www.visitnorway.com/things-to-do/active-holidays/cycling/) | 403 (bot-blocked) | National cycling hub; bot-blocked, so the URL is manually confirmed but not content-verified. | Medium |
| England | VisitEngland | [link](https://www.visitengland.com/things-to-do/cycling) | 403 (bot-blocked) | National cycling hub; bot-blocked, so the URL is manually confirmed but not content-verified. | Medium |
| New Zealand | NewZealand.com | [link](https://www.newzealand.com/int/cycling/) | 403 (bot-blocked) | National cycling hub; bot-blocked. The NZ Cycle Trail is the better-verified source anyway. | Medium |
| Malta | Visit Malta | [link](https://www.visitmalta.com/en/cycling/) | 403 (bot-blocked) | National cycling hub; bot-blocked, so the URL is manually confirmed but not content-verified. | Low |

### 6.2 Route bodies and route-specific sources

| Country / region | Publisher | Source | Status | What it covers | Editorial value |
|---|---|---|---:|---|---|
| Europe | EuroVelo | [link](https://en.eurovelo.com/) | 200 | 17 certified long-distance routes, about 90,000 km, with stage maps and country-by-country guidance. | High |
| Europe | EuroVelo 6 — Atlantic–Black Sea | [link](https://en.eurovelo.com/ev6) | 200 | The Loire, Rhine and Danube corridor; the backbone for France, Germany, Austria and beyond. | High |
| Europe | EuroVelo 7 — Sun Route | [link](https://en.eurovelo.com/ev7) | 200 | Norway to Malta, including the Elbe and the Czech sections. | High |
| Europe | EuroVelo 8 — Mediterranean Route | [link](https://en.eurovelo.com/ev8) | 200 | Spain, France, Italy, Slovenia, Croatia, Greece and Cyprus. | High |
| Europe | EuroVelo 15 — Rhine Route | [link](https://en.eurovelo.com/ev15) | 200 | Switzerland, Germany, France and the Netherlands along the Rhine. | High |
| Alps–Adriatic | Alpe Adria Radweg | [link](https://www.alpe-adria-radweg.com/en/) | 200 | Salzburg to Grado, 410 km, with stages, GPX and a route-specific service directory. | High |
| Alps | Via Claudia Augusta | [link](https://www.viaclaudia.org/en/) | 200 | Danube to the Po and the Adriatic, 700 km, with variants and GPX. | High |
| Germany / Czechia | Elbe Cycle Route | [link](https://www.elberadweg.de/) | 200 | The 1,300 km Elbe route, with stage maps and a service directory. | High |
| France | Loire à Vélo | [link](https://www.loireavelo.fr/) | 200 | 900 km from Cuffy to Saint-Brevin, with GPS, services and the Accueil Vélo label. French-first, with an English menu. | High |
| France | Véloscénic | [link](https://www.veloscenic.com/) | 200 | Paris to Mont-Saint-Michel, 450 km, with stages and GPX. | High |
| Austria / Germany | Inn Cycle Path | [link](https://www.innradweg.com/) | 200 | About 520 km from the Engadin to Passau, with stages and services. | High |
| Germany / Austria / Switzerland | Lake Constance Cycle Path | [link](https://www.bodensee-radweg.com/) | 200 | The 260 km lake loop, with stages, ferries and bike-friendly stays. | High |
| New Zealand | Otago Central Rail Trail | [link](https://www.otagocentralrailtrail.co.nz/) | 200 | 152 km, grade 1–2, with shuttles, hire and accommodation. | High |
| United States | Erie Canalway Trail | [link](https://www.eriecanalway.org/) | 200 | About 360 miles across New York State, with maps, services and trail conditions. | High |
| United States | Adventure Cycling Association | [link](https://www.adventurecycling.org/routes/) | 200 | The US national route network and printed maps; a nonprofit, not a tourism board. | Medium |

### 6.3 What the atlas does and does not prove

- It proves the publisher exists and the URL answered on 7 December 2026. It does not prove every
  route on the page is open, signed or current; that is the publisher’s job and the page should
  say so, as the existing source blocks do.
- A 200 is not an endorsement. Some tourism pages are thin marketing; some route bodies publish
  GPX, stages and services. The “editorial value” column is our judgement, not the publisher’s.
- Five sources are 403 to automated checks. They are kept because they are the right publisher for
  the place, but a page that uses them must carry the same “publisher blocks automated checks”
  note used in `src/data/officialRoutes.ts`.

---

## 7. Expansion shortlist

Chosen on four tests: an official source that answered 200; at least one competitor already
covering it (proof of demand); a season or riding style that complements the existing four; and a
research cost we can pay with the existing brief schema. Rank is a recommendation, not a score.

### Tier 1 — build next

| Rank | Destination | Why now | Official source | Competitor proof | Season |
|---|---|---|---|---|---|
| 1 | **Switzerland** | Arguably the best official route body in the world, and the alpine counterweight to Taiwan. | SwitzerlandMobility (200) | EPR 4, CD 6 | May–Oct |
| 2 | **Slovenia** | The best “hidden rich country” bet: Alpe Adria, Julian Alps, low costs, compact. | I feel Slovenia (200), Alpe Adria (200) | EPR 4, CD 1 | May–Sep |
| 3 | **Denmark** | Family/coastal/gravel, easy logistics, a summer product the current four do not cover. | VisitDenmark (200) | EPR 2, CD 3 | May–Sep |
| 4 | **Japan** | Asia differentiation beyond Taiwan; JNTO has a real route system; CD is absent. | JNTO (200) | EPR 1 hub, CD 0 | Mar–May, Oct–Nov |

### Tier 2 — the next six

| Destination | Why | Official source | Competitor proof |
|---|---|---|---|
| **Austria / Tirol** | Road and gravel; Danube, Alpe Adria and Via Claudia all converge. | Austria.info (200), Danube (200) | EPR 1, CD 8 |
| **Italy — Dolomites / Tuscany** | Proven demand and a strong national source; crowded, so the brief must be better. | Italia.it (200) | EPR 9, CD 11 |
| **France — Loire / Alps** | Two different products: family river route and alpine road. | France Vélo Tourisme (200), Loire à Vélo (200) | EPR 10, CD 14 |
| **Flanders** | The classics, cobbles and a node network; a natural road audience. | Visit Flanders (200) | EPR 3, CD 6 |
| **Czechia** | 40,000 km of marked routes and a low-cost, low-traffic alternative. | VisitCzechia (200), Elbe (200) | EPR 0, CD 1 |
| **New Zealand** | A Great Rides product and a southern-hemisphere season that mirrors SEQ. | NZ Cycle Trail (200), Otago (200) | EPR 1, CD 0 |

### Tier 3 — keep on the watchlist

Canada/Quebec (Route Verte, EPR 2, CD 0), Portugal (EPR 4, CD 7), Sweden (EPR 1, CD 1),
Scotland and Wales (EPR 13 UK, CD 6), Iceland (EPR 2, CD 0), Estonia (EPR 0, CD 0), Luxembourg
(EPR 1, CD 1), Poland (EPR 1, CD 1), South Korea (EPR 1, CD 0, source 403), Croatia (EPR 2, CD 1),
Greece (EPR 1, CD 3), Türkiye (EPR 1, CD 3), Ireland (EPR 1, CD 0).

### What “build” means

One destination is one brief with the same schema as the existing four: 3–4 bases with notes,
3–6 route cards, 3–5 official source records, 12 month scores, a cost band, airports and 8–15 map
pins. No new page type, no new data model. The constraint is research, not code.

---

## 8. What would change the verdict

1. **Field notes.** Neither competitor’s breadth can be answered by structured fields alone. One
   dated, first-hand note per destination would do more for the “match or beat” argument than ten
   more pages.
2. **Route cards for Girona and Mallorca.** The two contested pages are currently the weakest on
   route depth. Fixing them converts “parity” into a defensible lead.
3. **Official GPX where the publisher allows it.** Taiwan has no working official GPX; Spain and
   France do. A “download the official trace” link, where the licence permits, is a concrete
   advantage over a prose page.
4. **Ten destinations, not 130.** The winnable position is a curated ten with visible verification,
   not a long tail of templated pages. The 2025–26 search updates punish the latter anyway.

---
