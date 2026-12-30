"""Palpador macizo: brazo de PEEK de una pieza. La lengüeta de abajo es el filtro, el tope es un perno que sube y baja con un tornillo cautivo, de 0 a 10 mm, el sensor va embutido en resina. Mismos ejes que palpador.py.
Uso: macizo.py [verificar i k | piezas]"""
import sys,os,math,itertools,numpy as np,cadquery as cq
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../calculo'); import perfil as F
F.R=1.5; F.CT=(-16.6,-8.3); F.RC=math.hypot(*F.CT); F.AC=math.atan2(-F.CT[1],-F.CT[0]); F.TR=F.giro(0)-math.radians(.9); F.TB=F.giro(11.); F.CS=(F.CT[0],F.CT[1]-F.R+F.ASOMA+F.RS)      # bolita de R 1,5; el patín no cambia
import palpador as P,flexible as FX
from shapely.geometry import Polygon,Point,box,LineString; from shapely.ops import unary_union
caja,cy,cz,pris=P.caja,P.cy,P.cz,P.pris
DP=3.; RH=3.2; P.RH=RH; O,AT=P.contorno(); P.O,P.AT=O,AT; P.ZI=-F.RS+1.2; AN=5.2; YS=AN+.12; XB=F.CT[0]; ZF=F.CS[1]-F.RS; YB=-2.6
P.ZF_=ZF+4.9; Z_=P.ZF_; P.EJF=[(P.FX0-.01,Z_+P.TF/2)]+[(P.FX1-P.RG*math.sin(math.radians(45))+P.RG*math.sin(a),Z_+P.TF/2+P.RG-P.RG*math.cos(a)) for a in np.radians(np.linspace(0,45,8))]
DT=3.; XT=float(os.environ.get('XT','-8.2')); YT=-2.65; YL=-.1; DS=2.; FYN=1.65     # tope: diámetro del perno; eje del tornillo M2 (x, y); hasta dónde llega el alojamiento; eje del circuito flexible en el brazo
ZB_=float(os.environ.get('ZB_','-.6')); pol=lambda r,a:(r*math.cos(a),r*math.sin(a))
def _off(d,z,ua): q=F.rot((XT,z),-F.giro(d)); return -(q[0]*math.sin(ua)-q[1]*math.cos(ua))      # distancia del perno a la cara de apoyo, que es radial (ángulo ua en el brazo)
def _raiz(f,a,b):
    fa=f(a)
    for _ in range(60):
        c=(a+b)/2
        if (f(c)>0)==(fa>0): a=c
        else: b=c
    return (a+b)/2
UA=_raiz(lambda u:_off(10.,ZB_,u)-DT/2,math.pi-1.2,math.pi+.6)      # cara de apoyo: con la salida en 10 el perno queda en ZB_
ZP=lambda d:_raiz(lambda z:_off(d,z,UA)-DT/2,-3.,9.)      # altura del perno para que la salida máxima sea d
def corredera():               # todo lo que recorre el perno visto desde el brazo, con cualquier regulación
    P_=[]
    for d in np.linspace(0,10,11): L=[F.rot((XT,ZP(d)),-t) for t in np.linspace(F.TR,F.giro(d),9)]; P_.append(LineString(L).buffer(DT/2+.05))
    U=unary_union(P_).convex_hull; u=np.array(pol(1,UA)); n=np.array([u[1],-u[0]]); n=n if n[1]<0 else -n; k=40*u; return U.intersection(Polygon([(0,0),tuple(k),tuple(k+40*n),tuple(40*n)]))
