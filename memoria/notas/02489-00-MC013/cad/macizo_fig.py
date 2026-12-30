import sys,macizo as M,palpador as P,perfil as F,render as R
FIG=P.D+'/../figuras/'; q=sys.argv[1]
def hilo(t): return [((P.eje_rollo(t),P.DW/2),M.COL['resorte'],1)]
if q in('ret','3','10'):
    t=F.TR if q=='ret' else F.giro(float(q)); ps=M.partes(t,3. if q=='3' else 10.); ps.pop('resorte'); y=float(sys.argv[2]) if len(sys.argv)>2 else M.YB; med=P.caja(-90,60,-30,y,-40,40)
    o=[(w.cut(med) if n in('chasis','brazo','resina','placa','sensor','tope','tornillo','perno') else w,M.COL[n],1) for n,w in ps.items()]+hilo(t)
    if q!='ret': o.append((P.caja(-29,5,-6,6,P.Z0-float(q)-2.2,P.Z0-float(q)),(.77,.64,.35),1))
    R.render(o,FIG+f'tornillo_{q}.png',(0,-1,0),(-9.4,0,-1.6),13.6,(1500,1220))
else:
    ps=M.partes(0.,5.); ps.pop('chasis'); ps.pop('resorte'); R.render([(w,M.COL[n],1) for n,w in ps.items()]+hilo(0.),FIG+'tornillo_'+('brazo' if q=='arriba' else 'abajo')+'.png',(-.75,-1,.95 if q=='arriba' else -.6),(-10,0,-1),13.,(1500,1220))
