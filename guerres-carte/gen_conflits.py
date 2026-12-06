import json, math
d = json.load(open('/home/instinct/video-publisher/guerres-carte/data/guerres.json'))
feats = []
for x in d:
    base = 5.0 if x['kind']=='guerre' else 2.6
    if x['deaths']: r = min(16.0, base + 1.8*math.log10(max(x['deaths'],1)))
    else: r = base
    feats.append({'type':'Feature','geometry':{'type':'Point','coordinates':[x['lon'],x['lat']]},
                  'properties':{'n':x['name'] or '','s':x['start'],'e':x['end'],'k':x['kind'],'d':x['deaths'] or 0,'r':round(r,2)}})
out = {'type':'FeatureCollection','features':feats}
json.dump(out, open('/home/instinct/video-publisher/guerres-carte/data/conflits.geojson','w'), ensure_ascii=False)
print('features:', len(feats))
