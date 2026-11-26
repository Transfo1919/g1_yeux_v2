import os, sys, json, math, pcbnew
geo=json.load(open(sys.argv[1])); outp=sys.argv[2]
LIB = os.environ.get("KICAD_FOOTPRINTS") or os.path.join(os.path.dirname(sys.executable), "..", "share", "kicad", "footprints") + "/"
mm=pcbnew.FromMM
def P(y,z): return pcbnew.VECTOR2I(mm(100+y), mm(100-(z-424)))
b=pcbnew.CreateEmptyBoard(); b.SetCopperLayerCount(4); b.GetDesignSettings().m_MinThroughDrill=mm(0.2)
# contour
o=geo['outline']
for i in range(len(o)-1):
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
    s.SetStart(P(*o[i])); s.SetEnd(P(*o[i+1])); b.Add(s)
cy,cz,cr=geo['cam']
c=pcbnew.PCB_SHAPE(b); c.SetShape(pcbnew.SHAPE_T_CIRCLE); c.SetLayer(pcbnew.Edge_Cuts); c.SetWidth(mm(0.1))
c.SetCenter(P(cy,cz)); c.SetEnd(P(cy+cr,cz)); b.Add(c)
def fp(lib,name,ref,val,y,z,rot=0,back=False,hide_ref=False):
    f=pcbnew.FootprintLoad(LIB+lib+".pretty",name); f.SetReference(ref); f.SetValue(val)
    f.SetPosition(P(y,z)); f.SetOrientationDegrees(rot); b.Add(f)
    if back: f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    if hide_ref:
        f.Reference().SetVisible(False)
        for g in list(f.GraphicalItems()):
            if g.GetLayer() in (pcbnew.F_SilkS,): g.SetLayer(pcbnew.F_Fab)
    f.Value().SetVisible(False)
    return f
for i,(y,z) in enumerate(geo['leds']): fp("LED_SMD","LED_0402_1005Metric",f"D{i+1}","LED",y,z,hide_ref=True)
for i,(y,z) in enumerate(geo['holes']): fp("MountingHole","MountingHole_2.2mm_M2",f"H{i+1}","M2",y,z)
u1=fp("RF_Module","ESP32-S3-WROOM-1U","U1","ESP32-S3-WROOM-1U",-25,443,back=True)
smd=[q for q in u1.Pads() if q.GetDrillSizeX()==0][0].GetLayerSet()
for pd in u1.Pads():
    if pd.GetDrillSizeX()>0:
        pd.SetAttribute(pcbnew.PAD_ATTRIB_SMD); pd.SetDrillSize(pcbnew.VECTOR2I(0,0)); pd.SetLayerSet(smd)
for i,(y,z) in enumerate([(-26,419),(26,419),(0,404)]):
    fp("Package_DFN_QFN","QFN-60-1EP_7x7mm_P0.4mm_EP3.4x3.4mm",f"U{2+i}","IS31FL3741",y,z,back=True)
fp("Package_SO","SSOP-28_5.3x10.2mm_P0.65mm","U5","FE1.1s hub USB",27,437,back=True)
fp("Package_TO_SOT_SMD","SOT-23-5","U6","LDO 3V3",17,444,back=True)
fp("Connector_JST","JST_GH_SM04B-GHS-TB_1x04-1MP_P1.25mm_Horizontal","J1","USB vers Thor (JST GH 4)",26,449.5,rot=180,back=True)
fp("Connector_JST","JST_SH_SM04B-SRSS-TB_1x04-1MP_P1.00mm_Horizontal","J2","Camera USB",-12,408,back=True)
# retirer les LED qui tombent sur un trou traversant d'un composant du dos
holes=[]
for f in b.GetFootprints():
    if f.GetReference().startswith('D'): continue
    for pd in f.Pads():
        if pd.GetDrillSizeX()>0:
            bb=pd.GetBoundingBox(); bb.Inflate(mm(0.4)); holes.append(bb)
rm=[f for f in b.GetFootprints() if f.GetReference().startswith('D') and any(bb.Intersects(pd.GetBoundingBox()) for pd in f.Pads() for bb in holes)]
for f in rm: b.Remove(f)
print('LED retirees sur trous:',len(rm))
# camera module placeholder (32x32, a confirmer)
h=19; cz=cz+0.9  # carte camera 38x38, objectif ~0,9 mm sous son centre
for a,bb in [((-h,cz-h),(h,cz-h)),((h,cz-h),(h,cz+h)),((h,cz+h),(-h,cz+h)),((-h,cz+h),(-h,cz-h))]:
    s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.B_Fab); s.SetWidth(mm(0.25))
    s.SetStart(P(*a)); s.SetEnd(P(*bb)); b.Add(s)
t=pcbnew.PCB_TEXT(b); t.SetText("CAMERA HBVCAM OV9732 38x38\n20 mm en retrait, tenue par le cadre"); t.SetLayer(pcbnew.B_Fab); t.SetPosition(P(0,cz-12)); t.SetTextSize(pcbnew.VECTOR2I(mm(1.2),mm(1.2))); t.SetMirrored(True); b.Add(t)
t=pcbnew.PCB_TEXT(b); t.SetText("G1 VISAGE LED v0.2"); t.SetLayer(pcbnew.B_SilkS); t.SetPosition(P(0,396.5)); t.SetTextSize(pcbnew.VECTOR2I(mm(1.0),mm(1.0))); t.SetMirrored(True); b.Add(t)
b.Save(outp); print('ok', len(b.GetFootprints()),'footprints')
