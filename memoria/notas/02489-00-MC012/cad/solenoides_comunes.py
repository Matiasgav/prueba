"""El mismo balancín con otros solenoides, fijos para 8 mm. Curvas de ../02489-00-MC005/curvas.json, MSS de mecanismo.py y Ledex 51 de empujado.py."""
import json,numpy as np,empujado as B
B.RT.par=lambda q:1.+.583*(B.q0-q)   # comparación hecha con el resorte de torsión anterior, más blando
B.q0,B.A,B.AL,B.ROD=np.arcsin(.35),5.6,np.radians(90.),11.5   # comparación con el reposo bajo (bola a 10,7 mm)
C=json.load(open(B.D+'/../../02489-00-MC005/curvas.json')); out={}
def cur(m,p): a=np.array(C[m][p]); return lambda g:np.interp(g,a[:,0],a[:,1],right=0)
L={'Ledex 195203, 40 W':(None,3.1),'Ledex B12P, 13 W':(cur('Ledex B12','13 W (10% ED)'),1.4),'MSS S-69-38-H, 20 W':(lambda g:B.M.F(['S-69-38-H push'],g),1.8),'NSF SDT1020S, 23 W':(cur('NSF SDT1020S','23 W (10% ED)'),3.)}
for k,(F,me) in L.items(): out[k]={f'cuña a {d}':{a:r.get(a) for a in('E','vib','arranque')} for d in(3,5,8) for r in[B.E(d,T=8,F=F,ME=me)]}; print(k,out[k])
json.dump(out,open(B.D+'/solenoides_comunes.json','w'),indent=1,ensure_ascii=False)
