#!/usr/bin/env bun
/**
 * Geometry builder — climbs and routes, one pipeline.
 *
 * Reads researched BRouter extracts (`.research/*-geometry/*.geojson`), and writes the compact
 * payloads the site renders: a 100-point elevation profile and a simplified line, tagged with
 * the model that produced them (REG-15). Route extracts that do not exist yet are fetched from
 * the BRouter public service with the waypoints in ROUTE_WAYPOINTS; a route whose modelled
 * distance is more than 5% away from the published figure is skipped, loudly, and the page
 * states the absence instead (REG-12).
 */
import { readdirSync, readFileSync, writeFileSync, mkdirSync, statSync, existsSync, unlinkSync } from 'node:fs';

const CLIMB_SRC = '.research/climb-geometry';
const ROUTE_SRC = '.research/route-geometry';
const CLIMB_OUT = 'src/data/climb-geometry';
const ROUTE_OUT = 'src/data/route-geometry';
const MAX_POINTS = 120;
const MAX_KB = 12;
const TOLERANCE = 0.05;
const BUILT = '2026-12-07';
const API = 'https://brouter.de/brouter';

mkdirSync(CLIMB_OUT, { recursive: true });
mkdirSync(ROUTE_OUT, { recursive: true });
mkdirSync(ROUTE_SRC, { recursive: true });

/**
 * [lng, lat] waypoints taken from each route page's own description, in the order the page
 * describes. Start and end repeat on a loop. Coordinates are waypoints for the model, not
 * published facts; the towns and landmarks they stand for are named in the route markdown.
 */
/** Human description of the alignment tried, for the page and the register when a route is withheld. */
const ROUTE_ALIGNMENT = {
  'taroko-gorge-hualien': 'Hualien to Tianxiang on Route 8, the one-way ride the page describes',
  'mount-tamborine-climb': 'Canungra to North Tamborine, the nearest named foot of the climb the page admits it has not fixed',
  // The ten Calpe routes: the alignment below is the loop the leaflet names, rebuilt from geocoded
  // villages. The leaflet prints a line on a map, not coordinates, so a mismatch is a statement
  // about our waypoints, never about the publisher's figures.
  'r01-calpe-carriles-bici': 'Calpe — Platja de la Fossa — Penyal d\u2019Ifac — Calpe, the bike-lane ride the leaflet names',
  'r02-calpe-coll-de-rates': 'Calpe — Benissa — Gata — Xaló — Llíber — Parcent — Coll de Rates — Tàrbena — Callosa — Altea — Calpe',
  'r03-calpe-vall-de-laguar': 'Calpe — Benissa — Xaló — Alcalalí — Murla — Vall de Laguar — Vall d\u2019Ebo — Pego — Orba — Calpe',
  'r04-calpe-tudons': 'Calpe — Callosa — Guadalest — Confrides — Port de Tudons — Alcoleja — Confrides — Callosa — Altea — Calpe',
  'r05-calpe-bernia': 'Calpe — Callosa — Bolulla — Tàrbena — Xaló — Benissa — Calpe',
  'r06-calpe-sierra-de-olto': 'Calpe — the Cala — Serra d\u2019Oltà — Corralets — Port de Calp — Calpe',
  'r07-calpe-denia-cumbre-del-sol': 'Calpe — Moraira — Teulada — Dénia — Cumbre del Sol — Moraira — Calpe',
  'r08-calpe-coll-de-rates-bernia': 'Calpe — Callosa — Coll de Rates — Tàrbena — Bolulla — Callosa — Altea — Calpe',
  'r09-calpe-casa-dels-corralets': 'Calpe — the Cala — Ermita Vella — Corralets — Serra d\u2019Oltà — Calpe',
  'r10-calpe-la-rosina': 'Calpe — the Cala — Corralets — la Cometa — La Rosina — Calpe',
};

