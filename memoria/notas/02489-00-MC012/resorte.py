"""Resorte de retorno: tracción, comercial, inoxidable 302/304, 0,3 x 3 x 10 mm con dos ganchos (alternativa en los mismos pernos: Lee EI 010B 01). Un ojal en un perno del balancín, el otro en un
perno del chasis. Shigley 8.ª ed.: ec. 10-9 (rigidez), 10-34 (gancho a flexión), 10-39/40 (largo y espiras), 10-41 (tensión inicial), tablas 10-4 y 10-8."""
import json,os,numpy as np
d,DE,L0E=.3,3.,10.; G,E=69.0e3,193e3; D=DE-d; C=D/d; L0=L0E-2*d; PIN=1.            # L0: por dentro de los ojales; pernos de 1 mm
NB=(L0-2*(D-d))/d-1; NA=NB+G/E; K=G*d**4/(8*D**3*NA); SUT=1867/d**.146
ti=231/np.exp(.105*C); dt=6.9*(4-(C-3)/6.5); FI=np.pi*d**3*ti/(8*D); FI_MIN=np.pi*d**3*(ti-dt)/(8*D)
RS,XA,YA=4.75,7.5,12.5; LEE=dict(k=.210,fi=.22,l0=9.53)   # Lee: rigidez y tensión inicial de su tabla (1,2 lb/in; 0,05 lb)
Q0,Q8=np.arcsin(7.7/14),np.radians(-21.8)
def geo(q,Rs=None,xa=None,ya=None):
    Rs,xa,ya=Rs or RS,xa or XA,ya or YA; x,y=Rs*np.cos(q),1.5+Rs*np.sin(q); L=np.hypot(xa-x,ya-y); return x,y,L,((ya-y)*x-(xa-x)*(y-1.5))/L   # palanca respecto del pivote
def fuerza(q,fi=None,**k): return (FI if fi is None else fi)+K*np.maximum(geo(q,**k)[2]+PIN-L0,0)
def par(q,fi=None,**k): return fuerza(q,fi,**k)*geo(q,**k)[3]
def claro(q,**k):   # del eje del resorte a la punta de empuje (radio 1,5) y a la bola (4,3)
    x,y,L,_=geo(q,**k); u=np.array([(k.get('xa') or XA)-x,(k.get('ya') or YA)-y])/L; r=[]
    for cx,cy,R in((5.6*np.cos(q+np.radians(84)),1.5+5.6*np.sin(q+np.radians(84)),1.5),(14*np.cos(q),1.5+14*np.sin(q),4.3)):
        t=np.clip((cx-x)*u[0]+(cy-y)*u[1],0,L); r.append(np.hypot(cx-x-t*u[0],cy-y-t*u[1])-R)
    return r
def tens(F): KA=(4*C*C-C-1)/(4*C*(C-1)); KB=(4*C+2)/(4*C-3); return F*(KA*16*D/(np.pi*d**3)+4/(np.pi*d*d)),KB*8*F*D/(np.pi*d**3)
if __name__=='__main__':
    Q=np.linspace(Q0,Q8,40)
    F0,F8=fuerza(Q0),fuerza(Q8); g,c=tens(F8); cl=np.array([claro(q) for q in Q]).min(0)
    r=dict(k_N_mm=K,F_inicial=FI,F_inicial_min=FI_MIN,espiras=NB,largo_libre=L0,largo_reposo=geo(Q0)[2]+PIN,largo_8=geo(Q8)[2]+PIN,F_reposo=F0,F_8=F8,par_reposo=par(Q0),par_reposo_min=par(Q0,FI_MIN),par_8=par(Q8),gancho_MPa=g,gancho_pct=g/SUT*100,cuerpo_MPa=c,cuerpo_pct=c/SUT*100,Sut=SUT,eje_a_punta=cl[0],eje_a_bola=cl[1])
    lee=lambda q:(LEE['fi']+LEE['k']*(geo(q)[2]+PIN-LEE['l0']))*geo(q)[3]; r.update(lee_par_reposo=lee(Q0),lee_par_8=lee(Q8),lee_estirado_reposo=geo(Q0)[2]+PIN-LEE['l0'],si_10_por_dentro=(FI+K*(geo(Q0)[2]+PIN-10))*geo(Q0)[3])
    r={a:round(float(b),3) for a,b in r.items()}; json.dump(r,open(os.path.dirname(os.path.abspath(__file__))+'/resorte.json','w'),indent=1); print(r)
