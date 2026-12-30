"""Elige el mejor ruteo de placa/rutas_*.json y le agrega bobinas y borde: placa/rutas.json."""
import json,glob,os; from dos_bobinas import B; import json
d=min((json.load(open(f)) for f in glob.glob('placa/rutas_*.json') or ['placa/rutas.json']),key=lambda d:(d['mal'],len(d['agujeros']))); print('sin unir',d['mal'],'agujeros',len(d['agujeros']))
v={}; [v.setdefault(tuple(round(k,3) for k in p),r) for r,p in d['agujeros']]; d['agujeros']=[(r,p) for p,r in v.items()]
capas=lambda r,p:{c for q,c,t in d['pistas'] if q==r for u in t if abs(u[0]-p[0])+abs(u[1]-p[1])<1e-3}|({5} if r=='GND' else set())
sobra=[(r,p) for r,p in d['agujeros'] if capas(r,p)=={6}]; d['agujeros']=[x for x in d['agujeros'] if x not in sobra]; print('agujeros sin uso sacados',sobra)
d['bobinas']={str(i):dict(capas={str(c):p for c,p in B[i][0].items()},agujeros=B[i][1]) for i in B}; json.dump(d,open('placa/rutas.json','w')); [os.remove(f) for f in glob.glob('placa/rutas_*.json')]