const ROUTE_WAYPOINTS = {
  // “from the emitting centres of the Alcúdia and Pollença bays … out to the Formentor lighthouse
  // and back the same way”: Can Picafort round trip along both bays.
  'far-de-formentor': [[3.152, 39.768], [3.135, 39.853], [3.082, 39.908], [3.211, 39.96], [3.016, 39.877], [3.135, 39.853], [3.152, 39.768]],
  // “linking the bay at Can Picafort and Platja d'Alcúdia with the villages of the Raiguer”.
  'llogarets-del-raiguer': [[3.152, 39.768], [3.056, 39.737], [2.911, 39.72], [2.895, 39.755], [2.966, 39.775], [3.016, 39.877], [3.135, 39.853], [3.152, 39.768]],
  // Northern Tramuntana loop from the bays; the page promises secondary roads for the climbs.
  'serra-de-tramuntana-nord': [[3.135, 39.853], [3.016, 39.877], [3.04, 39.895], [2.884, 39.823], [2.905, 39.77], [2.911, 39.72], [3.01, 39.643], [3.056, 39.737], [3.152, 39.768], [3.135, 39.853]],
  // Calvià coast to the Tramuntana south: Peguera, Andratx, Sóller, Valldemossa.
  'serra-de-tramuntana-sud': [[2.44, 39.535], [2.421, 39.575], [2.7151, 39.7663], [2.622, 39.71], [2.44, 39.535]],
  // “a lighthouse route — fars — shaped by the headlands”: Capdellà, Andratx, Port, Cala Figuera.
  'fars-de-ponent': [[2.44, 39.535], [2.47, 39.57], [2.421, 39.575], [2.389, 39.545], [2.366, 39.509], [2.389, 39.545], [2.528, 39.625], [2.47, 39.57], [2.44, 39.535]],
  // “the chapels above the Calvià coast”: Capdellà, Puigpunyent, Galilea, Estellencs, Andratx.
  'esglesietes-de-ponent': [[2.44, 39.535], [2.47, 39.57], [2.505, 39.565], [2.49, 39.6], [2.528, 39.625], [2.53, 39.61], [2.484, 39.642], [2.421, 39.575], [2.44, 39.535]],
  // “From Xindian it climbs steadily through tea country to Pinglin, then over the ridge to Jiaoxi.”
  'bei-yi-highway': [[121.54194, 24.96739], [121.71119, 24.93739], [121.77135, 24.82365]],
  // “Route 11 runs south from Hualien … Hualien to Shitiping is about 70 km … Shitiping to Taitung 110.”
  'east-coast-hualien-taitung': [[121.61973, 23.99134], [121.48, 23.62], [121.50956, 23.48266], [121.44, 23.3], [121.38044, 23.10531], [121.1506, 22.75537]],
  // “Leave Hualien on Route 8 … Turn around at Tianxiang.”
  'taroko-gorge-hualien': [[121.61973, 23.99134], [121.49396, 24.18251]],
  // “Ride anticlockwise … descend to Ita Thao and follow the east shore back.”
  'sun-moon-lake-loop': [[120.91186, 23.86604], [120.925, 23.88], [120.93368, 23.8471], [120.908, 23.852], [120.91186, 23.86604]],
  // “Follow the Tamsui river north to Beitou, then climb … to Yangmingshan”, descend to Shilin.
  'taipei-riverside-yangmingshan': [[121.5119, 25.05845], [121.445, 25.17], [121.50138, 25.13242], [121.5491, 25.15273], [121.52421, 25.09184], [121.5119, 25.05845]],
  'wuling-pass-from-puli': [[120.96915, 23.96667], [121.27614, 24.13711]],
  // “A hinterland climb … the exact start point [is] still to verify.” Canungra is the western foot.
  'mount-tamborine-climb': [[153.14191, -28.03859], [153.20586, -27.92263]],
  // --- Calpe, the ten routes printed by the Ajuntament. Village coordinates geocoded from
  // OpenStreetMap by name (Nominatim, 8 Dec 2026); they are waypoints for the model, not
  // published facts, and every name below is the one the leaflet prints.
  // R01: town, the Cala, the Fossa beach, the Penyal d'Ifac, Les Bassetes and back.
  'r01-calpe-carriles-bici': [[0.0461, 38.6444], [0.055, 38.6415], [0.07344, 38.64528], [0.07446, 38.63496], [0.0461, 38.6444]],
  // No researched line exists for these two, so they keep a recorded absence rather than a guess.
  'els-angels-loop': null,
  'costa-brava-ride': null,
  // R02: Coll de Rates loop through Gata, Xaló, Llíber, the pass, Tàrbena and the coast road home.
  'r02-calpe-coll-de-rates': [[0.0461, 38.6444], [0.0534, 38.71637], [0.06724, 38.76957], [-0.0116, 38.74083], [0.00611, 38.74298], [-0.06534, 38.74526], [-0.05948, 38.72361], [-0.10208, 38.69367], [-0.12253, 38.65139], [-0.04721, 38.60282], [0.0461, 38.6444]],
  // R03: Vall de Laguar, the longest line in the leaflet, north via the Ebo valley.
  'r03-calpe-vall-de-laguar': [[0.0461, 38.6444], [0.0534, 38.71637], [-0.0116, 38.74083], [-0.04143, 38.74965], [-0.08269, 38.76012], [-0.13302, 38.76737], [-0.15983, 38.80572], [-0.11788, 38.84219], [-0.06388, 38.78038], [0.0461, 38.6444]],
  // R04: over the Port de Tudons, back through Alcoleja, Sella and Orxeta.
  'r04-calpe-tudons': [[0.0461, 38.6444], [-0.12253, 38.65139], [-0.19959, 38.67546], [-0.26843, 38.68332], [-0.32481, 38.65026], [-0.33113, 38.67559], [-0.26843, 38.68332], [-0.12253, 38.65139], [-0.04721, 38.60282], [0.0461, 38.6444]],
  // R05: the Bèrnia ridge, Callosa, Tàrbena, Xaló and home along the coast.
  'r05-calpe-bernia': [[0.0461, 38.6444], [-0.12253, 38.65139], [-0.11221, 38.6766], [-0.10208, 38.69367], [-0.0116, 38.74083], [0.0534, 38.71637], [0.0461, 38.6444]],
  // R06: the Oltà ridge behind town, approached from the Mascarat side.
  'r06-calpe-sierra-de-olto': [[0.0461, 38.6444], [0.02946, 38.62843], [0.02051, 38.66391], [0.03578, 38.65679], [0.07198, 38.63738], [0.0461, 38.6444]],
  // R07: north along the coast to Dénia, back over Cumbre del Sol.
  'r07-calpe-denia-cumbre-del-sol': [[0.0461, 38.6444], [0.13446, 38.68809], [0.10449, 38.72868], [0.10611, 38.84084], [0.16966, 38.71642], [0.13446, 38.68809], [0.0461, 38.6444]],
  // R08: both named passes in one loop.
  'r08-calpe-coll-de-rates-bernia': [[0.0461, 38.6444], [-0.12253, 38.65139], [-0.05948, 38.72361], [-0.10208, 38.69367], [-0.11221, 38.6766], [-0.12253, 38.65139], [-0.04721, 38.60282], [0.0461, 38.6444]],
  // R09: Corralets and the Ermita Vella, out through the Cala and back over the Oltà shoulder.
  'r09-calpe-casa-dels-corralets': [[0.0461, 38.6444], [0.02946, 38.62843], [0.02321, 38.64843], [0.03578, 38.65679], [0.02051, 38.66391], [0.0461, 38.6444]],
  // R10: La Rosina, reaching it across the Oltà foothills rather than straight up the road.
  'r10-calpe-la-rosina': [[0.0461, 38.6444], [0.02946, 38.62843], [0.03578, 38.65679], [0.06347, 38.66842], [0.06381, 38.67805], [0.0461, 38.6444]],
  // --- Home patches: waypoints sampled along a recorded ride, used only to model the shape
  // of the day. Distance and ascent come from the ride itself (S-018).
  'brisbane-mount-glorious': [[152.98237, -27.48099], [152.97986, -27.47861], [152.97174, -27.47161], [152.97016, -27.4615], [152.97575, -27.45448], [152.96968, -27.44825], [152.9594, -27.44648], [152.93838, -27.44239], [152.92727, -27.44075], [152.92135, -27.43429], [152.91047, -27.43312], [152.89867, -27.43234], [152.8807, -27.42997], [152.87702, -27.42165], [152.8653, -27.41989], [152.84987, -27.42101], [152.82771, -27.41322], [152.81632, -27.40608], [152.80957, -27.40018], [152.80004, -27.40033], [152.79121, -27.39877], [152.78344, -27.39673], [152.78121, -27.392], [152.78507, -27.38865], [152.78051, -27.38519], [152.77404, -27.37853], [152.7629, -27.36734], [152.76314, -27.35443], [152.77163, -27.35021], [152.76864, -27.33787], [152.77081, -27.33347], [152.77103, -27.34766], [152.76555, -27.35306], [152.76039, -27.36468], [152.76196, -27.37054], [152.77526, -27.3789], [152.7804, -27.38512], [152.78511, -27.38854], [152.77935, -27.39238], [152.78348, -27.39675], [152.79151, -27.4], [152.8, -27.40026], [152.81244, -27.39977], [152.81738, -27.40722], [152.82942, -27.41358], [152.84991, -27.42094], [152.86653, -27.41996], [152.87702, -27.42169], [152.88634, -27.43009], [152.9003, -27.43219], [152.91036, -27.43307], [152.92245, -27.43512], [152.92728, -27.44067], [152.94095, -27.44283], [152.96428, -27.44668], [152.97386, -27.45085], [152.9747, -27.45648], [152.96692, -27.46563], [152.97933, -27.47501], [152.9824, -27.48111]],
  'brisbane-redcliffe': [[152.98461, -27.47882], [153.01453, -27.46637], [153.01829, -27.46062], [153.03231, -27.40929], [153.01668, -27.35708], [152.9911, -27.31158], [152.98062, -27.26814], [153.01542, -27.24797], [153.04122, -27.22175], [153.10095, -27.20808], [153.11468, -27.19435], [153.11617, -27.20949], [153.11388, -27.23564], [153.10353, -27.26243], [153.06216, -27.29084], [153.06824, -27.3121], [153.08219, -27.33038], [153.0732, -27.32568], [153.07485, -27.34061], [153.07856, -27.34945], [153.10054, -27.37122], [153.08765, -27.39472], [153.06654, -27.41103], [153.06557, -27.43147], [153.04568, -27.4438], [153.04806, -27.46856], [153.04046, -27.47078], [153.03154, -27.47691], [153.01594, -27.46769], [152.98062, -27.48195]],
  'delft-dunes': [[4.34689, 51.99874], [4.35593, 52.00933], [4.35076, 52.01794], [4.34239, 52.04504], [4.354, 52.06059], [4.37623, 52.07209], [4.39695, 52.07971], [4.40108, 52.08115], [4.43312, 52.10341], [4.4281, 52.1118], [4.43536, 52.12676], [4.44307, 52.13226], [4.45676, 52.14689], [4.4512, 52.15448], [4.4596, 52.16426], [4.46906, 52.17236], [4.48627, 52.19182], [4.47821, 52.21791], [4.49418, 52.23105], [4.50638, 52.23842], [4.5205, 52.24968], [4.53805, 52.2599], [4.54344, 52.26119], [4.54324, 52.26984], [4.55454, 52.28348], [4.55952, 52.28972], [4.56276, 52.29599], [4.54023, 52.3036], [4.55654, 52.30964], [4.55654, 52.3097], [4.53942, 52.30338], [4.52577, 52.29177], [4.50555, 52.29608], [4.48287, 52.28143], [4.46734, 52.27954], [4.45327, 52.2635], [4.43789, 52.25146], [4.42925, 52.24312], [4.43073, 52.24156], [4.41815, 52.22948], [4.40886, 52.21971], [4.39771, 52.20944], [4.38076, 52.18999], [4.37194, 52.18055], [4.36769, 52.1733], [4.35815, 52.16668], [4.36135, 52.16111], [4.35668, 52.15559], [4.34663, 52.14762], [4.33295, 52.13705], [4.31252, 52.13023], [4.30612, 52.11734], [4.33067, 52.09166], [4.35013, 52.07418], [4.34938, 52.06266], [4.35448, 52.06085], [4.34239, 52.04505], [4.35067, 52.01791], [4.35483, 52.00977], [4.34619, 51.99862]],
  'delft-polder': [[4.34351, 51.9971], [4.3312, 51.99723], [4.32053, 51.97954], [4.31911, 51.97092], [4.29818, 51.95763], [4.27084, 51.94149], [4.26878, 51.93541], [4.27372, 51.92527], [4.26593, 51.92116], [4.26353, 51.91237], [4.26714, 51.91293], [4.27173, 51.90845], [4.27147, 51.91207], [4.26353, 51.91235], [4.25869, 51.91606], [4.27323, 51.92322], [4.2691, 51.93216], [4.26901, 51.94016], [4.28337, 51.95042], [4.30615, 51.97008], [4.32134, 51.97123], [4.31889, 51.98048], [4.34136, 51.99888], [4.34574, 51.99664], [4.35063, 52.00073], [4.3515, 52.00048], [4.34234, 51.99786], [4.32245, 51.99775], [4.29164, 51.9916], [4.28009, 51.99705], [4.26319, 51.99593], [4.23992, 51.99398], [4.24258, 51.99263], [4.24276, 51.99325], [4.24603, 51.99275], [4.2425, 51.99277], [4.24312, 51.99349], [4.24607, 51.99273], [4.24257, 51.99269], [4.24324, 51.99351], [4.24605, 51.99275], [4.24384, 51.99185], [4.24318, 51.99351], [4.24603, 51.99277], [4.2442, 51.99166], [4.24355, 51.99345], [4.24152, 51.99471], [4.24494, 51.992], [4.24607, 51.99247], [4.24237, 51.9944], [4.24169, 51.99494], [4.24078, 51.99414], [4.24503, 51.99034], [4.24961, 51.98577], [4.2585, 51.98444], [4.26569, 51.97862], [4.28896, 51.98971], [4.31313, 51.99604], [4.33227, 51.99986], [4.34428, 51.99789]],

  // --- Six newly briefed bases: waypoints sampled along a recorded ride, used only to model
  // the shape of the day. Distance and ascent come from the ride itself (S-018).
  'tenerife-arafo-la-esperanza': [[-16.54563, 28.4152], [-16.53648, 28.41148], [-16.52396, 28.40546], [-16.51987, 28.39517], [-16.51413, 28.38839], [-16.51725, 28.37945], [-16.514, 28.37755], [-16.51147, 28.37592], [-16.52917, 28.36631], [-16.51399, 28.36499], [-16.49812, 28.36207], [-16.50659, 28.35727], [-16.52259, 28.35046], [-16.52026, 28.34915], [-16.51447, 28.34836], [-16.52441, 28.34081], [-16.53151, 28.33162], [-16.53807, 28.32363], [-16.55026, 28.32215], [-16.56955, 28.3175], [-16.57367, 28.31465], [-16.56986, 28.3114], [-16.54101, 28.30631], [-16.5315, 28.30548], [-16.51414, 28.30262], [-16.49969, 28.31511], [-16.48737, 28.33209], [-16.49132, 28.33526], [-16.48096, 28.34619], [-16.46774, 28.36102], [-16.45886, 28.37306], [-16.45107, 28.38687], [-16.43487, 28.39373], [-16.42784, 28.39799], [-16.42385, 28.40758], [-16.41891, 28.41221], [-16.40036, 28.42133], [-16.39192, 28.4306], [-16.38222, 28.43135], [-16.38569, 28.42634], [-16.37401, 28.43376], [-16.37049, 28.44078], [-16.36577, 28.45041], [-16.37505, 28.45554], [-16.38576, 28.45327], [-16.39063, 28.45654], [-16.39572, 28.46367], [-16.40605, 28.46491], [-16.41972, 28.45674], [-16.43382, 28.44687], [-16.44889, 28.43956], [-16.46007, 28.43904], [-16.47434, 28.43207], [-16.48415, 28.42436], [-16.50228, 28.42014], [-16.51329, 28.40365], [-16.52178, 28.40481], [-16.53452, 28.40866], [-16.54962, 28.41442], [-16.54544, 28.41583]],
  'tenerife-punta-del-hidalgo': [[-16.54591, 28.41519], [-16.53293, 28.40808], [-16.51181, 28.40399], [-16.48662, 28.42362], [-16.46985, 28.43543], [-16.45286, 28.45447], [-16.44794, 28.46262], [-16.43773, 28.47882], [-16.42912, 28.48094], [-16.41489, 28.48362], [-16.40591, 28.502], [-16.39005, 28.51601], [-16.37021, 28.53247], [-16.35362, 28.54439], [-16.33254, 28.558], [-16.32044, 28.5694], [-16.33016, 28.56449], [-16.34289, 28.55551], [-16.35898, 28.5354], [-16.37948, 28.52455], [-16.38601, 28.51428], [-16.38188, 28.50852], [-16.37497, 28.49134], [-16.41226, 28.47747], [-16.43406, 28.47015], [-16.43715, 28.47936], [-16.44796, 28.4627], [-16.45638, 28.45219], [-16.47431, 28.43219], [-16.49602, 28.42506], [-16.51335, 28.40368], [-16.53431, 28.40852], [-16.54404, 28.41828]],
  'gran-canaria-las-palmas-centre': [[-15.42028, 28.09838], [-15.4555, 28.06873], [-15.48231, 28.03022], [-15.47517, 28.02437], [-15.44253, 28.01426], [-15.46539, 28.00791], [-15.50192, 27.99583], [-15.50278, 27.98545], [-15.52386, 27.99405], [-15.53536, 28.00058], [-15.53406, 28.0091], [-15.55047, 28.02081], [-15.55899, 28.02976], [-15.55659, 28.0408], [-15.54944, 28.05353], [-15.54039, 28.06265], [-15.51676, 28.07834], [-15.48413, 28.09694], [-15.44713, 28.09713], [-15.41707, 28.09983]],
  'gran-canaria-mogan-agaete': [[-15.55004, 27.76821], [-15.5863, 27.76051], [-15.61084, 27.75074], [-15.64491, 27.7517], [-15.66818, 27.76491], [-15.66748, 27.80714], [-15.66042, 27.84441], [-15.6723, 27.87554], [-15.67713, 27.88243], [-15.68186, 27.89845], [-15.68652, 27.8981], [-15.68963, 27.91222], [-15.69591, 27.91033], [-15.69916, 27.91102], [-15.70607, 27.90675], [-15.71292, 27.90027], [-15.72141, 27.90027], [-15.72919, 27.91015], [-15.72887, 27.92071], [-15.74546, 27.92586], [-15.75397, 27.93734], [-15.75816, 27.94134], [-15.7681, 27.9514], [-15.77994, 27.96639], [-15.78946, 27.98654], [-15.80608, 28.00614], [-15.76286, 28.02187], [-15.73085, 28.05185], [-15.72536, 28.0648], [-15.71018, 28.07451], [-15.70469, 28.08088], [-15.70322, 28.09569], [-15.7054, 28.1013]],
  'lanzarote-haria': [[-13.62933, 28.93264], [-13.5609, 28.95779], [-13.51098, 28.9905], [-13.47157, 29.09127], [-13.45178, 29.20851], [-13.49119, 29.18374], [-13.51391, 29.10643], [-13.59884, 29.03409], [-13.68048, 28.93192], [-13.62944, 28.93271]],
  'lanzarote-yaiza-playa-blanca': [[-13.62939, 28.93115], [-13.64419, 28.93034], [-13.67634, 28.93043], [-13.69615, 28.92338], [-13.71961, 28.93585], [-13.74905, 28.94968], [-13.76903, 28.95269], [-13.7865, 28.94899], [-13.8188, 28.9344], [-13.83055, 28.86477], [-13.81968, 28.87178], [-13.78723, 28.91127], [-13.80663, 28.92167], [-13.81687, 28.94223], [-13.83226, 28.94381], [-13.82913, 28.95937], [-13.82189, 28.98062], [-13.83011, 28.98091], [-13.80823, 28.9713], [-13.78213, 28.95285], [-13.76724, 28.95225], [-13.73929, 28.99689], [-13.70169, 29.03427], [-13.68694, 29.04173], [-13.68406, 29.0036], [-13.70782, 28.97307], [-13.73604, 28.95475], [-13.74041, 28.94054], [-13.70181, 28.93142], [-13.67575, 28.92674], [-13.66243, 28.92216], [-13.64123, 28.92177], [-13.62925, 28.93174]],
  'fuerteventura-betancuria': [[-14.22263, 28.17046], [-14.20965, 28.17739], [-14.20646, 28.22651], [-14.16961, 28.27447], [-14.15713, 28.29956], [-14.15053, 28.30687], [-14.13785, 28.32948], [-14.11516, 28.35077], [-14.11057, 28.35441], [-14.10476, 28.36803], [-14.09954, 28.37728], [-14.09037, 28.38335], [-14.08421, 28.39075], [-14.06662, 28.39754], [-14.06247, 28.41117], [-14.05725, 28.42505], [-14.06058, 28.43565], [-14.05399, 28.44029], [-14.03694, 28.44284], [-14.01275, 28.42398], [-14.01608, 28.38583], [-14.02835, 28.36852], [-14.03917, 28.34797], [-14.05049, 28.32365], [-14.06962, 28.2982], [-14.08059, 28.278], [-14.10134, 28.25729], [-14.10831, 28.23376], [-14.15076, 28.23523], [-14.18164, 28.23848], [-14.20623, 28.22678], [-14.20972, 28.1774], [-14.22242, 28.1701]],
  'fuerteventura-pajara': [[-14.2226, 28.17013], [-14.2209, 28.16717], [-14.21559, 28.16744], [-14.21458, 28.16515], [-14.20615, 28.1677], [-14.20429, 28.17061], [-14.20013, 28.17457], [-14.1959, 28.17444], [-14.19322, 28.17649], [-14.18887, 28.17436], [-14.18963, 28.17527], [-14.18303, 28.17868], [-14.17565, 28.17926], [-14.16838, 28.18194], [-14.16366, 28.18062], [-14.15279, 28.18817], [-14.15538, 28.19307], [-14.15502, 28.19559], [-14.15495, 28.19577], [-14.15223, 28.2045], [-14.15009, 28.21691], [-14.14807, 28.22361], [-14.14937, 28.23052], [-14.15189, 28.23576], [-14.1618, 28.23746], [-14.17007, 28.23579], [-14.18774, 28.2355], [-14.19528, 28.22903], [-14.20022, 28.23142], [-14.20006, 28.24097], [-14.20642, 28.24058], [-14.21157, 28.23663], [-14.20416, 28.23239], [-14.19752, 28.22924], [-14.1931, 28.22896], [-14.19942, 28.22075], [-14.20578, 28.21491], [-14.21053, 28.21425], [-14.21422, 28.21404], [-14.22195, 28.21478], [-14.2227, 28.21039], [-14.223, 28.20482], [-14.22706, 28.19737], [-14.22831, 28.18624], [-14.22649, 28.17747], [-14.23386, 28.18171], [-14.23708, 28.1899], [-14.24072, 28.18932], [-14.24247, 28.19479], [-14.24212, 28.19187], [-14.25044, 28.18078], [-14.25448, 28.18687], [-14.25311, 28.18423], [-14.24437, 28.17603], [-14.2406, 28.16966], [-14.23449, 28.16584], [-14.23757, 28.16267], [-14.23133, 28.16885], [-14.2266, 28.17344], [-14.2226, 28.17012]],
  'la-palma-garafia': [[-17.75842, 28.64942], [-17.76437, 28.69477], [-17.76923, 28.71007], [-17.76928, 28.71751], [-17.77345, 28.72511], [-17.78563, 28.72201], [-17.7967, 28.72454], [-17.80674, 28.73238], [-17.81697, 28.73087], [-17.83132, 28.74399], [-17.85887, 28.7599], [-17.89105, 28.76309], [-17.88586, 28.755], [-17.88815, 28.76222], [-17.90338, 28.76603], [-17.9089, 28.77549], [-17.91574, 28.77697], [-17.91818, 28.78388], [-17.91506, 28.79633], [-17.88045, 28.79953], [-17.86477, 28.80062], [-17.85299, 28.80026], [-17.83896, 28.80797], [-17.82044, 28.81192], [-17.80567, 28.82522], [-17.78851, 28.82926], [-17.77664, 28.81918], [-17.77518, 28.80624], [-17.76875, 28.76648], [-17.74463, 28.73449], [-17.75746, 28.70539], [-17.76403, 28.68318], [-17.75827, 28.64952]],
  'la-palma-fuencaliente': [[-17.75878, 28.648], [-17.76523, 28.64739], [-17.77351, 28.63026], [-17.77939, 28.61776], [-17.78151, 28.5954], [-17.79551, 28.56498], [-17.81235, 28.54086], [-17.82711, 28.5073], [-17.84715, 28.48941], [-17.86263, 28.50407], [-17.86857, 28.50891], [-17.86894, 28.48783], [-17.84363, 28.45995], [-17.83655, 28.47575], [-17.82655, 28.49944], [-17.83968, 28.49467], [-17.85356, 28.50631], [-17.86579, 28.53531], [-17.87211, 28.56089], [-17.87985, 28.58742], [-17.88295, 28.60612], [-17.88058, 28.58849], [-17.87319, 28.56497], [-17.86339, 28.53052], [-17.84956, 28.4941], [-17.82332, 28.51464], [-17.81199, 28.54275], [-17.78929, 28.56247], [-17.7729, 28.58312], [-17.77233, 28.61125], [-17.77048, 28.62802], [-17.76718, 28.64807], [-17.75881, 28.64789]],
  'linkoping-norrkoping': [[15.61551, 58.42203], [15.64582, 58.41567], [15.74467, 58.43741], [15.81386, 58.44356], [15.93837, 58.48774], [15.96654, 58.49895], [15.97282, 58.51811], [15.97332, 58.54023], [16.02155, 58.55356], [16.05991, 58.55494], [16.1187, 58.57995], [16.14115, 58.58564], [16.16319, 58.58505], [16.18686, 58.59267], [16.16097, 58.58488], [16.14811, 58.58596], [16.13286, 58.58192], [16.07295, 58.56003], [16.03126, 58.55389], [15.97506, 58.54239], [15.96355, 58.51575], [15.91023, 58.52701], [15.83635, 58.53984], [15.80341, 58.53467], [15.73578, 58.53118], [15.69891, 58.54155], [15.65292, 58.54408], [15.59861, 58.53428], [15.56568, 58.53149], [15.54177, 58.50913], [15.52068, 58.48196], [15.58669, 58.43045], [15.61585, 58.42204]],
  'linkoping-northeast': [[15.61915, 58.41169], [15.59504, 58.42112], [15.56222, 58.44758], [15.52157, 58.48171], [15.52763, 58.49165], [15.5476, 58.51632], [15.55594, 58.52803], [15.57706, 58.52985], [15.59147, 58.5353], [15.62185, 58.54161], [15.64514, 58.54451], [15.67312, 58.54464], [15.70031, 58.53928], [15.72049, 58.53749], [15.75972, 58.52952], [15.78052, 58.53525], [15.80564, 58.53171], [15.83303, 58.53789], [15.85798, 58.54401], [15.89232, 58.5311], [15.93975, 58.51785], [15.96602, 58.5189], [15.97689, 58.51232], [15.9732, 58.50729], [15.96972, 58.50026], [15.94144, 58.48805], [15.91608, 58.47826], [15.84523, 58.45388], [15.77884, 58.43621], [15.73761, 58.4359], [15.64876, 58.41601], [15.63356, 58.41342], [15.61762, 58.4091]],
};

