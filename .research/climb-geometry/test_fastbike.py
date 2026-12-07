import json, os, urllib.parse, urllib.request, time
from build import CONFIG
# importing build would run it; instead duplicate simple configs
CONFIG = {
  'sa-calobra': ((2.7960,39.8510),(2.817986,39.827539)),
  'puig-major': ((2.715054,39.766305),(2.778433,39.788283)),
  'coll-de-soller': ((2.715054,39.766305),(2.686241,39.731161)),
  'rocacorba': ((2.7350,42.1100),(2.686623,42.071387)),
  'els-angels': ((2.8214,41.9794),(2.908871,41.984698)),
  'mare-de-deu-del-mont': ((2.818702,42.230218),(2.706861,42.258515)),
  'wuling-pass': ((120.969146,23.966667),(121.276135,24.137110)),
  'alishan': ((120.441198,23.479157),(120.803,23.510)),
  'mt-coot-tha': ((152.9700,-27.4775),(152.9589524,-27.4850057)),
}
os.makedirs('.research/climb-geometry/fastbike', exist_ok=True)
for name,(a,b) in CONFIG.items():
    path=f'.research/climb-geometry/fastbike/{name}.geojson'
    if not os.path.exists(path):
        url='https://brouter.de/brouter?'+urllib.parse.urlencode({'lonlats':f'{a[0]},{a[1]}|{b[0]},{b[1]}','profile':'fastbike','alternativeidx':'0','format':'geojson'})
        req=urllib.request.Request(url,headers={'User-Agent':'samuraibike-geometry-check/1.0'})
        data=urllib.request.urlopen(req,timeout=120).read(); open(path,'wb').write(data); time.sleep(1.3)
    d=json.load(open(path)); p=d['features'][0]['properties']; msgs=p.get('messages',[])
    bad=[r[9] for r in msgs[1:] if len(r)>9 and any(t in r[9] for t in ['route=ferry','highway=footway','highway=steps','highway=path','highway=track'])]
    print(name, 'len',p.get('track-length'),'filtered',p.get('filtered ascend'),'plain',p.get('plain-ascend'),'segments',len(msgs)-1,'nonroad',len(bad), 'end',d['features'][0]['geometry']['coordinates'][-1][2])
    for x in bad[:2]: print('  ',x[:100])
