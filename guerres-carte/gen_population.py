import csv, json, math
# Serie annuelle -1000..2023 : points natifs OWID (HYDE/Gapminder/Maddison),
# interpolation log-lineaire entre points natifs, flag natif/interpole.
SRC = "/home/instinct/video-publisher/guerres-carte/data/owid/population.csv"
Y0, Y1 = -1000, 2023
ents = {}
for row in csv.reader(open(SRC)):
    if row[0] == "Entity": continue
    name, code, y, p = row[0], row[1], int(row[2]), float(row[3])
    if not code: continue  # agregats sans code (World, continents) : exclus
    ents.setdefault(code, {"name": name, "pts": {}})["pts"][y] = p
out = {"start": Y0, "end": Y1, "source": "OWID population.csv (HYDE 3.2, Gapminder, Maddison) CC BY 4.0",
       "note": "valeurs annuelles; natives aux annees listees dans native, interpolees log-lineaire sinon",
       "native": {}, "values": {}}
for code, e in ents.items():
    pts = sorted(e["pts"].items())
    if pts[-1][0] < Y0: continue
    native = [y for y, _ in pts if Y0 <= y <= Y1]
    if not native: continue
    vals = [None] * (Y1 - Y0 + 1)
    for y, p in pts:
        if Y0 <= y <= Y1: vals[y - Y0] = int(round(p))
    first, last = native[0], native[-1]
    prev = first
    for nxt in native[1:]:
        p0, p1 = e["pts"][prev], e["pts"][nxt]
        for y in range(prev + 1, nxt):
            t = (y - prev) / (nxt - prev)
            v = math.exp(math.log(max(p0, 1)) + t * (math.log(max(p1, 1)) - math.log(max(p0, 1))))
            vals[y - Y0] = int(round(v))
        prev = nxt
    out["native"][code] = native
    out["values"][code] = vals[first - Y0: last - Y0 + 1]
    out["values"][code] = [first] + out["values"][code]  # 1er element = annee de debut de la serie
json.dump(out, open("/home/instinct/video-publisher/guerres-carte/data/population-annuel.json", "w"))
import os
print("entites:", len(out["values"]), "taille Mo:", round(os.path.getsize("/home/instinct/video-publisher/guerres-carte/data/population-annuel.json") / 1e6, 1))
