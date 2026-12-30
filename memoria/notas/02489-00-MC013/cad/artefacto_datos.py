"""Contornos del modelo para la página interactiva: cortes del brazo en y, giro y altura del perno de tope.  artefacto_datos.py salida.json"""
import sys,json,numpy as np,macizo as M,perfil as F
def corte(w,y):
    o=[]
    for f in w.section_(y) if hasattr(w,'section_') else __import__('cadquery').Workplane(obj=w.val().intersect(__import__('cadquery').Workplane('XZ',origin=(0,y,0)).rect(200,200).val() if False else M.caja(-60,60,y,y+.002,-60,60).val())).faces('<Y').vals():
        for q in [f.outerWire()]+f.innerWires():
            P=[]
            for e in __import__('cadquery').Wire.assembleEdges(q.Edges()).Edges() if False else q.Edges():
                n=2 if e.geomType()=='LINE' else 24; p=[e.positionAt(t) for t in np.linspace(0,1,n)]; P.append([(v.x,v.z) for v in p])
            L=P.pop(0)
            while P:
                d=[(min(np.hypot(*(np.subtract(s[0],L[-1]))),np.hypot(*(np.subtract(s[-1],L[-1])))),i) for i,s in enumerate(P)]; k=min(d)[1]; s=P.pop(k); L+= s[1:] if np.hypot(*np.subtract(s[0],L[-1]))<np.hypot(*np.subtract(s[-1],L[-1])) else s[::-1][1:]
            o.append([[round(a,3),round(b,3)] for a,b in L])
    return o
D=dict(lado=corte(M.cuerpo(),-4.65),punta=corte(M.cuerpo(),M.YB),resina=corte(M.resina(),M.YB),giros=[round(F.giro(d),5) for d in range(11)],zp=[round(M.ZP(d),3) for d in range(11)],TR=F.TR,XT=M.XT,XB=M.XB,ZBOL=F.CT[1],PX0=M.PX0,ZC=M.ZC,X0=M.P.X0,X1=M.P.X1,Z0=M.P.Z0,Z1=M.P.Z1,res={str(d):[[round(float(a),3) for a in M.P.resorte(F.giro(d))[0]],[round(float(a),3) for a in M.P.resorte(F.giro(d))[1]],[round(float(a),4) for a in M.P.resorte(F.giro(d))[2:4]]] for d in range(11)},flex={str(d):[[round(float(a),2) for a in p] for p in M.FX.lazo(F.giro(d))[::2]] for d in range(11)})
json.dump(D,open(sys.argv[1],'w'),separators=(',',':'))
