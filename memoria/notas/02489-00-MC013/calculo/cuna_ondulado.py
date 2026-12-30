"""La cuña golpeada, con el resorte ondulado real de 0,8 mm: apoya en las crestas, cada 30 mm, con la rigidez de la curva de Krempel a esa compresión.
pos: 'c' golpe a 2,5 mm de una cresta; 'e' golpe entre crestas (a 12,5 mm).   Uso: cuna_ondulado.py parte de partes E_mJ[,E..] p[,p..]  -> datos/o<E>/p<p>_<pos>__base.npz"""
import sys,time,numpy as np,ondulado as O
from cuna_balancin import *
DIST=np.arange(10,75.1,2.5)      # mm del golpe: el palpador está a 15-21; hasta 75 para comparar con sensores alejados
def modelo(p,pos,e='0.8'):
    x0=.0125 if pos=='c' else .0275; xc=np.arange(x0,.2,.03); en=lambda x:(abs(np.asarray(x)[...,None]-xc)<1e-3).any(-1)
    m=ModeloCuna(cont=Contactos(kn_flanco_1MPa=2e12,ripple=True)); f=.03/(m.fo_A[en(m.fo_x)].sum()/.035/xc.size)     # concentración en la cresta
    m.cont.k_ripple=np.where(en(m.fo_x),O.tangente(e,p)*1e9*f,1e3)
    m.cargar_estado(Estado('o',lambda x:np.where(en(x),p*1e6*f,0.),lambda x:np.where(en(x),0.,1e-3))); m.equilibrio(); return m
def correr2(p,pos,E):
    d=D/f'o{E:g}'; d.mkdir(exist_ok=True); fn=d/f'p{p:.3f}_{pos}__base.npz'
    if fn.exists(): return
    t0=time.time(); m=modelo(p,pos); xg=.1; r=m.golpe(xg,energia=E*1e-3,m_imp=4.15e-3,R_punta=4.3e-3,t_fin=3e-3,chi_punta=chi_punta(),x_palps=list(xg+DIST*1e-3)); H=r['hist']
    np.savez_compressed(fn,t=H['t'],w=H['uy_palps'],vw=H['vy_palps'],d=(r['x_palps']-xg)*1e3,E=E*1e-3,e=r['restitucion'],bal=r['error_balance_energia'])
    print(E,p,pos,'F fondo %.0f N'%(m.fondo_presion(m.u0)[0]*m.fo_A).sum(),'e=%.3f w um'%r['restitucion'],(abs(H['uy_palps']).max(0)*1e6).round(1),'bal %.1e'%r['error_balance_energia'],'%.0f s'%(time.time()-t0),flush=True)
if __name__=='__main__':
    i,k=int(sys.argv[1]),int(sys.argv[2]); Es=[float(z) for z in sys.argv[3].split(',')]; P=[float(z) for z in sys.argv[4].split(',')]
    [correr2(p,s,E) for p,s,E in [(p,s,E) for E in Es for p in P for s in 'ce'][i::k]]
