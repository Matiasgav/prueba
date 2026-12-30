"""Paso del circuito flexible y del micrófono entre los dos módulos, en los ejes del conjunto de la MC012. Lee el modelo de la MC012, no lo modifica.
Uso: MC012=<carpeta 02489-00-MC012/cad> python3 conexion.py   -> choques y paredes que quedan"""
import os,sys,math,itertools,numpy as np,cadquery as cq,palpador as P,perfil as F
from shapely.geometry import LineString,Polygon
DB=os.environ.get('MC012',P.D+'/../../02489-00-MC012/cad'); caja=P.caja
XM=22.5; XC=22.0; TF=P.TF; Y0,Y1=P.FYC-P.FAN/2,P.FYC+P.FAN/2; ZR=P.ZT-TF/2-.02+F.ZP      # cara entre módulos; plano del tramo vertical; ancho; altura del tramo del techo
MIC=(3.5,2.65,.98); ZM=.2          # TDK T5838: ancho (y), alto (z), espesor (x); puerto de 0,375 abajo del chip, hacia el palpador
ZA,ZB=6.5,9.5                  # franja del ramal a la placa
def arco(c,r,a,b,n=9): return [(c[0]+r*math.cos(t),c[1]+r*math.sin(t)) for t in np.radians(np.linspace(a,b,n))]
def flexible():
    r=.6; v=LineString([(XM+.47,ZR)]+arco((XC+r,ZR-r),r,90,180)+[(XC,ZM)]).buffer(TF/2,cap_style=2)      # techo -> baja por el plano XC hasta el micrófono
    a=cq.Workplane('XZ',origin=(0,Y1,0)).polyline(list(v.exterior.coords)[:-1]).close().extrude(Y1-Y0)
    r=.75; h=LineString([(XC,Y1-.1)]+arco((XC-r,5.1),r,0,90)+[(20.6,5.5+TF/2+.01),(16.6,5.5+TF/2+.01)]).buffer(TF/2,cap_style=2)      # ramal: hacia el lado del robot y sobre la placa
    return a.union(cq.Workplane('XY',origin=(0,0,ZA)).polyline(list(h.exterior.coords)[:-1]).close().extrude(ZB-ZA)).union(caja(XC-TF/2,XC+TF/2,P.FYC-MIC[0]/2,P.FYC+MIC[0]/2,ZM,ZM+MIC[1]))
def micro(): x=XC-TF/2; return caja(x-MIC[2],x,P.FYC-MIC[0]/2,P.FYC+MIC[0]/2,ZM,ZM+MIC[1])
def refuerzo(): return caja(XC+TF/2,XC+TF/2+.15,P.FYC-MIC[0]/2,P.FYC+MIC[0]/2,ZM,ZM+MIC[1]).cut(cq.Workplane('YZ',origin=(XC-1,P.FYC,ZM+MIC[1]/2)).circle(.4).extrude(3))
def bolsillo():                # lo que hay que fresar en la pared delantera del balancín, desde el frente y desde el lado del robot
    j=.2; b=caja(XC-.4,XM+1,Y0-j,Y1+j,ZM+MIC[1],ZR+.2).union(caja(XC-TF/2-MIC[2]-.14,XM+1,P.FYC-MIC[0]/2-j,P.FYC+MIC[0]/2+j,ZM-j,ZM+MIC[1]+j))
    b=b.union(caja(XC-.4,XM+1,Y1,9,ZA-j,ZB+j)).union(caja(16.4,XM+1,5.45,9,ZA+.05,ZB+j))
    return b.union(caja(XC-.4,XM+1,P.FYC-.75,P.FYC+.75,-5,ZM))      # boca del micrófono, abierta hacia la cuña
def balancin(q=33.367,d=10):
    sys.path.insert(0,DB); import conjunto as K; return K.conjunto(q,d)
if __name__=='__main__':
    V=lambda a,b:sum(z.Volume() for u in a.solids().vals() for w in b.solids().vals() for z in u.intersect(w).Solids())
    mio=dict(flexible=flexible(),microfono=micro(),refuerzo=refuerzo()); pal={k:w.translate((F.XP,0,F.ZP)) for k,(w,_) in P.partes(F.TR,True).items() if k in('palp_chasis','palp_brazo')}
    K=balancin(); ch=K['chasis'][0]; cb=ch.cut(bolsillo()); print('chasis del balancín: se sacan %.0f mm3 de %.0f; queda en'%(ch.val().Volume()-cb.val().Volume(),ch.val().Volume()),len(cb.solids().vals()),'sólido')
    for n,w in mio.items():
        X={k:round(v,3) for k,s in {**{k:s for k,(s,_) in K.items() if k not in('chasis','cuna')},'chasis_con_bolsillo':cb,**pal}.items() if (v:=V(w,s))>1e-3}; print(n,X or 'sin choques')
    b=bolsillo().intersect(ch)
    for n in('tornillos','placa_sensor','eje','resorte'): print('bolsillo a',n,'%.2f mm'%b.val().distance(K[n][0].val()) if len(K[n][0].vals())==1 else '%.2f mm'%min(b.val().distance(v) for v in K[n][0].vals()))
    print('pared que queda hacia la bola: %.2f mm'%(XC-TF/2-MIC[2]-.14-19.1)); sys.path.insert(0,DB+'/inductivo')
    from placa_datos import P as COMP; print('componentes de la placa actual en la franja del ramal:',{n:(c[1],c[2]) for n,c in COMP.items() if c[1]+c[3]>16.4 and c[2]+c[4]>ZA-.1})