const round = (value, places) => Number(Number(value).toFixed(places));

const haversine = (a, b) => {
  const toRad = (degrees) => (degrees * Math.PI) / 180;
  const [lon1, lat1] = a;
  const [lon2, lat2] = b;
  const dLat = toRad(lat2 - lat1);
  const dLon = toRad(lon2 - lon1);
  const h =
    Math.sin(dLat / 2) ** 2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
  return 2 * 6371008.8 * Math.asin(Math.sqrt(h));
};

const simplify = (line, max) => {
  if (line.length <= max) return line;
  const step = (line.length - 1) / (max - 1);
  return Array.from({ length: max }, (_, i) => line[Math.round(i * step)]);
};

const publishedKm = (kind, slug) => {
  const path = kind === 'climb' ? `src/content/climbs/${slug}.md` : `src/content/routes/${slug}.md`;
  try {
    const match = readFileSync(path, 'utf8').match(/^distanceKm:\s*([\d.]+)/m) ?? readFileSync(path, 'utf8').match(/^lengthKm:\s*([\d.]+)/m);
    return match ? Number(match[1]) : null;
  } catch {
    return null;
  }
};

async function fetchRoute(slug) {
  const waypoints = ROUTE_WAYPOINTS[slug];
  if (!waypoints) return null;
  const path = `${ROUTE_SRC}/${slug}.geojson`;
  if (existsSync(path)) return JSON.parse(readFileSync(path, 'utf8'));
  const url = `${API}?${new URLSearchParams({
    lonlats: waypoints.map(([lon, lat]) => `${lon},${lat}`).join('|'),
    profile: 'trekking',
    alternativeidx: '0',
    format: 'geojson',
  })}`;
  const response = await fetch(url, { headers: { 'User-Agent': 'samuraibike-geometry/1.0' } });
  if (!response.ok) {
    console.log(`  ! ${slug}: BRouter answered ${response.status}`);
    return null;
  }
  const body = await response.text();
  writeFileSync(path, body);
  await new Promise((resolve) => setTimeout(resolve, 1200));
  return JSON.parse(body);
}

