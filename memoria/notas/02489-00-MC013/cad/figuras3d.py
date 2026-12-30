"""Imágenes del modelo (xvfb-run -a python3 figuras3d.py conjunto | corte | piezas)"""
import sys,math,palpador as P,render as R,perfil as F,cadquery as cq
FIG=P.D+'/../figuras/'; q=sys.argv[1]; ex=lambda d:[(w,c.toTuple()[:3],1) for w,c in d.values()]; med=P.caja(-90,60,-30,0,-40,40)
GR=(.60,.65,.72)
def hilos(t): return [((P.eje_rollo(t),P.DW/2),(.55,.1,.5),1)]
NA,NE=(.95,.62,.10),(.1,.1,.12)
mv=lambda i,v:(((([(q[0]+v[0],q[1]+v[1],q[2]+v[2]) for q in i[0][0]],i[0][1]) if isinstance(i[0],tuple) else i[0].translate(v)),i[1],i[2]))
def corte(t,d,cab=True,tope=10.):
    ps=P.partes(t,True,tope); ps.pop('palp_resorte'); o=[(w.cut(med) if n in('palp_chasis','palp_brazo','palp_placa','palp_tapa','palp_grapa','palp_puente','palp_boton') else w,GR if n=='palp_chasis' else c.toTuple()[:3],1) for n,(w,c) in ps.items()]+hilos(t)
    if d is not None: o.append((P.caja(-29,5,-6,6,P.Z0-d-2.2,P.Z0-d),(.77,.64,.35),1))
    return o
if q=='corte':
    for n,t,d in(('retraido',F.TR,None),('3mm',F.giro(3),3),('10mm',F.giro(10),10)): R.render(corte(t,d),FIG+f'corte_{n}.png',(0,-1,0),(-9.4,0,-1.6),13.6,(1500,1220))
elif q=='regula':              # el tornillo de regulación: corte por su eje
    m2=P.caja(-90,60,-30,P.YS_,-40,40)
    for nom,d in(('5mm',5),('10mm',10)):
        ps=P.partes(F.giro(d),True,d); ps.pop('palp_resorte'); R.render([(w.cut(m2) if n in('palp_chasis','palp_brazo','palp_grapa','palp_tapa','palp_regula') else w,GR if n=='palp_chasis' else c.toTuple()[:3],1) for n,(w,c) in ps.items()]+hilos(F.giro(d)),FIG+f'regula_{nom}.png',(0,-1,0),(-9.4,0,-1.6),13.6,(1500,1220))
elif q=='conjunto':
    import conexion as X; sys.path.insert(0,X.DB); import conjunto as K
    for nom,qg,d,t in(('reposo',33.367,10,F.TR),('10mm',-30.95,10,F.giro(10))):
        o=[]
        for n,(w,c) in K.conjunto(qg,d).items():
            if n=='cuna': continue
            if n=='chasis': w=w.cut(X.bolsillo())
            o.append((w.cut(P.caja(-90,60,-30,0,-40,40)) if n in('chasis','tapa') else w,GR if n=='chasis' else c.toTuple()[:3],1))
        o+=[mv(i,(F.XP,0,F.ZP)) for i in corte(t,None)]+[(X.flexible(),NA,1),(X.micro(),NE,1)]; o.append((P.caja(3,53,-6,6,-1.5-d-2.5,-1.5-d),(.77,.64,.35),1)); R.render(o,FIG+f'conjunto_{nom}.png',(0,-1,0),(1.6,0,1.),16.5,(2100,680))
elif q=='ruta':
    import conexion as X; sys.path.insert(0,X.DB); import conjunto as K
    ps=P.partes(F.giro(10),True); K_=K.conjunto(33.367,10); mv2=lambda w:w.translate((F.XP,0,F.ZP)); rec=P.caja(14.5,60,-30,30,-40,40)
    base=[(mv2(w),c.toTuple()[:3],1) for n,(w,c) in ps.items() if n not in('palp_chasis','palp_resorte')]+[mv(i,(F.XP,0,F.ZP)) for i in hilos(F.giro(10))]+[(X.flexible(),NA,1),(X.micro(),NE,1),(K_['placa_sensor'][0],(.05,.45,.2),1),(K_['tornillos'][0],(.7,.7,.73),1)]
    R.render(base+[(mv2(ps['palp_chasis'][0]),GR,.13),(K_['chasis'][0].cut(X.bolsillo()).intersect(rec),GR,.13)],FIG+'ruta.png',(-.55,1,.55),(33.,0,.8),14.5,(2000,1300))
    ch=K_['chasis'][0].cut(X.bolsillo()).intersect(P.caja(8,60,-30,30,-40,40))
    R.render([(ch,GR,1),(K_['placa_sensor'][0].intersect(P.caja(8,60,-30,30,-40,40)),(.05,.45,.2),1),(K_['tornillos'][0].intersect(P.caja(8,60,-30,30,-40,40)),(.7,.7,.73),1),(X.flexible(),NA,1),(X.micro(),NE,1)],FIG+'conexion.png',(1.,.85,.35),(17.5,0,5.3),9.6,(1300,1150))
else:
    T=lambda w,z:w.translate((-P.XB,0,-P.ZP+z))
    o=[(T(P.boton(),-3.),(.75,.07,.12),1),(T(P.puente(),0),(.80,.70,.50),1),(T(P.tapa(),2.6),(.62,.66,.72),1),(T(P.placa(),5.),(.05,.45,.2),1),(T(P.chip(),6.4),(.1,.1,.12),1),(T(P.tornillos().intersect(P.caja(P.XB-6,P.XB+6,-9,9,-30,30)),8.5),(.2,.2,.22),1)]
    R.render(o,FIG+'plataforma.png',(-.75,-1,.6),(0,0,4.),10.5,(1000,1300))
    R.render(ex({k:v for k,v in P.partes(0,True).items() if k not in('palp_chasis','palp_resorte')})+hilos(0),FIG+'brazo.png',(-.75,-1,.95),(-10,0,0),13.4,(1300,1150))