def ventana(): return unary_union([LineString([F.rot((XT,-3.6),-t),F.rot((XT,12.),-t)]).buffer(DS/2+.12) for t in np.linspace(F.TR,F.giro(10.),24)]+[LineString([F.rot((XT,-6.),-F.TR),F.rot((XT,0),-F.TR)]).buffer(DS/2+.12)])      # paso del tornillo; abajo entra el destornillador con el brazo apretado hacia adentro
def tornillo(): return cz(XT,YT,DS/2,-3.15,P.Z1-.05).union(cq.Workplane('XY',origin=(XT,YT,P.Z1-.05)).circle(1.9).workplane(offset=-.9).circle(1.).loft()).cut(caja(XT-2,XT+2,YT-.25,YT+.25,-4,-2.35))      # M2 de cabeza fresada, puesto desde arriba; ranura en la punta
def corredor(d): return cy(XT,ZP(d),DT/2,-6.9,YL-.15).cut(cz(XT,YT,DS/2,-9,12))      # perno roscado: es la tuerca
LEN,EL,RAN=3.2,2.7,.8                    # lengüeta: voladizo desde la punta, espesor, ranura
DB=3.; W2=2.2      # bolita; medio ancho de la lengüeta en la punta: en planta es un trapecio, liviano adelante y ancho en la raíz
def lengueta():                # ranura en L: separa la lengüeta del cuerpo; se fresa de los dos costados
    s=lambda x:ZF+EL+max(0,(x-XB))*math.tan(abs(PEN)); x0,x1=XB-1.9,XB+LEN
    r=LineString([(x0-RAN/2,ZF-3),(x0-RAN/2,s(x0)+RAN/2),(XB+.3,s(XB+.3)+RAN/2),(x1-RAN/2,s(x1-RAN/2)+RAN/2)]).buffer(RAN/2-.001,join_style=1); return r
PEN=AT
PX0=XB-1.6; YC0,YC1=-.75,2.4; ZC=ZF+6.0      # bolsillo del sensor: a lo largo, ancho y fondo
def alto(): r=[(-23.2,8.9),(-7.2,8.9),(-4.4,6.),(-1.,3.),(-12.,0.)]; return Polygon(F.rot(r,-F.TR))      # lomo del brazo, bajo el techo con el brazo retraído
def cuerpo():
    base=unary_union([O,Polygon(alto()).intersection(Point(0,0).buffer(F.RMAX,64))]).buffer(.01).buffer(-.01); b=pris(Polygon(base.exterior),-AN,AN)
    b=b.intersect(cy(0,0,F.RMAX+.01,-AN,AN).faces('<Y or >Y').chamfer(.9).union(caja(-15,6,-AN,AN,-30,30)))
    # horquilla para el rollo y canales de sus patas
    b=b.cut(cy(0,0,3.35,-4.4,4.4)).cut(pris(box(-6.8,-20,6,20).intersection(P.inc_(0.)),YL,4.4)).cut(pris(box(0,-20,6,20).intersection(P.inc_(0.)),-4.4,YL))
    b=b.union(pris(Polygon(F.rot([(-15.5,7.),(-15.,8.9),(-13.,9.5),(-6.,9.5),(-3.7,6.),(-2.4,3.2),(-6.,1.)],-F.TR)).difference(Point(0,0).buffer(3.35)).intersection(box(-14.6,-20,0,20)),-AN+.3,YL))      # del lado del tornillo no pasa el cable: macizo hasta el techo y hasta el rollo
    b=b.union(cy(0,0,RH,-AN,-4.4)).union(cy(0,0,RH,4.4,AN)).cut(cy(0,0,DP/2+.02,-9,9))
    pb=unary_union([LineString([F.rot(P.resorte(t)[k],-t) for k in(1,)]+[(0,0)]).buffer(.62) for t in np.linspace(F.TR,F.giro(11.),12)]).convex_hull; b=b.cut(pris(pb,3.25,4.4))
    A,B,ta,_=P.resorte(0.); b=b.cut(pris(LineString([A,(2.5*math.cos(ta),2.5*math.sin(ta))]).buffer(.47),-4.4,-3.2))      # canal de la pata de abajo
    # alojamiento del perno de tope y paso del tornillo, en el lomo izquierdo
    b=b.cut(pris(corredera(),-9,YL)).cut(pris(ventana(),YT-DS/2-.12,YT+DS/2+.12))
    # canal del circuito flexible (al medio) y bolsillo del sensor; la bolita entra por arriba
    b=b.cut(caja(-12.3,6,FYN-1.75,FYN+1.75,Z_,40)).cut(caja(PX0,-12.,YC0,YC1,ZC,30))
    for x,z in TRABAS: b=b.cut(cy(x,ZC+z,.6,YC1-.1,9))
    # ranura, planta en trapecio y rampa: que un resalto venido de adelante no enganche la raíz
    L=lengueta(); b=b.cut(pris(L,-9,9)); x0=XB-1.9-RAN; pl=cq.Workplane('XY',origin=(0,0,-20)).polyline([(x0,YB+W2),(XB+1.2,YB+W2),(XB+LEN-RAN/2,5.3),(x0,5.3)]).close().extrude(20).intersect(pris(Polygon([(x0,-20),(XB+LEN,-20),(XB+LEN-.3,ZF+EL+LEN*math.tan(abs(PEN))+.2),(XB,ZF+EL+.4),(x0,ZF+EL+.4)]),-9,9)); b=b.cut(pl).cut(pris(Polygon([(XB+.8,ZF-2),(XB+.8,ZF+2.3),(XB+3.7,ZF+1.05),(XB+3.7,ZF-2)]),YB+W2,9)).cut(cz(XB,YB,.95,-20,0)).cut(cz(XB,YB,DB/2,F.CT[1],ZF+EL+1)).cut(cz(XB,YB,DB/2+.1,ZF+EL+.5,30)).cut(cq.Workplane('XY',origin=(XB,YB,F.CT[1])).sphere(DB/2))
    s=sorted(b.solids().vals(),key=lambda v:-v.Volume()); cuerpo.sueltos=[round(v.Volume(),2) for v in s[1:]]; return cq.Workplane(obj=s[0])
