"""Palpador macizo: brazo de PEEK de una pieza. La lengüeta de abajo es el filtro, un segundo perno igual al de giro es el tope, el sensor va embutido en resina. Mismos ejes que palpador.py.
Uso: macizo.py [verificar i k | piezas]"""
import sys,os,math,itertools,numpy as np,cadquery as cq
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../calculo'); import perfil as F
F.R=1.5; F.CT=(-16.6,-8.3); F.RC=math.hypot(*F.CT); F.AC=math.atan2(-F.CT[1],-F.CT[0]); F.TR=F.giro(0)-math.radians(.9); F.TB=F.giro(11.); F.CS=(F.CT[0],F.CT[1]-F.R+F.ASOMA+F.RS)      # bolita de R 1,5; el patín no cambia
import palpador as P,flexible as FX
from shapely.geometry import Polygon,Point,box,LineString; from shapely.ops import unary_union
caja,cy,cz,pris=P.caja,P.cy,P.cz,P.pris
DP=3.; RH=3.2; P.RH=RH; O,AT=P.contorno(); P.O,P.AT=O,AT; P.ZI=-F.RS+1.2; AN=5.2; YS=AN+.12; XB=F.CT[0]; ZF=F.CS[1]-F.RS; YB=-2.6
P.ZF_=ZF+4.9; Z_=P.ZF_; P.EJF=[(P.FX0-.01,Z_+P.TF/2)]+[(P.FX1-P.RG*math.sin(math.radians(45))+P.RG*math.sin(a),Z_+P.TF/2+P.RG-P.RG*math.cos(a)) for a in np.radians(np.linspace(0,45,8))]
RT_=9.6; DT=2.5; PHI=math.pi+.33       # tope: radio, perno; ángulo del extremo de abajo de la corredera, en el brazo
pol=lambda r,a:(r*math.cos(a),r*math.sin(a))
TH=lambda d:PHI-(F.giro(10.)-F.TR)-math.radians(1.)+F.giro(d)      # ángulo del agujero del chasis para que la salida máxima sea d
UP=TH(10.)-F.giro(10.)                   # ángulo del extremo de arriba de la corredera, en el brazo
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
    b=b.cut(cy(0,0,3.35,-4.4,4.4)).cut(pris(box(-6.8,-20,6,20).intersection(P.inc_(0.)),-4.4,4.4))
    b=b.union(cy(0,0,RH,-AN,-4.4)).union(cy(0,0,RH,4.4,AN)).cut(cy(0,0,DP/2+.02,-9,9))
    pb=unary_union([LineString([F.rot(P.resorte(t)[k],-t) for k in(1,)]+[(0,0)]).buffer(.62) for t in np.linspace(F.TR,F.giro(11.),12)]).convex_hull; b=b.cut(pris(pb,3.25,4.4))
    A,B,ta,_=P.resorte(0.); b=b.cut(pris(LineString([A,(2.5*math.cos(ta),2.5*math.sin(ta))]).buffer(.47),-4.4,-3.2))      # canal de la pata de abajo
    # corredera del tope, en los dos lomos
    c=LineString([pol(RT_,a) for a in np.linspace(UP,PHI,14)]).buffer(DT/2+.05); b=b.cut(pris(Polygon(c.exterior),-9,9))
    # canal del circuito flexible (al medio) y bolsillo del sensor; la bolita entra por arriba
    b=b.cut(caja(-12.3,6,P.FYC-1.75,P.FYC+1.75,Z_,40)).cut(caja(PX0,-12.,YC0,YC1,ZC,30))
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
    for d in(5.,10.): c=c.cut(cy(*pol(RT_,TH(d)),DT/2,-6.05,9)).cut(cy(*pol(RT_,TH(d)),.6,-9,9))      # agujero chico del otro lado, para empujar el perno
    return c
def flex(t):
    a=F.rot([(-12.2,Z_+P.TF/2)]+P.EJF[1:-1],t); L=FX.lazo(t); return P.tira([tuple(p) for p in a]+[tuple(p) for p in L]+[(P.X0-.45,P.ZT-P.TF/2-.02)])
COL=dict(chasis=(.60,.65,.72),brazo=(.93,.80,.52),bolita=(.85,.08,.12),resina=(.25,.27,.32),placa=(.05,.5,.22),sensor=(.1,.1,.12),perno=(.75,.77,.8),tope=(.15,.35,.8),resorte=(.55,.1,.5),flexible=(.95,.62,.10))
def partes(t,tope=10.,tubo=True):
    g=lambda w:w.rotate((0,0,0),(0,1,0),-math.degrees(t)); return dict(chasis=chasis(),brazo=g(cuerpo()),bolita=g(bolita()),resina=g(resina()),placa=g(placa()),sensor=g(chip()),perno=cy(0,0,DP/2,-6.,6.),tope=cy(*pol(RT_,TH(tope)),DT/2,-6.,6.),resorte=P.resorte3d(t,tubo)[0],flexible=flex(t))
RHO=dict(brazo=1.3e-3,bolita=3.2e-3,resina=1.3e-3,placa=1.85e-3,sensor=2.6e-3)
def masas():
    J=m=0; d={}
    for n,w in dict(brazo=cuerpo(),bolita=bolita(),resina=resina(),placa=placa(),sensor=chip()).items():
        for v in w.solids().vals(): c=v.Center(); k=v.Volume()*RHO[n]; J+=cq.Shape.matrixOfInertia(v)[1][1]*RHO[n]+k*(c.x**2+c.z**2); d[n]=d.get(n,0)+k
    return dict(piezas_g=d,gira_g=sum(d.values()),J=J,Meq_g=J/F.RC**2)
if __name__=='__main__':
    if sys.argv[1]=='verificar':
        i,k=int(sys.argv[2]),int(sys.argv[3])
        if i==0: print('sueltos',(cuerpo(),cuerpo.sueltos)[1],masas()); print('tope 10 en',pol(RT_,TH(10)),'tope 5 en',pol(RT_,TH(5)))
        for t in np.linspace(F.TR,F.giro(10.),16)[i::k]:
            X=P.choques({'palp_'+n:(w,0) for n,w in partes(t,10. if t>F.giro(5.) else 5.).items()}); print('%.1f°'%math.degrees(t),X or 'sin choques',flush=True)
    else:
        D=P.D+'/step/macizo'; os.makedirs(D,exist_ok=True)
        for n,w in dict(brazo=cuerpo(),chasis=chasis(),resina=resina(),placa=placa()).items(): cq.exporters.export(w,f'{D}/{n}.step')
        for d in(5.,10.):
            a=cq.Assembly(name=f'palpador_macizo_{d:g}mm')
            for n,w in partes(F.giro(d),d,'aros').items(): a.add(w,name=n,color=cq.Color(*COL[n]))
            a.export(f'{D}/conjunto_{d:g}mm.step')
