"""Control de lugar en la placa: separación mínima entre componentes (con sus pads), al borde y a los tornillos, y cuánto queda libre en cada cara. Escribe placa/espacio.json."""
import json,os; from shapely.geometry import Polygon,Point,box; from shapely.ops import unary_union
D=os.path.dirname(os.path.abspath(__file__)); from placa_datos import P; J=json.load(open(D+'/placa/borde.json'))
import math; from tramo import tramo
B=Polygon([q for e in J['borde'] for q in tramo(*e)[:-1]]).buffer(0); T=[Point(q).buffer(1.2) for q in J['tornillos']]
def forma(v): return box(min([v[1]-v[3]]+[p[1]-p[3]/2 for p in v[6]]),min([v[2]-v[4]]+[p[2]-p[4]/2 for p in v[6]]),max([v[1]+v[3]]+[p[1]+p[3]/2 for p in v[6]]),max([v[2]+v[4]]+[p[2]+p[4]/2 for p in v[6]]))
BOB=Point(0,0).buffer(6.75,64).intersection(Polygon([(0,0),(12,-.2),(12,12),(-9,12),(-9,9*math.tan(math.radians(37)))])); r={}; G={n:(forma(v),v[7]) for n,v in P.items()}
print('placa: %.1f x %.1f mm, %.0f mm2'%(B.bounds[2]-B.bounds[0],B.bounds[3]-B.bounds[1],B.area)); r['placa']=[round(B.bounds[2]-B.bounds[0],1),round(B.bounds[3]-B.bounds[1],1),round(B.area)]
S=sorted((a[0].distance(b[0]),n,m) for n,a in G.items() for m,b in G.items() if n<m and a[1]==b[1] and not(n[0]==m[0]=='F')); print('separaciones menores:',[(round(d,2),n,m) for d,n,m in S[:8]])
print('fuera del borde a menos de 0,2:',[n for n,(g,_) in G.items() if not B.buffer(-.199).contains(g)],'| sobre tornillos:',[n for n,(g,_) in G.items() if any(g.intersects(t) for t in T)],'| sobre bobinas:',[n for n,(g,_) in G.items() if g.intersects(BOB)])
fu=[c for c in B.difference(unary_union([BOB,Point(0,0).buffer(2.3)]+T)).geoms] if B.difference(unary_union([BOB]+T)).geom_type!='Polygon' else [B.difference(unary_union([BOB,Point(0,0).buffer(2.3)]+T))]
for l,n,u in((6,'afuera',unary_union(fu)),(1,'adentro',box(20.6,2.9,27.35,12.2).intersection(B).difference(unary_union([Point(J['tornillos'][0]).buffer(1.5)])))):
    o=unary_union([g for g,c in G.values() if c==l]).intersection(u).area; print('%s: útil %.0f mm2, ocupado %.0f (%.0f %%)'%(n,u.area,o,100*o/u.area)); r[n]=[round(u.area),round(o),round(100*o/u.area)]
json.dump(r,open(D+'/placa/espacio.json','w'))
