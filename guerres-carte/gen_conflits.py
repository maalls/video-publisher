import json, math
d = json.load(open('/home/instinct/video-publisher/guerres-carte/data/guerres.json'))
feats = []
skip=0
for x in d:
    if x.get("lat") is None or x.get("lon") is None:
        skip+=1
        continue
    base = {'guerre':5.0,'conflit':4.0,'operation':3.2,'bataille':2.6,'frappe':2.2}.get(x['kind'],2.6)
    if x['deaths']: r = min(16.0, base + 1.8*math.log10(max(x['deaths'],1)))
    else: r = base
    feats.append({'type':'Feature','geometry':{'type':'Point','coordinates':[x['lon'],x['lat']]},
                  'properties':{'n':x['name'] or '','s':x['start'],'e':x['end'],'k':x['kind'],'d':x['deaths'] or 0,'r':round(r,2)}})
out = {'type':'FeatureCollection','features':feats}
json.dump(out, open('/home/instinct/video-publisher/guerres-carte/data/conflits.geojson','w'), ensure_ascii=False)
print('features:', len(feats), 'skipped-no-coords:', skip)