P.inc_=lambda _:Polygon([P.ej(-40,P.ZI),P.ej(60,P.ZI),P.ej(60,60),P.ej(-40,60)])      # arriba del piso inclinado
TRABAS=((-16.4,1.6),(-13.3,3.6))      # agujeros cruzados que la resina llena: la traban en el bolsillo
def bolita(): return cq.Workplane('XY',origin=(XB,YB,F.CT[1])).sphere(DB/2)
def placa(): return caja(PX0+.1,-12.15,YC1-1.05,YC1-.5,ZC+.05,ZC+5.5)
def chip(): y=YC1-1.05; b=YC1-.5; return caja(PX0+.35,PX0+5.35,y-1.8,y,ZC+.3,ZC+5.3).union(caja(PX0+1.,PX0+2.5,b,b+.4,ZC+1.,ZC+2.5)).union(caja(PX0+3.3,PX0+4.3,b,b+.4,ZC+1.,ZC+1.5)).union(caja(PX0+3.3,PX0+4.3,b,b+.4,ZC+2.2,ZC+2.7))      # conversor y capacitores, en la otra cara
def resina():                  # llena el bolsillo; la traban dos agujeros cruzados
    return caja(PX0,-12.,YC0,YC1,ZC,30).intersect(pris(Polygon(unary_union([O,alto()]).buffer(-.3).exterior),-AN,AN)).union(cy(TRABAS[0][0],ZC+TRABAS[0][1],.6,YC1-.05,AN)).union(cy(TRABAS[1][0],ZC+TRABAS[1][1],.6,YC1-.05,AN)).union(cz(XB,YB,DB/2+.1,ZF+9.,30).intersect(pris(Polygon(unary_union([O,alto()]).buffer(-.3).exterior),-AN,AN))).cut(placa()).cut(chip())      # y tapa el agujero por donde entró la bolita
def chasis():
    h=caja(P.X0+P.PF,P.X1-P.PT_,-YS,YS,P.Z0-1,P.ZT).edges('|Z').fillet(1.5); c=caja(P.X0,P.X1,-7,7,P.Z0,P.Z1).cut(h).cut(cy(0,0,DP/2,-6.05,9)).cut(cy(0,0,.6,-9,9)).cut(caja(P.X0-1,P.X0+P.PF+1,P.FYC-2.3,P.FYC+2.3,P.ZT-1.8,P.ZT))
    c=c.cut(cz(XT,YT,DS/2+.05,0,20)).cut(cq.Workplane('XY',origin=(XT,YT,P.Z1)).circle(1.95).workplane(offset=-.9).circle(1.05).loft())
    c=c.cut(pris(LineString([(XT,ZP(10.)),(XT,ZP(0.))]).buffer(DT/2+.03),-9,-5))      # guía: no deja girar al perno y le pone fin a la carrera en 0 y en 10
    return c
