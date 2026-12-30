"""Contorno de la placa, tomado de conjunto.pcb(): escribe placa/borde.json con rectas y arcos (inicio, medio, fin) y los agujeros de los tornillos."""
import sys,os,json; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+'/..'); import conjunto as K
w=K.pcb().faces('<Y').vals()[0]; q=lambda p:(round(p.x,5),round(p.z,5)); es=w.outerWire().Edges(); r=[]
for e in es: r.append([e.geomType(),q(e.startPoint()),q(e.positionAt(.5)),q(e.endPoint())])
o=[r.pop(0)]                  # en orden
d=lambda a,b:abs(a[0]-b[0])+abs(a[1]-b[1])
while r:
    i=min(range(len(r)),key=lambda i:min(d(o[-1][3],r[i][1]),d(o[-1][3],r[i][3]))); e=r.pop(i); o.append(e if d(o[-1][3],e[1])<=d(o[-1][3],e[3]) else [e[0],e[3],e[2],e[1]]); assert d(o[-2][3],o[-1][1])<1e-3
json.dump(dict(borde=o,tornillos=K.TOR),open(D+'/placa/borde.json','w')); print(len(o),'tramos, cerrado',d(o[-1][3],o[0][1])<1e-3)
