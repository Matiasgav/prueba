"""Lectura con las energías del solenoide de la MC012 (40 W: 8,2 mJ a 5 mm y 16,9 a 10 mm; 5,8 a 3 mm se aproxima con 5) y con golpes regulados de 1, 2,5 y 5 mJ. Con filtro (200 g, dB) y sin filtro (4 g rígida, 5 N)."""
import json,numpy as np,despegue as D,filtro as Q,verificacion as V
D.DIR.update({8.2:'e8',16.9:'e17'}); V.onda=D.onda; P=(.04,.08,.16,.2,.25,.3,.4,.55,.7,1.,1.2); J={}
for E,hs in((1.,(3,10)),(2.5,(3,10)),(5.,(3,5,10)),(8.2,(5,10)),(16.9,(10,))):
    D.EJ=E
    for h in hs:
        r=[]
        for p in P:
            n=f'p{p:.3f}'
            if not D.existe(n,'base'): continue
            a,fc=Q.montaje(n,'base',h,'filtro'); y,pk=Q.leer(a,200,8e3); s4,r4=D.punto(n,'base',h,4.,0,0,5.); s2,_=D.punto(n,'base',h,2.,0,0,5.)
            r.append(dict(p=p,I=10*Q.ind(y,E*1e-3),pico=float(pk),sepf=float((fc<=0).mean()*100),Fmin=float(fc.min()),sep4=s4,r4=r4,sep2=s2))
        J[f'{E}|{h}']=r; print(f'{E} mJ, cuña a {h} mm'); [print('   %.2f MPa  filtro %6.1f dB pico %4.0f g separado %.1f%%  | sin filtro 4 g: aire %4.1f%% lectura %.1f dB; 2 g aire %.1f%%'%(q['p'],q['I'],q['pico'],q['sepf'],q['sep4'],q['r4'],q['sep2'])) for q in r]
json.dump(J,open(V.D+'/energia_solenoide.json','w'))
