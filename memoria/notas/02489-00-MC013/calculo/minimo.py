"""Presión mínima que hay que detectar (resorte ondulado comprimido al 20 %) contra la mínima que se mide sin despegue.  Cuña con el resorte real (cuna_ondulado.py).
Palpador sin filtro: punta rígida de m gramos, 5 N; con filtro: el diseño.  Peor caso entre golpe sobre la cresta y entre crestas, y cuña a 3 y 10 mm.  -> minimo.json"""
import json,os,sys,numpy as np,despegue as D,filtro as Q,verificacion as V
D.VS=('base',); P=(.035,.07,.1,.14,.2,.355,.52,.68); J={}
for E in(1.,1.5,2.5,5.8,8.2,16.9):
    D.EJ=E
    for p in P:
        r={}
        for s in 'ce':
            n=f'o{E:g}/p{p:.3f}_{s}'
            if not os.path.exists(f'{V.D}/datos/{n}__base.npz'): continue
            for h in((3,10) if E<8 else (5,10) if E<16 else (10,)):
                a,fc=Q.montaje(n,'base',h,'filtro'); y,pk=Q.leer(a,200,8e3); c=dict(filtro=(float((fc<=0).mean()*100),10*Q.ind(y,E*1e-3),float(pk)))
                for m in(2.,4.,6.): c[f'{m:g}g']=D.punto(n,'base',h,m,0,0,5.)
                r[f'{s}{h}']=c
        if not r: continue
        J[f'{E}|{p}']=r; t=[]
        for k in('2g','4g','6g','filtro'):
            v=[c[k] for c in r.values()]; d=[x[1] for x in v]; t.append(f'{k}: aire {max(x[0] for x in v):5.1f}% lect {min(d):6.1f}..{max(d):6.1f}'+(f' pico {max(x[2] for x in v):.0f} g' if k=='filtro' else ''))
        print(f'{E:5} mJ {p:.3f} MPa ({len(r)}) ',' | '.join(t),flush=True)
json.dump(J,open(V.D+'/minimo.json','w'))
