"""Modelo dimensional del Ledex 195203-231 (NO es el CAD oficial): medidas exteriores de fuentes/ledex_tubular_push_50_51.pdf, p. 4, en su valor máximo o
nominal. El diámetro trasero del émbolo (5,1) se midió sobre el dibujo; el interior del cuerpo es macizo, sin bobina ni cables. Escribe:
ledex_195203_no_oficial.step (de fábrica, energizado; origen en el eje, sobre la cara de apoyo) y conjunto_reposo.step (montado con el balancín, ejes del balancín)."""
import os,math,cadquery as cq
D=os.path.dirname(os.path.abspath(__file__)); X=lambda x:cq.Workplane('YZ',origin=(x,0,0)); C=cq.Color; EJ=5.3
def partes(largo=19.05,atras=0.):          # atras: cuánto retrocede el émbolo desde la posición energizada
    cu=X(-26.67).circle(6.605).extrude(26.67).union(X(0).circle(4.7625).extrude(6.35).faces('>X').chamfer(.4))
    cu=cu.cut(X(-26.67).circle(2.7).extrude(17.67)).cut(X(-9).circle(.95).extrude(16))
    em=X(-29.44).circle(2.55).extrude(17.44).union(X(-12).circle(2.55).workplane(offset=2.5).circle(1.).loft()).union(X(-9.6).circle(.795).extrude(9.6+largo).faces('>X').chamfer(.3 if largo<19 else .15))
    tu=X(3.5).polygon(6,12.7/math.cos(math.pi/6)).circle(4.7625).extrude(2.3)
    return cu,em.translate((-atras,0,0)),tu
def arma(nombre,ps,at=(0,0,0)):
    a=cq.Assembly(name=nombre)
    for (n,c),p in zip((('cuerpo',C(.55,.6,.65)),('embolo_y_vastago',C(.78,.8,.83)),('tuerca',C(.7,.7,.75))),ps): a.add(p,name=n,color=c,loc=cq.Location(cq.Vector(*at)))
    return a
f=arma('Ledex_195203_no_oficial',partes()); f.export(D+'/ledex_195203_no_oficial.step')
punta=lambda q:5.6*math.cos(math.radians(84+q))-1.5; XB=punta(-21.8)+.5-12.6; ret=punta(-21.8)+.5-punta(33.37)
ps=partes(12.6,ret); m=arma('conjunto_reposo',ps,(XB,0,EJ))
b=cq.importers.importStep(D+'/02489-00-M12202_modificado.step').rotate((0,0,0),(0,1,0),-33.37); m.add(b,name='balancin_02489-00-M12202',color=C(.04,.31,.54))
pin=lambda x,z,r,l:cq.Workplane('XZ',origin=(x,l/2,z)).circle(r).extrude(l); q=math.radians(33.37)
for n,p in (('eje',pin(0,0,.75,12.4)),('perno_fijo',pin(-3.2,-.3,.5,12.4)),('perno_balancin',pin(3.2*math.cos(q),3.2*math.sin(q),.5,8))): m.add(p,name=n,color=C(.7,.7,.75))
m.export(D+'/conjunto_reposo.step')
for n in('ledex_195203_no_oficial','conjunto_reposo'):
    s=cq.importers.importStep(f'{D}/{n}.step'); bb=s.val().BoundingBox() if s.size()==1 else cq.Compound.makeCompound(s.vals()).BoundingBox(); print(n,len(s.solids().vals()),all(v.isValid() for v in s.solids().vals()),[round(v,2) for v in(bb.xmin,bb.xmax,bb.ymin,bb.ymax,bb.zmin,bb.zmax)])
M=[p.translate((XB,0,EJ)) for p in ps]; print('choques',[round(sum(s.Volume() for s in x.intersect(y).solids().vals()),4) for x,y in((M[0],b),(M[1],b),(M[2],b),(M[0],M[1]))],'retroceso',round(ret,2),'vol émbolo g',round(ps[1].val().Volume()*7.85e-3,2))
cq.exporters.export(cq.Workplane(obj=cq.Compound.makeCompound([x.val() for x in M]+[b.val()])),'/tmp/claude-0/s/542269392932/scratchpad/conj.svg',opt=dict(projectionDir=(.35,-1,.3),width=1100,height=500,showHidden=False))
