import json, re, urllib.request, urllib.error, ssl, concurrent.futures
candidates = {
'SwitzerlandMobility':'https://www.schweizmobil.ch/en/cycling-in-switzerland.html',
'Switzerland Tourism cycling':'https://www.myswitzerland.com/en/experiences/cycling/',
'Austria Tourism cycling':'https://www.austria.info/en/activities/cycling',
'Tirol cycling':'https://www.tirol.at/en/cycling',
'Radurlaub Austria':'https://www.radurlaub-austria.at/',
'Germany.travel cycling':'https://www.germany.travel/en/active-holidays/cycling.html',
'Deutschland per Rad':'https://www.deutschland-per-rad.de/',
'France Vélo Tourisme':'https://www.francevelotourisme.com/',
'Vélo & Territoires':'https://www.velo-territoires.org/',
'Spain by Bike':'https://www.spainbybike.es/en/',
'Spain.info cycling':'https://www.spain.info/en/activities/cycling/',
'Visit Portugal cycling':'https://www.visitportugal.com/en/experiencias/cycling',
'Rota Vicentina':'https://www.rotavicentina.com/en/',
'Italia.it cycling':'https://www.italia.it/en/italy/things-to-do/cycling',
'Slovenia.info cycling':'https://www.slovenia.info/en/things-to-do/active-holidays/cycling',
'Cycling in Slovenia':'https://cyclinginslovenia.com/en/destinations',
'Croatia.hr cycling':'https://croatia.hr/en-GB/experiences/active/cycling',
'Visit Flanders cycling':'https://www.visitflanders.com/en/things-to-do/cycling',
'Visit Wallonia cycling':'https://www.visitwallonia.be/en/cycling',
'Visit Luxembourg cycling':'https://www.visitluxembourg.com/en/activities/cycling',
'Holland.com cycling':'https://www.holland.com/global/tourism/activities/cycling.htm',
'Holland Cycling Routes':'https://www.hollandcyclingroutes.com/',
'Fietsplatform':'https://www.fietsplatform.nl/',
'VisitDenmark cycling':'https://www.visitdenmark.com/denmark/things-do/active-holidays/cycling',
'Visit Sweden cycling':'https://visitsweden.com/what-to-do/activities/cycling/',
'Sverigeleden':'https://sverigeleden.se/',
'Visit Norway cycling':'https://www.visitnorway.com/things-to-do/active-holidays/cycling/',
'Nasjonal sykkelrute':'https://www.nasjonalsykkelruten.no/',
'Visit Finland cycling':'https://www.visitfinland.com/en/things-to-do/cycling/',
'Bikeland':'https://www.bikeland.fi/',
'Visit Iceland cycling':'https://www.visiticeland.com/things-to-do/cycling/',
'Discover Ireland cycling':'https://www.discoverireland.ie/cycling',
'National Cycleway Ireland':'https://www.nationalcycleway.ie/',
'Discover NI cycling':'https://discovernorthernireland.com/things-to-do/cycling/',
'VisitScotland cycling':'https://www.visitscotland.com/things-to-do/cycling',
'Visit Wales cycling':'https://www.visitwales.com/things-to-do/active/cycling',
'VisitEngland cycling':'https://www.visitengland.com/things-to-do/cycling',
'Visit Czechia cycling':'https://www.visitczechia.com/en/things-to-do/active/cycling',
'Poland.travel cycling':'https://www.poland.travel/en/cycling',
'Green Velo':'https://greenvelo.pl/',
'Slovakia.travel cycling':'https://www.slovakia.travel/en/cycling',
'Visit Hungary cycling':'https://www.visithungary.com/cycling',
'Visit Estonia cycling':'https://www.visitestonia.com/en/cycling',
'Latvia.travel cycling':'https://www.latvia.travel/en/cycling',
'Lithuania.travel cycling':'https://www.lithuania.travel/en/cycling',
'Visit Greece cycling':'https://www.visitgreece.gr/activities/cycling/',
'GoTürkiye cycling':'https://www.goturkiye.com/cycling',
'Japan.travel cycling':'https://www.japan.travel/en/cycling/',
'Korea By Bike':'https://koreabybike.com/',
'Taiwan Bike':'https://taiwanbike.tw/en/',
'Australia.com cycling':'https://www.australia.com/en/things-to-do/cycling.html',
'Queensland cycling':'https://www.queensland.com/au/en/things-to-do/cycling',
'Visit Victoria cycling':'https://www.visitvictoria.com/things-to-do/cycling',
'NewZealand.com cycling':'https://www.newzealand.com/int/cycling/',
'NZ Cycle Trail':'https://www.nzcycletrail.com/',
'Canada.travel cycling':'https://www.canada.travel/en/cycling',
'Route Verte':'https://www.routeverte.com/',
'Adventure Cycling':'https://www.adventurecycling.org/routes-and-maps/',
'South Africa cycling':'https://www.southafrica.net/cycling',
'Chile.travel cycling':'https://www.chile.travel/en/cycling/',
'Colombia.travel cycling':'https://www.colombia.travel/en/cycling',
'Visit Mexico cycling':'https://www.visitmexico.com/en/cycling',
'Visit Andorra cycling':'https://www.visitandorra.com/en/cycling',
'Visit Cyprus cycling':'https://www.visitcyprus.com/index.php/en/things-to-do/cycling',
'Visit Malta cycling':'https://www.visitmalta.com/en/cycling',
'Liechtenstein tourism cycling':'https://www.tourismus.li/en/cycling',
'EuroVelo':'https://en.eurovelo.com/',
'Alpe Adria Radweg':'https://www.alpe-adria-radweg.com/',
'Via Claudia Augusta':'https://www.viaclaudia.org/',
'Danube Cycle Path':'https://www.donauradweg.at/',
'Elbe Cycle Route':'https://www.elberadweg.de/',
'Loire à Vélo':'https://www.loireavelo.fr/',
'Véloscénie':'https://www.veloscenic.com/',
'Inn Cycle Path':'https://www.innradweg.com/',
'Mosel Cycle Route':'https://www.moselradweg.de/',
'Lake Constance cycle route':'https://www.bodensee-radweg.com/',
'Rhine Cycle Route':'https://www.rheinradweg.de/',
'Weser Cycle Route':'https://www.weserradweg.de/',
'Otago Central Rail Trail':'https://www.otagocentralrailtrail.co.nz/',
'Erie Canalway Trail':'https://www.eriecanalway.org/',
'Great Allegheny Passage':'https://gaptrail.org/',
'Katy Trail':'https://mostateparks.com/katytrail',
}
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
def check(item):
    name,url=item
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36','Accept-Language':'en'})
    try:
        with urllib.request.urlopen(req,timeout=18,context=ctx) as r:
            raw=r.read(250000).decode('utf-8','ignore')
            m=re.search(r'<title[^>]*>(.*?)</title>',raw,re.S|re.I)
            title=re.sub(r'\s+',' ',m.group(1)).strip()[:160] if m else ''
            return {'name':name,'url':url,'final':r.geturl(),'status':r.status,'title':title,'gpX':'gpx' in raw.lower()}
    except urllib.error.HTTPError as e:
        return {'name':name,'url':url,'final':url,'status':e.code,'title':'','error':str(e)}
    except Exception as e:
        return {'name':name,'url':url,'final':url,'status':0,'title':'','error':str(e)[:120]}
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
    out=list(ex.map(check,candidates.items()))
json.dump(out,open('.research/sources.json','w'),indent=2)
for r in out:
    print(f"{r['status']:>3} | {r['name']} | {r['final'][:95]} | {r['title'][:90]}")
