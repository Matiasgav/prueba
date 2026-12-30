"""Imágenes del modelo (xvfb-run -a python3 figuras3d.py conjunto | corte | piezas)"""
import sys,math,palpador as P,render as R,perfil as F,cadquery as cq
FIG=P.D+'/../figuras/'; q=sys.argv[1]; ex=lambda d:[(w,c.toTuple()[:3],1) for w,c in d.values()]; med=P.caja(-90,60,-30,0,-40,40)
GR=(.60,.65,.72)
def hilos(t): P.cable(t); return [((list(P.PUN),.3),(.95,.75,.1),1),((P.eje_rollo(t),P.DW/2),(.55,.1,.5),1)]
mv=lambda i,v:(((([(q[0]+v[0],q[1]+v[1],q[2]+v[2]) for q in i[0][0]],i[0][1]) if isinstance(i[0],tuple) else i[0].translate(v)),i[1],i[2]))
def corte(t,d,cab=True):
    ps=P.partes(t,True); ps.pop('palp_resorte'); o=[(w.cut(med) if n in('palp_chasis','palp_brazo','palp_placa','palp_marco','palp_brida','palp_lamina','palp_boton') else w,GR if n=='palp_chasis' else c.toTuple()[:3],1) for n,(w,c) in ps.items()]+hilos(t)
    if d is not None: o.append((P.caja(-29,5,-6,6,P.Z0-d-2.2,P.Z0-d),(.77,.64,.35),1))
    return o
if q=='corte':
    for n,t,d in(('retraido',F.TR,None),('3mm',F.giro(3),3),('10mm',F.giro(10),10)): R.render(corte(t,d),FIG+f'corte_{n}.png',(0,-1,0),(-9.4,0,-1.6),13.6,(1500,1220))
elif q=='conjunto':
    sys.path.insert(0,P.D+'/../../02489-00-MC012/cad'); import conjunto as K
    for nom,qg,d,t in(('reposo',33.367,10,F.TR),('10mm',-30.95,10,F.giro(10))):
        o=[]
        for n,(w,c) in K.conjunto(qg,d).items():
            if n=='cuna': continue
            o.append((w.cut(P.caja(-90,60,-30,0,-40,40)) if n in('chasis','tapa') else w,GR if n=='chasis' else c.toTuple()[:3],1))
        o+=[mv(i,(F.XP,0,F.ZP)) for i in corte(t,None)]; o.append((P.caja(3,53,-6,6,-1.5-d-2.5,-1.5-d),(.77,.64,.35),1)); R.render(o,FIG+f'conjunto_{nom}.png',(0,-1,0),(1.6,0,1.),16.5,(2100,680))
else:
    C=P.C; T=lambda w,z,x=0:w.translate((-P.XB+x,0,-P.ZL+z)); b=P.brida()
    o=[(T(P.boton(),-5.5),(.75,.07,.12),1),(T(P.lamina(),0),(.35,.4,.48),1),(T(P.marco(),2.6),(.62,.66,.72),1),(T(P.placa(),4.6),(.05,.45,.2),1),(T(P.chip(),6.4),(.1,.1,.12),1),(T(b,3.),(.36,.62,.45),1),(T(P.tornillos(),6.),(.2,.2,.22),1)]
    R.render(o,FIG+'plataforma.png',(-.75,-1,.75),(1.2,0,.6),9.6,(1200,1300))
    R.render(ex({k:v for k,v in P.partes(0,True).items() if k not in('palp_chasis','palp_resorte')})+hilos(0),FIG+'brazo.png',(-.75,-1,.95),(-10,0,0),13.4,(1300,1150))
