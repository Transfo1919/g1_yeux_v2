"""Exporte la geometrie du visage (repere u, v du plan du bord) pour le simulateur.

Lancer depuis la racine du projet :  python simulateur/exporter_geo.py
Ecrit simulateur/geo.js (contours en mm, v = z - 424, u vers la droite vu de face).
"""
import json, os
from shapely.geometry import Polygon

ICI = os.path.dirname(os.path.abspath(__file__))
GEN = os.path.join(ICI, "..", "pcb", "visage_led", "generateur")
geo = json.load(open(os.path.join(GEN, "pcb_geo_B.json")))
C0 = Polygon(json.load(open(os.path.join(GEN, "contour_ouverture_C0.json")))["P0"])

def pts(poly, n=0.15):
    p = poly.simplify(n)
    return [[round(x, 2), round(y, 2)] for x, y in p.exterior.coords]

z0 = 424.0
out = {
    "facade": pts(C0.buffer(7, join_style=1)),
    "acrylique": pts(C0.buffer(5, join_style=1)),
    "fenetre": pts(C0.buffer(3, join_style=1)),
    "pcb": [[round(u, 2), round(z - z0, 2)] for u, z in geo["outline"]],
    "leds": [[u, round(z - z0, 2)] for u, z in geo["leds"]],
    "leds_eco": [[u, round(z - z0, 2)] for u, z in json.load(open(os.path.join(ICI, "..", "pcb", "visage_led_eco", "generateur", "pcb_geo_eco.json")))["leds"]],
    "objectif": {"u": geo["cam"][0], "v": round(geo["cam"][1] - z0, 2), "r_trou": 8.25, "r_objectif": 7.75},
    "vis": geo["boss"],
}
with open(os.path.join(ICI, "geo.js"), "w") as f:
    f.write("// Genere par exporter_geo.py, ne pas modifier a la main\nconst GEO = " + json.dumps(out, separators=(",", ":")) + ";\n")
print(len(out["leds"]), "LED", {k: len(v) for k, v in out.items() if isinstance(v, list)})