/** Turn a BRouter FeatureCollection into the payload the site renders. */
function payload(kind, slug, feature, name, startPoint, finishPoint) {
  const coordinates = feature.geometry.coordinates;
  const props = feature.properties;
  const line = coordinates.map(([lon, lat]) => [lon, lat]);

  const distances = [0];
  for (let i = 1; i < coordinates.length; i += 1) {
    distances.push(distances[i - 1] + haversine(coordinates[i - 1], coordinates[i]));
  }
  const total = distances[distances.length - 1] || 1;
  const profile = Array.from({ length: 100 }, (_, i) => {
    const target = (i / 99) * total;
    let index = distances.findIndex((distance) => distance >= target);
    if (index < 1) index = 1;
    const before = distances[index - 1];
    const span = distances[index] - before || 1;
    const t = (target - before) / span;
    const elevation = coordinates[index - 1][2] + (coordinates[index][2] - coordinates[index - 1][2]) * t;
    return Math.round(elevation);
  });

  const simplified = simplify(line, MAX_POINTS).map(([lon, lat]) => [round(lon, 5), round(lat, 5)]);
  const centre = simplified[Math.floor(simplified.length / 2)];
  const lengthKm = round(Number(props['track-length']) / 1000, 2);

  return {
    slug,
    kind,
    name,
    startPoint,
    finishPoint,
    lengthKm,
    ascentM: Math.round(Number(props['filtered ascend'])),
    summitM: Math.round(Math.max(...profile)),
    startEle: profile[0],
    map: { center: [centre[1], centre[0]], zoom: 11, line: simplified },
    profile,
    model: {
      tool: props.creator ?? 'BRouter public service',
      base: 'OpenStreetMap',
      elevation: 'SRTM 30 m',
      built: BUILT,
    },
  };
}

