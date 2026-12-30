"""Arma placa/sensor.kicad_pcb (KiCad 7), corre el control de reglas y exporta los archivos de fabricación. Correr con el python del sistema, que trae pcbnew."""
import pcbnew as K,math,json,os,subprocess,sys; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); from placa_datos import P,ANCHO
d=json.load(open(D+'/placa/rutas.json')); mm=K.FromMM; V=lambda x,z:K.VECTOR2I(mm(100-x),mm(100-z)); f=D+'/placa/sensor.kicad_pcb'      # vista de atrás: x del conjunto hacia la izquierda
b=K.BOARD(); b.SetCopperLayerCount(6); CU={6:K.F_Cu,5:K.In1_Cu,4:K.In2_Cu,3:K.In3_Cu,2:K.In4_Cu,1:K.B_Cu}
s=b.GetDesignSettings(); s.SetBoardThickness(mm(.8)); s.m_TrackMinWidth=mm(.1); s.m_MinClearance=mm(.099); s.m_ViasMinSize=mm(.45); s.m_MinThroughDrill=mm(.2); s.m_ViasMinAnnularWidth=mm(.124); s.m_CopperEdgeClearance=mm(.199); s.m_HoleClearance=mm(.2); s.m_HoleToHoleMin=mm(.25); s.m_SolderMaskExpansion=mm(.03); s.m_SolderMaskMinWidth=mm(0)
nc=s.m_NetSettings.m_DefaultNetClass; nc.SetClearance(mm(.099)); nc.SetTrackWidth(mm(.1)); nc.SetViaDiameter(mm(.45)); nc.SetViaDrill(mm(.2))
R={}
def red(n):
    if n not in R: R[n]=K.NETINFO_ITEM(b,n); b.Add(R[n])
    return R[n]
def pista(c,n,p,a=None):
    a=a or (.1 if n[0] in 'AB' and len(n)==2 else ANCHO.get(n,.1))
    for u,v in zip(p[:-1],p[1:]):
        if abs(u[0]-v[0])+abs(u[1]-v[1])<1e-6: continue
        t=K.PCB_TRACK(b); t.SetStart(V(*u)); t.SetEnd(V(*v)); t.SetWidth(mm(a)); t.SetLayer(CU[c]); t.SetNet(red(n)); b.Add(t)
def curva(c,n,p):               # los puntos seguidos con el mismo radio van como un solo arco
    i=0; r=[math.hypot(*q) for q in p]
    while i<len(p)-1:
        j=i+1
        while j<len(p) and abs(r[j]-r[i])<1e-6: j+=1
        j-=1
        if j-i>=2:
            a,z=(math.atan2(p[k][1],p[k][0]) for k in(i,j)); m=(a+z)/2; t=K.PCB_ARC(b); t.SetStart(V(*p[i])); t.SetMid(V(r[i]*math.cos(m),r[i]*math.sin(m))); t.SetEnd(V(*p[j])); t.SetWidth(mm(.1)); t.SetLayer(CU[c]); t.SetNet(red(n)); b.Add(t); i=j
        else: pista(c,n,p[i:i+2]); i+=1
def agujero(n,p): t=K.PCB_VIA(b); t.SetPosition(V(*p)); t.SetDrill(mm(.2)); t.SetWidth(mm(.45)); t.SetNet(red(n)); b.Add(t)
def comp(ref,val,x,z,pads,mw=0,mh=0,nt=None,l=6):
    A=l==6; F=K.FOOTPRINT(b); F.SetLayer(K.F_Cu if A else K.B_Cu); F.SetReference(ref); F.SetValue(val); F.SetPosition(V(x,z)); F.SetAttributes(K.FP_SMD if nt is None else K.FP_EXCLUDE_FROM_BOM|K.FP_EXCLUDE_FROM_POS_FILES)
    F.Reference().SetVisible(False); F.Value().SetVisible(False)
    for k,px,pz,w,h,n in pads:
        q=K.PAD(F); q.SetNumber(k); q.SetAttribute(K.PAD_ATTRIB_SMD); q.SetShape(K.PAD_SHAPE_RECT); q.SetSize(K.VECTOR2I(mm(w),mm(h))); L=K.LSET(); L.AddLayer(K.F_Cu if A else K.B_Cu)
        if ref=='M1' and k=='3':           # anillo de masa del micrófono, con el agujero por donde escucha
            q.SetAttribute(K.PAD_ATTRIB_PTH); q.SetShape(K.PAD_SHAPE_CIRCLE); q.SetDrillSize(K.VECTOR2I(mm(.8),mm(.8))); L=q.PTHMask()
        if nt is None: L.AddLayer(K.F_Mask if A else K.B_Mask); ref[0] in 'KSFT' or L.AddLayer(K.F_Paste if A else K.B_Paste)
        q.SetLayerSet(L); q.SetPosition(V(px,pz)); q.SetNet(red(n)); F.Add(q); nt is None or q.SetOrientation(K.EDA_ANGLE(nt,K.DEGREES_T)); q.SetLocalCoord()
    if mw:
        g=K.FP_SHAPE(F,K.SHAPE_T_RECT); g.SetLayer(K.F_Fab if A else K.B_Fab); g.SetWidth(mm(.05)); g.SetStart(V(x-mw,z-mh)); g.SetEnd(V(x+mw,z+mh)); g.SetLocalCoord(); F.Add(g)
    if ref[0] in 'UYDM':           # marca de la pata 1 (en D1, cátodo): afuera del cuerpo, del lado de esa pata
        _,px,pz,w,h,_=pads[1 if ref[0]=='D' else 0]; e=[(abs(px-x)+w/2-mw,(math.copysign(w/2+.17,px-x),0)),(abs(pz-z)+h/2-mh,(0,math.copysign(h/2+.17,pz-z)))]
        dx,dz=max(e)[1]; g=K.FP_SHAPE(F,K.SHAPE_T_CIRCLE); g.SetLayer(K.F_SilkS if A else K.B_SilkS); g.SetWidth(mm(.12)); q=V(px+dx,pz+dz); g.SetStart(q); g.SetEnd(K.VECTOR2I(q.x+mm(.06),q.y)); g.SetLocalCoord(); F.Add(g)
    if nt is not None: F.AddNetTiePadGroup('1,2')
    b.Add(F)
