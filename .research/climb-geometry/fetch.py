import json, time, urllib.parse, urllib.request, math, os, sys

OUT = '.research/climb-geometry'
CLIMBS = {
  'sa-calobra':      {'start': (2.800378, 39.851399), 'end': (2.817986, 39.827539)},
  'puig-major':      {'start': (2.715054, 39.766305), 'end': (2.778433, 39.788283)},
  'coll-de-soller':  {'start': (2.715054, 39.766305), 'end': (2.686241, 39.731161)},
  'rocacorba':       {'start': (2.765361, 42.118048), 'end': (2.686623, 42.071387)},
  'els-angels':      {'start': (2.821400, 41.979400), 'end': (2.908871, 41.984698)},
  'mare-de-deu-del-mont': {'start': (2.818702, 42.230218), 'end': (2.706861, 42.258515)},
  'wuling-pass':     {'start': (120.969146, 23.966667), 'end': (121.276135, 24.137110)},
  'alishan':         {'start': (120.441198, 23.479157), 'end': (120.805053, 23.532450)},
  'mt-coot-tha':     {'start': (152.966789, -27.477509), 'end': (152.958952, -27.485006)},
}

def fetch(name, c):
    path = os.path.join(OUT, name + '.geojson')
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return
    lonlats = f"{c['start'][0]},{c['start'][1]}|{c['end'][0]},{c['end'][1]}"
    url = 'https://brouter.de/brouter?' + urllib.parse.urlencode({
        'lonlats': lonlats, 'profile': 'trekking', 'alternativeidx': '0', 'format': 'geojson'
    })
    print('fetch', name, url, flush=True)
    req = urllib.request.Request(url, headers={'User-Agent': 'samuraibike-geometry-check/1.0'})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    open(path, 'wb').write(data)
    time.sleep(1.5)

for name, c in CLIMBS.items():
    fetch(name, c)

for name in CLIMBS:
    d = json.load(open(os.path.join(OUT, name + '.geojson')))
    f = d['features'][0]
    p = f['properties']
    coords = f['geometry']['coordinates']
    valid = [x for x in coords if len(x) > 2 and x[2] is not None and x[2] > -100]
    print(f"{name}: len={p.get('track-length')} ascend={p.get('filtered ascend')} plain={p.get('plain-ascend')} pts={len(coords)} valid={len(valid)} start={valid[0][2] if valid else None} end={valid[-1][2] if valid else None} min={min(x[2] for x in valid) if valid else None} max={max(x[2] for x in valid) if valid else None}")