const rows = [];
const rejections = {};

function write(kind, slug, geometry) {
  const dir = kind === 'climb' ? CLIMB_OUT : ROUTE_OUT;
  const path = `${dir}/${slug}.json`;
  writeFileSync(path, JSON.stringify(geometry));
  const kb = statSync(path).size / 1024;
  rows.push({ kind, slug, km: geometry.lengthKm, points: geometry.map.line.length, kb });
  if (kb > MAX_KB) console.log(`  ! ${slug} is ${kb.toFixed(1)} KB, over the ${MAX_KB} KB budget`);
}

function accept(kind, slug, lengthKm, extra = '') {
  const published = publishedKm(kind, slug);
  if (!published) {
    console.log(`skip ${slug}: no published distance to check against`);
    if (kind === 'route') rejections[slug] = { reason: 'no-published-distance' };
    return false;
  }
  const error = Math.abs(lengthKm - published) / published;
  if (error > TOLERANCE) {
    console.log(
      `skip ${slug}: modelled ${lengthKm} km vs published ${published} km — ${(error * 100).toFixed(1)}% out, over the ${TOLERANCE * 100}% tolerance${extra ? ` (${extra})` : ''}`
    );
    if (kind === 'route') {
      rejections[slug] = {
        reason: 'distance-tolerance',
        publishedKm: published,
        modelledKm: lengthKm,
        errorPct: Number(((error * 100).toFixed(1))),
        alignment: ROUTE_ALIGNMENT[slug] ?? 'the route\u2019s published start and finish',
        gross: error > 0.25,
      };
    }
    return false;
  }
  return true;
}

