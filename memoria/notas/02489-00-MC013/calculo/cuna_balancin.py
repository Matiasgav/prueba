"""Movimiento de la cara superior de la cuña, golpeada por el balancín de la MC012 (modelo 3D de impacto_wtd/cuna3d).
Masa equivalente en la bola: J/r^2 = 755 g mm2 / 14^2 = 3,85 g, más el émbolo reflejado (supuesto 0,3 g). Bola de R 4,3 mm.
Uso: cuna_balancin.py parte de partes [escala]   -> escribe datos/<estado>__<variante>.npz (no se versionan: unos minutos con 4 núcleos)"""
import os,sys,time,pathlib,numpy as np
AQ=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(AQ.parents[3]/'impacto_wtd'))
from cuna3d.fem import Contactos,Estado,ModeloCuna
from cuna3d.estudio import ESTADOS,chi_punta
D=AQ/'datos'; D.mkdir(exist_ok=True)
NIV=['muy_ajustada','ajustada','moderada','floja','muy_floja_juego']; DIST=np.arange(10,22.6,2.5)
VAR=dict(base=(5e-3,1.),Em=(4.5e-3,1.),Ep=(5.5e-3,1.),km=(5e-3,.7),kp=(5e-3,1.3))
TAR=[(n,v,*VAR[v]) for n in NIV for v in VAR]+[(e.nombre,'base',5e-3,1.) for e,_,_ in ESTADOS if e.nombre not in NIV and e.nombre!='ajustada_sin_ripple']+[(e.nombre,'fuerte',1e-2,1.) for e,_,_ in ESTADOS if e.nombre!='ajustada_sin_ripple']
PRES=(0.,.02,.04,.06,.08,.10,.13,.16,.20,.25,.30,.40,.55,.70,1.,1.2)      # barrido de presión de asiento uniforme, MPa: estados 'p0.080', etc.
ESC=[(f'p{p:.3f}',v,*VAR[v]) for v in('base','km','kp','Em','Ep') for p in(PRES if v=='base' else PRES[::2]+(1.2,))]
def estado(n):
    if n[0]=='p' and n[1].isdigit(): p=float(n[1:])*1e6; return Estado(n,lambda x:p+0*x),.10,True
    return next(s for s in ESTADOS if s[0].nombre==n)
def correr(n,v,E,fk):
    f=D/f'{n}__{v}.npz'
    if f.exists(): return
    t0=time.time(); est,xg,rip=estado(n); m=ModeloCuna(cont=Contactos(kn_flanco_1MPa=2e12*fk,ripple=rip)); m.cargar_estado(est); m.equilibrio()
    r=m.golpe(xg,energia=E,m_imp=4.15e-3,R_punta=4.3e-3,t_fin=3e-3,chi_punta=chi_punta(),x_palps=list(xg+DIST*1e-3)); H=r['hist']
    np.savez_compressed(f,t=H['t'],w=H['uy_palps'],vw=H['vy_palps'],d=(r['x_palps']-xg)*1e3,E=E,e=r['restitucion'],bal=r['error_balance_energia'])
    a=np.gradient(H['vy_palps'],H['t'],axis=0)/9.81; print(n,v,'e=%.3f'%r['restitucion'],'a máx g',abs(a).max(0).round(0),'w um',(abs(H['uy_palps']).max(0)*1e6).round(1),'%.0f s'%(time.time()-t0),flush=True)
if __name__=='__main__':
    i,k=int(sys.argv[1]),int(sys.argv[2]); [correr(*t) for t in (ESC if 'escala' in sys.argv else TAR)[i::k]]