def flex(t):
    a=F.rot([(-12.2,Z_+P.TF/2)]+P.EJF[1:-1],t); L=FX.lazo(t); zt=P.ZT-P.TF/2-.02; w=P.tira([tuple(p) for p in a]+[tuple(p) for p in L]+[(-14.,zt)],FYN-1.5,FYN+1.5); y=P.FYC; return w.union(cq.Workplane('XY',origin=(0,0,zt-P.TF/2)).polyline([(-13.9,FYN-1.5),(-14.2,FYN-1.5),(-18.5,y-1.5),(P.X0-.45,y-1.5),(P.X0-.45,y+1.5),(-18.5,y+1.5),(-14.2,FYN+1.5),(-13.9,FYN+1.5)]).close().extrude(P.TF))      # en el techo se corre de costado hasta la salida de siempre
COL=dict(chasis=(.60,.65,.72),brazo=(.93,.80,.52),bolita=(.85,.08,.12),resina=(.25,.27,.32),placa=(.05,.5,.22),sensor=(.1,.1,.12),perno=(.75,.77,.8),tope=(.15,.35,.8),tornillo=(.10,.62,.62),resorte=(.55,.1,.5),flexible=(.95,.62,.10))
def partes(t,tope=10.,tubo=True):
    g=lambda w:w.rotate((0,0,0),(0,1,0),-math.degrees(t)); return dict(chasis=chasis(),brazo=g(cuerpo()),bolita=g(bolita()),resina=g(resina()),placa=g(placa()),sensor=g(chip()),perno=cy(0,0,DP/2,-6.,6.),tope=corredor(tope),tornillo=tornillo(),resorte=P.resorte3d(t,tubo)[0],flexible=flex(t))
RHO=dict(brazo=1.3e-3,bolita=3.2e-3,resina=1.3e-3,placa=1.85e-3,sensor=2.6e-3)
def masas():
    J=m=0; d={}
    for n,w in dict(brazo=cuerpo(),bolita=bolita(),resina=resina(),placa=placa(),sensor=chip()).items():
        for v in w.solids().vals(): c=v.Center(); k=v.Volume()*RHO[n]; J+=cq.Shape.matrixOfInertia(v)[1][1]*RHO[n]+k*(c.x**2+c.z**2); d[n]=d.get(n,0)+k
    return dict(piezas_g=d,gira_g=sum(d.values()),J=J,Meq_g=J/F.RC**2)
if __name__=='__main__':
    if sys.argv[1]=='verificar':
        i,k=int(sys.argv[2]),int(sys.argv[3])
        if i==0: print('sueltos',(cuerpo(),cuerpo.sueltos)[1],masas()); print('perno de tope a z',{d:round(ZP(d),2) for d in(0,2,3,5,10)},'vueltas de 0 a 10: %.1f'%((ZP(0)-ZP(10))/.4))
        L=[(d,t) for d in(0.,1.,2.,3.,5.,7.,10.) for t in np.linspace(F.TR,F.giro(d),2 if d<3 else 3 if d<7 else 5)][i::k]      # todas las regulaciones, del brazo retraído al tope
        for d,t in L:
            X=P.choques({'palp_'+n:(w,0) for n,w in partes(t,d).items()}); print('tope %g, %.1f°'%(d,math.degrees(t)),X or 'sin choques',flush=True)
    else:
        D=P.D+'/step/macizo'; os.makedirs(D,exist_ok=True)
        for n,w in dict(brazo=cuerpo(),chasis=chasis(),resina=resina(),placa=placa(),tornillo=tornillo(),tope=corredor(5.)).items(): cq.exporters.export(w,f'{D}/{n}.step')
        for d in(3.,10.):
            a=cq.Assembly(name=f'palpador_macizo_{d:g}mm')
            for n,w in partes(F.giro(d),d,'aros').items(): a.add(w,name=n,color=cq.Color(*COL[n]))
            a.export(f'{D}/conjunto_{d:g}mm.step')