/** A payload the current run did not accept must not linger, or the gate checks a stale line. */
const drop = (kind, slug) => {
  const path = `${kind === 'climb' ? CLIMB_OUT : ROUTE_OUT}/${slug}.json`;
  if (existsSync(path)) {
    unlinkSync(path);
    console.log(`  - ${slug}: stale payload removed, it no longer passes`);
  }
};

// --- climbs --------------------------------------------------------------------------------
for (const file of readdirSync(CLIMB_SRC).filter((name) => name.endsWith('.final.json'))) {
  const slug = file.replace('.final.json', '');
  const raw = JSON.parse(readFileSync(`${CLIMB_SRC}/${file}`, 'utf8'));
  if (!raw.profile?.length || !raw.map?.line?.length) {
    drop('climb', slug);
    continue;
  }
  // The gate (F-03) refuses a summit more than 20 m from the published figure. The builder used to
  // publish it regardless, so a rebuild could turn a green gate red; the same rule applies here.
  const publishedSummit = Number(
    readFileSync(`src/content/climbs/${slug}.md`, 'utf8').match(/^summitM:\s*([\d.]+)/m)?.[1] ?? 'NaN'
  );
  if (!Number.isNaN(publishedSummit) && Math.abs(raw.summitM - publishedSummit) > 20) {
    console.log(
      `skip ${slug}: modelled summit ${Math.round(raw.summitM)} m vs published ${publishedSummit} m — over the 20 m tolerance (F-03)`
    );
    drop('climb', slug);
    continue;
  }
  // And the gradient rule from the same audit: ±0.5 percentage points against the published
  // average grade, computed exactly the way the gate does it.
  const publishedGrade = Number(
    readFileSync(`src/content/climbs/${slug}.md`, 'utf8').match(/^avgGrade:\s*([\d.]+)/m)?.[1] ?? 'NaN'
  );
  if (Number.isFinite(publishedGrade) && raw.lengthKm > 0) {
    const modelledGrade = raw.ascentM / (raw.lengthKm * 10);
    if (Math.abs(modelledGrade - publishedGrade) > 0.5) {
      console.log(
        `skip ${slug}: modelled ${modelledGrade.toFixed(2)}% vs published ${publishedGrade}% — over the 0.5 pp tolerance (F-03)`
      );
      drop('climb', slug);
      continue;
    }
  }
  if (!accept('climb', slug, raw.lengthKm)) {
    drop('climb', slug);
    continue;
  }
  write('climb', slug, {
    slug,
    kind: 'climb',
    name: raw.name,
    startPoint: raw.startPoint,
    finishPoint: raw.finishPoint,
    lengthKm: raw.lengthKm,
    ascentM: raw.ascentM,
    summitM: raw.summitM,
    startEle: Math.round(raw.startEle),
    map: {
      center: [round(raw.map.center[0], 4), round(raw.map.center[1], 4)],
      zoom: raw.map.zoom,
      line: simplify(raw.map.line, MAX_POINTS).map(([lng, lat]) => [round(lng, 5), round(lat, 5)]),
    },
    profile: raw.profile.map((metres) => Math.round(metres)),
    model: { tool: 'BRouter public service', base: 'OpenStreetMap', elevation: 'SRTM 30 m', built: BUILT },
  });
}

