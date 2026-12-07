import json, urllib.parse, urllib.request, time
tests = {
 'sa-calobra-beach': ((2.7960,39.8510),(2.817986,39.827539)),
 'sa-calobra-base': ((2.795276,39.841692),(2.817986,39.827539)),
 'rocacorba-west': ((2.7550,42.1180),(2.686623,42.071387)),
 'rocacorba-pujarnol': ((2.7350,42.1100),(2.686623,42.071387)),
 'els-angels-edge': ((2.8450,41.9800),(2.908871,41.984698)),
 'els-angels-center': ((2.8214,41.9794),(2.908871,41.984698)),
 'coot-tha-gardens': ((152.9746338,-27.4779006),(152.9589524,-27.4850057)),
 'coot-tha-lower': ((152.9700,-27.4775),(152.9589524,-27.4850057)),
 'coot-tha-lookout': ((152.966789,-27.477509),(152.9589524,-27.4850057)),
}
for name,(a,b) in tests.items():
    url='https://brouter.de/brouter?'+urllib.parse.urlencode({'lonlats':f'{a[0]},{a[1]}|{b[0]},{b[1]}','profile':'trekking','alternativeidx':'0','format':'geojson'})
    req=urllib.request.Request(url,headers={'User-Agent':'samuraibike-geometry-check/1.0'})
    try:
        d=json.load(urllib.request.urlopen(req,timeout=60))
        p=d['features'][0]['properties']; c=d['features'][0]['geometry']['coordinates']
        print(name, 'len', p.get('track-length'), 'asc', p.get('filtered ascend'), 'pts',len(c),'start',c[0][2],'end',c[-1][2])
    except Exception as e:
        print(name,'ERR',e)
    time.sleep(1.5)
