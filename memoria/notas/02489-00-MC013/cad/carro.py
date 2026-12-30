"""Variante con carro vertical (concepto): patín en arco con flecha de 5 mm, dos resortes de compresión, dos tornillos cautivos que fijan la bajada máxima, cartucho de PEEK con punta corta y ADXL1004 parado.
Ejes: x a lo largo, z hacia arriba, z=0 cara del chasis. carro.py [verificar|figuras]"""
import sys,os,math,itertools,cadquery as cq
D=os.path.dirname(os.path.abspath(__file__)); C=(0,0,0)
caja=lambda a,b,c,d,e,f:cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e)); cz=lambda x,y,r,z0,z1:cq.Workplane('XY',origin=(x,y,z0)).circle(r).extrude(z1-z0)
R=(14**2+5**2)/10; HC=12.5; ZT=13.2; XE,YE=14.,6.; XT=12.3; OREJA=1.5; LEN=1.     # radio del arco, alto del carro, techo, medias medidas, eje de los tornillos, oreja, lengüeta
EXT0=HC-OREJA-LEN                 # bajada máxima: 10
XS=8.1; ZS=3.3                    # resortes: posición y asiento
def chasis():
    c=caja(-15,15,-7,7,0,14).cut(caja(-14.2,14.2,-6.2,6.2,-1,ZT).edges('|Z').fillet(1.))
    for s in(-1,1): c=c.union(caja(*sorted((s*11.2,s*14.5)),-1.4,1.4,0,LEN)).cut(cz(s*XT,0,.5,ZT-1,15))     # lengüeta que frena el tornillo; agujero para la llave, más chico que el tornillo
    return c
def carro():
    b=caja(-XE,XE,-YE,YE,0,HC).intersect(cq.Workplane('XZ',origin=(0,YE,R)).circle(R).extrude(2*YE)).union(caja(-XE,XE,-YE,YE,5,HC))
    h=caja(-XE+3.9,XE-3.9,-YE+.8,YE-.8,0,HC+1).intersect(cq.Workplane('XZ',origin=(0,YE,R)).circle(R-.9).extrude(2*YE).union(caja(-XE,XE,-YE,YE,6,HC+1))); b=b.cut(h).edges('|Z').fillet(.6)
    for s in(-1,1): b=b.cut(caja(*sorted((s*10.9,s*15)),-1.7,1.7,-1,HC-OREJA)).cut(cz(s*XT,0,.8,0,20)).union(cz(s*XS,0,2.3,1.2,ZS))
    b=b.union(caja(-5.,5.,-4.6,4.6,.3,2.37)).cut(caja(-4.15,4.15,-1.45,1.45,1.4,3)).cut(caja(-3.6,3.6,-1.45,1.45,.85,3)).cut(cz(0,0,1.5,-1,2))      # asiento del cartucho; la punta pasa por un agujero de 3 mm
    for x in(-3,3):
        for y in(-3.4,3.4): b=b.cut(cz(x,y,.8,.95,9))
    return b.intersect(cq.Workplane('XZ',origin=(0,YE,R)).circle(R).extrude(2*YE).union(caja(-XE,XE,-YE,YE,5,HC))).intersect(caja(-XE,XE,-YE,YE,-1,HC))      # nada asoma por debajo del arco
def punta(): e=cq.Workplane('XY',origin=(0,0,1.8)).sphere(2.).intersect(cz(0,0,.75,-1,.4)).union(cz(0,0,.75,.1,1.05)).union(cz(0,0,1.2,1.05,1.4)).union(cz(0,0,.5,1.4,2.4)).union(cz(0,0,.8,2.4,2.55)); return e      # acero; remachada arriba: no se sale ni se afloja
def barra(): return caja(-4.1,4.1,-1.4,1.4,1.4,2.4).cut(cz(0,0,.5,0,4))
def tapa():
    t=caja(-4.1,4.1,-4.4,4.4,2.4,3.3).cut(caja(-3.6,3.6,-1.5,1.5,2,2.46)).cut(cz(0,0,1.,2,2.75)).union(caja(-3.2,3.2,.9,2.1,3.3,9.6)).union(caja(-.5,.5,2.1,4.4,3.3,5.5))
    for x in(-3,3):
        for y in(-3.4,3.4): t=t.cut(cz(x,y,.85,0,9)).cut(cz(x,y,1.55,3.3,9))
    return t