// --- routes --------------------------------------------------------------------------------
for (const slug of Object.keys(ROUTE_WAYPOINTS)) {
  const collection = await fetchRoute(slug);
  if (!collection?.features?.length) {
    console.log(`skip ${slug}: no extract and no usable response`);
    rejections[slug] = { reason: 'no-extract' };
    drop('route', slug);
    continue;
  }
  const feature = collection.features[0];
  const content = readFileSync(`src/content/routes/${slug}.md`, 'utf8');
  const start = content.match(/^startPoint:\s*(.+)$/m)?.[1].trim() ?? '';
  const finish = content.match(/^finishPoint:\s*(.+)$/m)?.[1].trim() ?? '';
  const geometry = payload('route', slug, feature, slug, start, finish);
  if (!accept('route', slug, geometry.lengthKm)) {
    drop('route', slug);
    continue;
  }
  write('route', slug, geometry);
}

writeFileSync(`${ROUTE_OUT}/_rejections.json`, JSON.stringify(rejections, null, 2));

const byKind = (kind) => rows.filter((row) => row.kind === kind);
console.log(`Route absences recorded: ${Object.keys(rejections).length} (${ROUTE_OUT}/_rejections.json)`);
console.log(`\nClimb payloads: ${byKind('climb').length}; route payloads: ${byKind('route').length}`);
for (const row of rows.sort((a, b) => a.kind.localeCompare(b.kind) || a.slug.localeCompare(b.slug))) {
  console.log(
    `  ${row.kind.padEnd(5)} ${row.slug.padEnd(30)} ${String(row.km).padStart(6)} km  ${String(row.points).padStart(3)} pts  ${row.kb.toFixed(1)} KB`
  );
}
