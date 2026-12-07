import json, urllib.parse, urllib.request, time
tests = {
 'puig-soller-center': ((2.715054,39.766305),(2.778433,39.788283)),
 'puig-soller-west': ((2.705000,39.766000),(2.778433,39.788283)),
 'puig-soller-edge': ((2.700000,39.765000),(2.778433,39.788283)),
 'soller-center': ((2.715054,39.766305),(2.686241,39.731161)),
 'soller-west': ((2.705000,39.766000),(2.686241,39.731161)),
 'soller-edge': ((2.700000,39.765000),(2.686241,39.731161)),
 'els-edge-286': ((2.860000,41.980000),(2.908871,41.984698)),
 'els-edge-287': ((2.870000,41.980000),(2.908871,41.984698)),
 'els-edge-288': ((2.880000,41.980000),(2.908871,41.984698)),
 'alishan-center': ((120.450000,23.480000),(120.805053,23.532450)),
 'alishan-visitor': ((120.441198,23.479157),(120.803000,23.510000)),
}
for name,(a,b) in tests.items():
    url='https://brouter.de/brouter?'+urllib.parse.urlencode({'lonlats':f'{a[0]},{a[1]}|{b[0]},{b[1]}','profile':'trekking','alternativeidx':'0','format':'geojson'})
    req=urllib.request.Request(url,headers={'User-Agent':'samuraibike-geometry-check/1.0'})
    try:
        d=json.load(urllib.request.urlopen(req,timeout=90))
        p=d['features'][0]['properties']; c=d['features'][0]['geometry']['coordinates']
        print(name, 'len', p.get('track-length'), 'filtered', p.get('filtered ascend'), 'plain', p.get('plain-ascend'), 'pts',len(c),'start',c[0][2],'end',c[-1][2])
    except Exception as e:
        print(name,'ERR',e)
    time.sleep(1.5)
