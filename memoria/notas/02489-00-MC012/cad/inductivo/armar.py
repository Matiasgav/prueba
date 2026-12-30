"""Elige el mejor ruteo de placa/rutas_*.json y le agrega bobinas y borde: placa/rutas.json."""
import json,glob,os; from dos_bobinas import B; import rutear as R
d=min((json.load(open(f)) for f in glob.glob('placa/rutas_*.json') or ['placa/rutas.json']),key=lambda d:(d['mal'],len(d['agujeros']))); print('sin unir',d['mal'],'agujeros',len(d['agujeros']))
v={}; [v.setdefault(tuple(round(k,3) for k in p),r) for r,p in d['agujeros']]; d['agujeros']=[(r,p) for p,r in v.items()]
d['bobinas']={str(i):dict(capas={str(c):p for c,p in B[i][0].items()},agujeros=B[i][1]) for i in B}; d['borde']=list(R.BORDE.simplify(.002).exterior.coords); json.dump(d,open('placa/rutas.json','w')); [os.remove(f) for f in glob.glob('placa/rutas_*.json')]
