"""Sin rutas todavía (placa/rutas_*.json), arma la placa solo con bobinas y componentes. Con rutas, elige el mejor ruteo de placa/rutas_*.json y le agrega bobinas y borde: placa/rutas.json."""
import json,glob,os; from dos_bobinas import B; from placa_datos import P
from dos_bobinas import pol,SAL,RV
fs=glob.glob('placa/rutas_*.json')
if fs: d=min((json.load(open(f)) for f in fs),key=lambda d:(d['mal'],len(d['agujeros'])))
else:
    q=lambda k,s:pol(RV+k,s); d=dict(mal='sin rutear',pistas=[],agujeros=[],fijas=[],fin={i:(pol(RV,s),q(.33,s),s,q(.30,s)) for i,s in SAL.items()})
print(d['mal'],'agujeros',len(d['agujeros']))
v={}; [v.setdefault(tuple(round(k,3) for k in p),r) for r,p in d['agujeros']]; d['agujeros']=[(r,p) for p,r in v.items()]
capas=lambda r,p:{c for q,c,t in d['pistas'] if q==r for u in t if abs(u[0]-p[0])+abs(u[1]-p[1])<1e-3}|({5} if r=='GND' else {2} if r=='VM' else set())|{l for q,l,w,t in d['fijas'] if q==r and min(abs(k[0]-p[0])+abs(k[1]-p[1]) for k in t)<1}
sobra=[(r,p) for r,p in d['agujeros'] if len(capas(r,p))<2 and not any(q[1]-q[3]/2-.1<p[0]<q[1]+q[3]/2+.1 and q[2]-q[4]/2-.1<p[1]<q[2]+q[4]/2+.1 for c in P.values() for q in c[6])]; d['agujeros']=[x for x in d['agujeros'] if x not in sobra]; print('agujeros sin uso sacados',sobra)
d['bobinas']={str(i):dict(capas={str(c):p for c,p in B[i][0].items()},agujeros=B[i][1]) for i in B}; json.dump(d,open('placa/rutas.json','w')); [os.remove(f) for f in glob.glob('placa/rutas_*.json')]
