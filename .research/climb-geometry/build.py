import json, math, os, urllib.parse, urllib.request, time

OUT = '.research/climb-geometry'
CONFIG = {
  'sa-calobra': dict(start=(2.7960,39.8510), end=(2.817986,39.827539), summit=721, start_name='Port de Sa Calobra', end_name='Coll dels Reis'),
  'puig-major': dict(start=(2.715054,39.766305), end=(2.778433,39.788283), summit=864, trim_km=1.5, start_name='Sóller (Ma-10)', end_name='Monnàber tunnel'),
  'coll-de-soller': dict(start=(2.715054,39.766305), end=(2.686241,39.731161), summit=496, trim_km=1.0, start_name='Sóller (Ma-11A)', end_name='Coll de Sóller'),
  'rocacorba': dict(start=(2.7350,42.1100), end=(2.686623,42.071387), summit=970, start_name='Pujarnol', end_name='Rocacorba masts'),
  'els-angels': dict(start=(2.8214,41.9794), end=(2.908871,41.984698), summit=414, trim_end_ele=414, trim_km=3.0, start_name='Girona (GIV-6703)', end_name='Els Àngels sanctuary'),
  'mare-de-deu-del-mont': dict(start=(2.818702,42.230218), end=(2.706861,42.258515), summit=1093, start_name='Cabanelles', end_name='Mare de Déu del Mont'),
  'wuling-pass': dict(start=(120.969146,23.966667), end=(121.276135,24.137110), summit=3275, start_name='Puli', end_name='Wuling Pass'),
  'alishan': dict(start=(120.441198,23.479157), end=(120.803,23.510), summit=2216, start_name='Chiayi Station', end_name='Alishan'),
  'mt-coot-tha': dict(start=(152.9700,-27.4775), end=(152.9589524,-27.4850057), summit=226, start_name='Sir Samuel Griffith Drive', end_name='Mt Coot-tha Lookout'),
}

def fetch_geojson(name, c):
    path = os.path.join(OUT, name + '.full.geojson')
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return json.load(open(path))
    lonlats = f"{c['start'][0]},{c['start'][1]}|{c['end'][0]},{c['end'][1]}"
    url = 'https://brouter.de/brouter?' + urllib.parse.urlencode({
        'lonlats': lonlats, 'profile': 'trekking', 'alternativeidx': '0', 'format': 'geojson'
    })
    req = urllib.request.Request(url, headers={'User-Agent': 'samuraibike-geometry-check/1.0'})
    data = urllib.request.urlopen(req, timeout=120).read()
    open(path, 'wb').write(data)
    time.sleep(1.3)
    return json.loads(data)

def hav(a, b):
    lat1, lon1 = math.radians(a[1]), math.radians(a[0])
    lat2, lon2 = math.radians(b[1]), math.radians(b[0])
    dlat, dlon = lat2-lat1, lon2-lon1
    h = math.sin(dlat/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    return 2*6371008.8*math.asin(math.sqrt(h))

def cumulative(coords):
    out = [0.0]
    for i in range(1, len(coords)):
        out.append(out[-1] + hav(coords[i-1][:2], coords[i][:2]))
    return out

def point_at(coords, cum, target):
    if target <= 0: return coords[0]
    if target >= cum[-1]: return coords[-1]
    lo, hi = 0, len(cum)-1
    while lo+1 < hi:
        mid = (lo+hi)//2
        if cum[mid] <= target: lo = mid
        else: hi = mid
    f = (target-cum[lo]) / ((cum[hi]-cum[lo]) or 1)
    a, b = coords[lo], coords[hi]
    return [a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f, a[2]+(b[2]-a[2])*f]

def rdp(points, eps):
    if len(points) < 3: return points
    def perp(p, a, b):
        ax, ay = a[0], a[1]; bx, by = b[0], b[1]; px, py = p[0], p[1]
        dx, dy = bx-ax, by-ay
        if dx == 0 and dy == 0: return math.hypot(px-ax, py-ay)
        t = max(0, min(1, ((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy)))
        return math.hypot(px-(ax+t*dx), py-(ay+t*dy))
    dmax, idx = 0, 0
    for i in range(1, len(points)-1):
        d = perp(points[i], points[0], points[-1])
        if d > dmax: dmax, idx = d, i
    if dmax > eps:
        left = rdp(points[:idx+1], eps)
        right = rdp(points[idx:], eps)
        return left[:-1] + right
    return [points[0], points[-1]]

for name, c in CONFIG.items():
    d = fetch_geojson(name, c)
    coords = d['features'][0]['geometry']['coordinates']
    coords = [x for x in coords if len(x) > 2 and x[2] is not None and x[2] > -100]
    # Remove consecutive duplicates (same lat/lon)
    clean = [coords[0]]
    for p in coords[1:]:
        if abs(p[0]-clean[-1][0]) > 1e-9 or abs(p[1]-clean[-1][1]) > 1e-9:
            clean.append(p)
    coords = clean
    cum = cumulative(coords)
    total = cum[-1]

    start_idx = 0
    if c.get('trim_km'):
        target = c['trim_km']*1000
        while start_idx < len(cum)-1 and cum[start_idx] < target:
            start_idx += 1
    if c.get('trim_end_ele'):
        # stop at the first point on the route at or above the target elevation
        for i, p in enumerate(coords):
            if p[2] >= c['trim_end_ele']:
                coords = coords[:i+1]
                break
    sliced = coords[start_idx:]
    cum2 = cumulative(sliced)
    length_m = cum2[-1]

    # 100 points uniformly by distance, smooth elevation
    n = 100
    raw = [point_at(sliced, cum2, length_m*i/(n-1)) for i in range(n)]
    eles = [p[2] for p in raw]
    # gentle 3-point smoothing twice, keeping endpoints
    for _ in range(2):
        sm = eles[:]
        for i in range(1, len(eles)-1):
            sm[i] = (eles[i-1] + 2*eles[i] + eles[i+1]) / 4
        eles = sm
    shift = c['summit'] - eles[-1]
    eles = [e + shift for e in eles]
    ascent = sum(max(0, eles[i]-eles[i-1]) for i in range(1, len(eles)))
    avg = ascent / length_m * 100 if length_m else 0
    line = rdp([p[:2] for p in sliced], 0.00008 if length_m < 20000 else 0.00018)
    # Ensure endpoints exactly
    line[0] = sliced[0][:2]
    line[-1] = sliced[-1][:2]
    lats = [p[0] for p in line]; lons = [p[1] for p in line]
    center = [(min(lats)+max(lats))/2, (min(lons)+max(lons))/2]
    zoom = 12 if length_m < 5000 else 11 if length_m < 20000 else 10 if length_m < 50000 else 9

    out = dict(
        name=name,
        startPoint=c['start_name'], finishPoint=c['end_name'],
        lengthKm=round(length_m/1000, 1),
        ascentM=round(ascent),
        avgGrade=round(avg, 1),
        summitM=c['summit'],
        startEle=round(eles[0]),
        profile=[round(e, 1) for e in eles],
        map=dict(center=[round(center[0], 5), round(center[1], 5)], zoom=zoom, line=[[round(p[0], 6), round(p[1], 6)] for p in line]),
        rawLength=round(total/1000, 2),
        linePoints=len(line),
    )
    json.dump(out, open(os.path.join(OUT, name + '.final.json'), 'w'), indent=1)
    print(f"{name:24s} len={out['lengthKm']:6.2f} asc={out['ascentM']:4d} avg={out['avgGrade']:4.1f}% summit={out['summitM']:4d} start={out['startEle']:4d} linepts={out['linePoints']} raw={out['rawLength']}")
