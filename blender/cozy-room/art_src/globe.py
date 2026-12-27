"""World map for the globe from Natural Earth outlines (public domain). Pass the 110m countries GeoJSON path in NE_JSON."""
import json, os
from kit import *
W, H = 2048, 1024
def globe():
    a = Art(W, H, '#1f6fb8', 0, .03); a.dots('#2f8ad0', 20, lambda u, v: .5, angle=.35); px = lambda q: (round((q[0] + 180) / 360 * W, 1), round((90 - q[1]) / 180 * H, 1)); pal = {'Africa': ['#ff9a4a', '#ffb35c', '#f5813a'], 'Asia': ['#ff5f7a', '#f2486a', '#ff7f8a'], 'Europe': ['#ffd84a', '#ffc52e', '#ffe37a'], 'North America': ['#63c96a', '#4db45c', '#86d872'], 'South America': ['#a06ae0', '#8a55cc', '#b888ee'], 'Oceania': ['#ff8ac0', '#f26aa8'], 'Antarctica': ['#eef2fb'], '': ['#eef2fb']}
    [a.line([(0, y), (W, y)], '#fff', 1.6, opacity=.28) for y in range(0, H, 128)]; [a.line([(x, 0), (x, H)], '#fff', 1.6, opacity=.28) for x in range(0, W, 128)]
    for i, f in enumerate(json.load(open(os.environ['NE_JSON']))['features']):
        g = f['geometry']; c = pal.get(f['properties'].get('CONTINENT', ''), pal['']); d = ''
        for poly in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
            for r in poly: d += 'M' + 'L'.join('%s,%s' % px(q) for q in r) + 'Z'
        a.path(d, '#0d1238', stroke='#0d1238', stroke_width=9, stroke_linejoin='round'); f['_'] = (d, '#eef2fb' if f['properties'].get('NAME') == 'Greenland' else c[i % len(c)])
        a.keep = getattr(a, 'keep', []) + [f['_']]
    [a.path(d, c, stroke='#0d1238', stroke_width=1.8, stroke_linejoin='round') for d, c in a.keep]; a.dots('#0d1238', 14, lambda u, v: .22, angle=.8, op=.14); return a
A = {'globe': globe()} if 'NE_JSON' in os.environ else {}