def torn4():
    o=None
    for x in(-3,3):
        for y in(-3.4,3.4): w=cz(x,y,.8,1.,3.3).union(cz(x,y,1.5,3.3,4.3)); o=o.union(w) if o else w
    return o
def placa(): return caja(-3.2,3.2,.1,.9,3.5,9.6)
def sensor(): return caja(-2.5,2.5,-1.7,.1,4.,9.)
def topes(p): return cz(-XT,0,.78,HC-OREJA-p,HC).union(cz(XT,0,.78,HC-OREJA-p,HC))      # prisioneros M1,6; p: lo que asoman por debajo de la oreja
def resortes(e):
    z0,z1=ZS-e,ZT; n=14; o=None
    for s in(-1,1): w=cq.Workplane(obj=cq.Compound.makeCompound([cq.Solid.makeTorus(1.8,.15,cq.Vector(s*XS,0,z0+.2+(z1-z0-.4)*i/(n-1)),cq.Vector(0,0,1)) for i in range(n)])); o=o.add(w) if o else w
    return o
COL=dict(chasis=(.70,.73,.76),carro=(.95,.55,.12),punta=(.85,.1,.15),barra=(.95,.86,.62),tapa=(.55,.6,.7),tornillos=(.2,.2,.22),placa=(.05,.5,.22),sensor=(.1,.1,.12),topes=(.15,.35,.75),resortes=(.55,.1,.5))
def partes(e,p=0.): m=lambda w:w.translate((0,0,-e+.2)); return dict(chasis=chasis(),carro=m(carro()),punta=m(punta()),barra=m(barra()),tapa=m(tapa()),tornillos=m(torn4()),placa=m(placa()),sensor=m(sensor()),topes=m(topes(p)),resortes=resortes(e-.2))
if __name__=='__main__' and sys.argv[1]=='verificar':
    RHO=dict(carro=2.81e-3,punta=7.7e-3,barra=1.3e-3,tapa=4.43e-3,tornillos=7.9e-3,placa=1.85e-3,sensor=2.8e-3,topes=7.9e-3); P=partes(0); vol=lambda w:sum(s.Volume() for s in w.solids().vals()); g={k:round(vol(P[k])*r,3) for k,r in RHO.items()}; print('masas g',g,'carro completo %.2f g; cabezal solo (barra, tapa, tornillos, placa, sensor) %.2f g'%(sum(g.values()),sum(g[k] for k in('barra','tapa','tornillos','placa','sensor'))),'sólidos del carro',len(P['carro'].solids().vals()))
    for e,p in((0,0),(0,5),(5,5),(10,0),(10.2,0)):
        P=partes(e,p); X={}
        for (i,a),(j,b) in itertools.combinations(P.items(),2):
            v=sum(z.Volume() for u in a.solids().vals() for w in b.solids().vals() for z in u.intersect(w).Solids())
            if v>2e-3: X[i+'/'+j]=round(v,3)
        t=min(s.BoundingBox().zmax for s in [P['carro'].val()]); print('asoma',e,'tornillo',p,'arriba del carro %.2f (techo %.1f)'%(t,ZT),'luz tornillo-lengüeta %.2f'%(HC-OREJA-p-e+.2-LEN),X or 'sin choques')
if __name__=='__main__' and sys.argv[1]=='figuras':
    import render as G; FIG=D+'/../figuras/'; med=caja(-30,30,-20,0,-30,30); q=sys.argv[2]
    if q in('a','b','c'):
        e,p={'a':(0,3.),'b':(10,0.),'c':(5,5.)}[q]; P=partes(e,p); o=[(w.cut(med) if n in('chasis','carro','barra','tapa','punta') else w,COL[n],1) for n,w in P.items()]
        if q!='a': o.append((caja(-17,17,0,6,-e-1.8,-e),(.77,.64,.35),1))
        G.render(o,FIG+f'carro_{q}.png',(0,-1,0),(0,0,1.2),13.6,(1500,1220))
    else: G.render([(w,COL[n],1) for n,w in partes(10).items() if n!='resortes'],FIG+'carro_3d.png',(-.8,-1,-.35),(0,0,2),14.5,(1500,1220))
