"""Genere le PCB du visage LED, option B (plaque devant la tete).

Lancer avec le Python de KiCad :
  python.exe build_pcb_B.py pcb_geo_B.json ../visage_led.kicad_pcb

Coordonnees de pcb_geo_B.json : (u, v+424), u = horizontal, v = vertical dans le plan
du bord de l'ouverture (repere du cadre SolidCraft, cadre/option_B).
"""
import os, sys, json, pcbnew

geo = json.load(open(sys.argv[1])); outp = sys.argv[2]
LIB = os.environ.get("KICAD_FOOTPRINTS") or os.path.join(os.path.dirname(sys.executable), "..", "share", "kicad", "footprints") + "/"
mm = pcbnew.FromMM


def P(u, z):
    return pcbnew.VECTOR2I(mm(100 + u), mm(100 - (z - 424)))


b = pcbnew.CreateEmptyBoard(); b.SetCopperLayerCount(4)
b.GetDesignSettings().m_MinThroughDrill = mm(0.2)


def poly(pts, layer, width=0.1):
    for i in range(len(pts) - 1):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(layer); s.SetWidth(mm(width))
        s.SetStart(P(*pts[i])); s.SetEnd(P(*pts[i + 1])); b.Add(s)


def text(t, layer, u, z, size=1.0, mirror=True):
    x = pcbnew.PCB_TEXT(b); x.SetText(t); x.SetLayer(layer); x.SetPosition(P(u, z))
    x.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); x.SetMirrored(mirror); b.Add(x)


# Contour (avec les 4 encoches des bossages de la facade) et trou de l'objectif
poly(geo['outline'], pcbnew.Edge_Cuts)
cu, cz, cr = geo['cam']
c = pcbnew.PCB_SHAPE(b); c.SetShape(pcbnew.SHAPE_T_CIRCLE); c.SetLayer(pcbnew.Edge_Cuts); c.SetWidth(mm(0.1))
c.SetCenter(P(cu, cz)); c.SetEnd(P(cu + cr, cz)); b.Add(c)


def fp(lib, name, ref, val, u, z, rot=0, back=False, hide_ref=False):
    f = pcbnew.FootprintLoad(LIB + lib + ".pretty", name); f.SetReference(ref); f.SetValue(val)
    f.SetPosition(P(u, z)); f.SetOrientationDegrees(rot); b.Add(f)
    if back:
        f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    if hide_ref:
        f.Reference().SetVisible(False)
        for g in list(f.GraphicalItems()):
            if g.GetLayer() == pcbnew.F_SilkS:
                g.SetLayer(pcbnew.F_Fab)
    f.Value().SetVisible(False)
    return f


# Face avant : LED
for i, (u, z) in enumerate(geo['leds']):
    fp("LED_SMD", "LED_0402_1005Metric", f"D{i+1}", "LED", u, z, hide_ref=True)

# Dos : composants (u, v+424)
u1 = fp("RF_Module", "ESP32-S3-WROOM-1U", "U1", "ESP32-S3-WROOM-1U", -22.5, 438, back=True)
smd = [q for q in u1.Pads() if q.GetDrillSizeX() == 0][0].GetLayerSet()
for pd in u1.Pads():  # pas de vias sous le module : rien ne traverse vers la face avant
    if pd.GetDrillSizeX() > 0:
        pd.SetAttribute(pcbnew.PAD_ATTRIB_SMD); pd.SetDrillSize(pcbnew.VECTOR2I(0, 0)); pd.SetLayerSet(smd)
for i, (u, z) in enumerate([(-23, 419), (23, 419), (-6, 403), (6, 403)]):
    ref = f"U{2+i}" if i < 3 else "U7"
    fp("Package_DFN_QFN", "QFN-60-1EP_7x7mm_P0.4mm_EP3.4x3.4mm", ref, "IS31FL3741", u, z, back=True)
fp("Package_SO", "SSOP-28_5.3x10.2mm_P0.65mm", "U5", "FE1.1s hub USB", 27, 437, back=True)
fp("Package_TO_SOT_SMD", "SOT-23-5", "U6", "LDO 3V3", 15.5, 441.5, back=True)
# J1 : USB vers la Thor en 5 fils (VBUS, D-, D+, CC, GND), cable fait d'un cordon USB-C coupe.
# R1 (5,1 k vers GND sur CC) : sans elle, un port USB-C ne fournit pas le 5 V. La tension de CC,
# lue par l'ESP32, dit aussi le courant annonce par le port (0,4 V : 500/900 mA, 0,9 V : 1,5 A, 1,7 V : 3 A).
fp("Connector_JST", "JST_GH_BM05B-GHS-TBT_1x05-1MP_P1.25mm_Vertical", "J1", "USB vers Thor (JST GH 5 vertical, avec CC)", 23, 447.75, back=True)
fp("Resistor_SMD", "R_0402_1005Metric", "R1", "5k1 CC (Rd)", 19.5, 443.4, back=True, hide_ref=True)
fp("Connector_JST", "JST_GH_BM04B-GHS-TBT_1x04-1MP_P1.25mm_Vertical", "J2", "Camera USB (JST GH 4 vertical)", 0, 411, back=True)

# Reperes de montage (calque B.Fab, non fabrique) : anneau du dos, montants, support objectif, carte camera
poly(geo['dos_ring_inner'], pcbnew.B_Fab, 0.2)
for k in geo['keepout_back']:
    poly(k, pcbnew.B_Fab, 0.2)
h = 19; ccz = cz + 0.9
poly([(-h, ccz - h), (h, ccz - h), (h, ccz + h), (-h, ccz + h), (-h, ccz - h)], pcbnew.B_Fab, 0.15)
text("CAMERA OV9732 (8 mm derriere)", pcbnew.B_Fab, 0, ccz - 16, 1.0)
text("G1 VISAGE LED v0.4 (option B)", pcbnew.B_SilkS, 0, 396.5, 1.0)


# Controle : chaque composant du dos dans la zone permise et hors des zones interdites
def inside(pt, pg):
    x, y = pt; n = len(pg); ins = False
    for i in range(n - 1):
        x1, y1 = pg[i]; x2, y2 = pg[i + 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            ins = not ins
    return ins


def overlap(bb, pg):
    xs = [p[0] for p in pg]; ys = [p[1] for p in pg]
    return not (bb[2] < min(xs) or bb[0] > max(xs) or bb[3] < min(ys) or bb[1] > max(ys))


probs = []
for f in b.GetFootprints():
    if f.GetReference().startswith('D'):
        continue
    bb = f.GetCourtyard(pcbnew.B_CrtYd).BBox() if f.GetSide() else None
    if bb is None or bb.GetWidth() == 0:
        bb = f.GetBoundingBox(False)
    u0 = pcbnew.ToMM(bb.GetLeft()) - 100; u1_ = pcbnew.ToMM(bb.GetRight()) - 100
    z0 = 424 - (pcbnew.ToMM(bb.GetBottom()) - 100); z1 = 424 - (pcbnew.ToMM(bb.GetTop()) - 100)
    corners = [(u0, z0), (u1_, z0), (u1_, z1), (u0, z1)]
    if not all(inside(p, geo['allowed_back']) for p in corners):
        probs.append(f"{f.GetReference()} sort de la zone permise (anneau du dos)")
    for k in geo['keepout_back']:
        if overlap((u0, z0, u1_, z1), k):
            probs.append(f"{f.GetReference()} touche une zone interdite")
print('controle dos :', 'OK' if not probs else probs)
b.Save(outp)
print('ok', len(b.GetFootprints()), 'empreintes,', len(geo['leds']), 'LED')