for n,(v,x,z,a,h,_,pads,l) in P.items(): comp(n,v,x,z,pads,a,h,l=l)
for i,B in d['bobinas'].items():
    for c,p in B['capas'].items(): curva(int(c),'A'+i,p)
    for v in B['agujeros']: agujero('A'+i,v)
    e,_,s,q=d['fin'][i]; comp('NT'+i,'union',*e,[('1',*e,.3,.1,'A'+i),('2',*q,.3,.1,'B'+i)],nt=-s)
for n,c,p in d['pistas']: pista(c,n,p)
for n,c,a,p in d['fijas']: pista(c,n,p,a)
for n,p in d['agujeros']: agujero(n,p)
J=json.load(open(D+'/placa/borde.json')); ini=J['borde'][0][1]; ant=ini
for k,(t,u,m,v) in enumerate(J['borde']):
    if k==len(J['borde'])-1: v=ini
    g=K.PCB_SHAPE(b,K.SHAPE_T_SEGMENT if t=='LINE' else K.SHAPE_T_ARC); g.SetLayer(K.Edge_Cuts); g.SetWidth(mm(.05))
    if t=='LINE': g.SetStart(V(*ant)); g.SetEnd(V(*v))
    else: g.SetArcGeometry(V(*ant),V(*m),V(*v))
    b.Add(g); ant=v
for k,(x,z_) in enumerate(J['tornillos']):          # agujeros de los tornillos M1,2: 1,3 mm sin metalizar
    F=K.FOOTPRINT(b); F.SetReference('H%d'%(k+1)); F.SetValue('M1,2'); F.SetPosition(V(x,z_)); F.SetAttributes(K.FP_EXCLUDE_FROM_BOM|K.FP_EXCLUDE_FROM_POS_FILES); F.Reference().SetVisible(False); F.Value().SetVisible(False)
    q=K.PAD(F); q.SetAttribute(K.PAD_ATTRIB_NPTH); q.SetShape(K.PAD_SHAPE_CIRCLE); q.SetSize(K.VECTOR2I(mm(1.3),mm(1.3))); q.SetDrillSize(K.VECTOR2I(mm(1.3),mm(1.3))); q.SetLayerSet(q.UnplatedHoleMask()); q.SetPosition(V(x,z_)); F.Add(q); q.SetLocalCoord(); b.Add(F)
def zona(c,n,pol,pr=0):
    z=K.ZONE(b); z.SetLayer(CU[c]); z.SetNet(red(n)); z.SetLocalClearance(mm(.13)); z.SetMinThickness(mm(.15)); z.SetPadConnection(K.ZONE_CONNECTION_FULL); z.SetIslandRemovalMode(K.ISLAND_REMOVAL_MODE_ALWAYS); z.SetAssignedPriority(pr); o=z.Outline(); o.NewOutline(); [o.Append(V(x,y)) for x,y in pol]; b.Add(z)
for c,n,g in((5,'GND','ZC'),(2,'VM','ZV')): [zona(c,n,p,k) for k,p in enumerate(json.load(open(D+'/placa/planos.json'))[g])]
for c in(6,1): zona(c,'GND',[(19.4,-.1),(27.5,-.1),(27.5,11.3),(19.4,11.3)])          # relleno de masa en las dos caras, lejos de las bobinas: calor y blindaje
K.SaveBoard(f,b); b=K.LoadBoard(f); K.ZONE_FILLER(b).Fill(b.Zones()); K.SaveBoard(f,b); K.WriteDRCReport(b,D+'/placa/control.txt',K.EDA_UNITS_MILLIMETRES,True)
import re,collections; t=open(D+'/placa/control.txt').read(); print(collections.Counter(re.findall(r'^\[(\w+)\]',t,re.M)),re.findall(r'\*\* Found.*',t))
if '-f' in sys.argv:
    G=D+'/placa/gerber'; os.makedirs(G,exist_ok=True); subprocess.run(['kicad-cli','pcb','export','gerbers','-o',G,'-l','F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts',f],check=True); subprocess.run(['kicad-cli','pcb','export','drill','-o',G+'/',f],check=True); subprocess.run(['kicad-cli','pcb','export','pos','--format','csv','--units','mm','-o',G+'/posiciones.csv',f],check=True)
