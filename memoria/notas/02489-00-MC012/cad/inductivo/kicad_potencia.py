"""Arma potencia/potencia.kicad_pcb (KiCad 7) con el mejor ruteo de rutear_potencia.py, corre el control de reglas y, con -f, exporta la fabricación. Correr con el python del sistema."""
import pcbnew as K,json,glob,os,subprocess,sys,re,collections; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); from potencia_datos import P,RP,RB,ANCHO
Q=D+'/potencia'; fs=glob.glob(Q+'/rutas_*.json')
if fs: d=min((json.load(open(f)) for f in fs),key=lambda d:(d['mal'],len(d['agujeros']))); json.dump(d,open(Q+'/rutas.json','w')); [os.remove(f) for f in fs]
d=json.load(open(Q+'/rutas.json')); print('sin unir',d['mal']); mm=K.FromMM; V=lambda x,z:K.VECTOR2I(mm(100+x),mm(100-z)); f=Q+'/potencia.kicad_pcb'
b=K.BOARD(); b.SetCopperLayerCount(6); CU={6:K.F_Cu,5:K.In1_Cu,4:K.In2_Cu,3:K.In3_Cu,2:K.In4_Cu,1:K.B_Cu}
s=b.GetDesignSettings(); s.SetBoardThickness(mm(.8)); s.m_TrackMinWidth=mm(.1); s.m_MinClearance=mm(.099); s.m_ViasMinSize=mm(.45); s.m_MinThroughDrill=mm(.2); s.m_ViasMinAnnularWidth=mm(.124); s.m_CopperEdgeClearance=mm(.199); s.m_HoleClearance=mm(.2); s.m_HoleToHoleMin=mm(.25); s.m_SolderMaskExpansion=mm(.03); s.m_SolderMaskMinWidth=mm(0)
nc=s.m_NetSettings.m_DefaultNetClass; nc.SetClearance(mm(.099)); nc.SetTrackWidth(mm(.1)); nc.SetViaDiameter(mm(.45)); nc.SetViaDrill(mm(.2)); R={}
def red(n):
    if n not in R: R[n]=K.NETINFO_ITEM(b,n); b.Add(R[n])
    return R[n]
for n,(v,x,z,a,h,_,pads,l) in P.items():
    A=l==6; F=K.FOOTPRINT(b); F.SetReference(n); F.SetValue(v); F.SetPosition(V(x,z)); F.SetLayer(K.F_Cu if A else K.B_Cu); F.SetAttributes(K.FP_SMD); F.Reference().SetVisible(False); F.Value().SetVisible(False)
    for k,px,pz,w,hh,r in pads:
        q=K.PAD(F); q.SetNumber(k); q.SetAttribute(K.PAD_ATTRIB_SMD); q.SetShape(K.PAD_SHAPE_RECT); q.SetSize(K.VECTOR2I(mm(w),mm(hh))); L=K.LSET(); [L.AddLayer(c) for c in((K.F_Cu,K.F_Mask,K.F_Paste) if A else (K.B_Cu,K.B_Mask,K.B_Paste))]; q.SetLayerSet(L); q.SetPosition(V(px,pz)); q.SetNet(red(r)); F.Add(q); q.SetLocalCoord()
    g=K.FP_SHAPE(F,K.SHAPE_T_RECT); g.SetLayer(K.F_Fab if A else K.B_Fab); g.SetWidth(mm(.05)); g.SetStart(V(x-a,z-h)); g.SetEnd(V(x+a,z+h)); g.SetLocalCoord(); F.Add(g)
    if n[0] in 'UD':
        _,px,pz,w,hh,_=pads[0] if n[0]=='U' else pads[1]; x1=px+(.45 if n=='U3' else 0)*0; g=K.FP_SHAPE(F,K.SHAPE_T_CIRCLE); g.SetLayer(K.F_SilkS if A else K.B_SilkS); g.SetWidth(mm(.12)); c=V(px,pz+hh/2+.2) if n!='U6' else V(px,pz-hh/2-.2); g.SetStart(c); g.SetEnd(K.VECTOR2I(c.x+mm(.06),c.y)); g.SetLocalCoord(); F.Add(g)
    b.Add(F)
for n,c,p in d['pistas']:
    for u,v in zip(p[:-1],p[1:]): t=K.PCB_TRACK(b); t.SetStart(V(*u)); t.SetEnd(V(*v)); t.SetWidth(mm(ANCHO.get(n,.1))); t.SetLayer(CU[c]); t.SetNet(red(n)); b.Add(t)
for n,p in {(r,tuple(round(k,3) for k in p)) for r,p in d['agujeros']}: t=K.PCB_VIA(b); t.SetPosition(V(*p)); t.SetDrill(mm(.2)); t.SetWidth(mm(.45)); t.SetNet(red(n)); b.Add(t)
g=K.PCB_SHAPE(b,K.SHAPE_T_CIRCLE); g.SetLayer(K.Edge_Cuts); g.SetWidth(mm(.05)); g.SetCenter(V(0,0)); g.SetEnd(V(RB,0)); b.Add(g)
import math
for c,n in((5,'GND'),(2,'VM'),(6,'GND'),(1,'GND')):
    z=K.ZONE(b); z.SetLayer(CU[c]); z.SetNet(red(n)); z.SetLocalClearance(mm(.12)); z.SetMinThickness(mm(.15)); z.SetPadConnection(K.ZONE_CONNECTION_FULL); z.SetIslandRemovalMode(K.ISLAND_REMOVAL_MODE_ALWAYS); o=z.Outline(); o.NewOutline(); [o.Append(V((RP-.25)*math.cos(k*math.pi/36),(RP-.25)*math.sin(k*math.pi/36))) for k in range(72)]; b.Add(z)
K.SaveBoard(f,b); b=K.LoadBoard(f); K.ZONE_FILLER(b).Fill(b.Zones()); K.SaveBoard(f,b); K.WriteDRCReport(b,Q+'/control.txt',K.EDA_UNITS_MILLIMETRES,True); t=open(Q+'/control.txt').read(); print(collections.Counter(re.findall(r'^\[(\w+)\]',t,re.M)),re.findall(r'\*\* Found.*',t))
if '-f' in sys.argv:
    G=Q+'/gerber'; os.makedirs(G,exist_ok=True)
    for a in(['gerbers','-o',G,'-l','F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts'],['drill','-o',G+'/'],['pos','--format','csv','--units','mm','-o',G+'/posiciones.csv']): subprocess.run(['kicad-cli','pcb','export',*a,f],check=True)
