"""El brazo sale de golpe (sin cuña abajo) y pega en el tornillo de regulación: energía del resorte, fuerza y aplaste del taco de poliuretano (neo-Hooke, apretado en la cara del tornillo)."""
import json,os,sys,math,numpy as np,perfil as F
D=os.path.dirname(os.path.abspath(__file__)); M=json.load(open(D+'/../cad/masas.json')); J=M['J']; par=lambda t:50+45*(F.giro(10)-t)      # N mm, resorte: 50 con la salida de 10 mm, 45 N mm/rad
A=math.pi*.8**2; T=1.2; ZS=6.35; R={}
for a,b in((0,10),(3,10),(0,5),(5,10)):
    ta,tb=F.giro(a),F.giro(b); g=np.linspace(ta,tb,200); E=np.trapezoid([par(x) for x in g],g); o=[]
    for Em in(60,100,150):
        S=1.6/4/T; G=Em/3*(1+2*S*S); x=np.linspace(0,.95*T,4000); l=1-x/T; f=G*A*(1/l**2-l); W=np.cumsum(f)*(x[1]-x[0]); i=np.searchsorted(W,E); o.append((Em,round(float(f[min(i,3999)])),round(float(x[min(i,3999)]),2)))
    R[f'{a}-{b}']=dict(mJ=float(E),taco=o); print(f'de {a} a {b} mm: {E:.0f} mJ; velocidad de la punta {math.sqrt(2*E*1e-3/(J*1e-9))*F.RC*1e-3:.1f} m/s; (E MPa, fuerza N, aplaste mm)',o)
json.dump(R,open(D+'/tope.json','w'),indent=0)
