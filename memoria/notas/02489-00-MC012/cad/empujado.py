"""Balancín final, sin vuelo: el Ledex 195203 (tamaño 51, empuje, cono 60°) empuja hasta la cuña. Queda fijo, con 0,5 mm de entrehierro a 8 mm.
Fuerza de tabla (curvas_tubulares.json; entre 16 y 40 W se interpola por potencia), transmisión 0,9. Con mu, en lugar de 0,9 se usa el roce
en la punta, en el eje Ø1,5 y del vástago acuñado en su guía de 6,35 mm. Escribe empujado.json."""
import os,sys,json,numpy as np
from scipy.optimize import brentq
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+'/..'); import mecanismo as M
J=json.load(open(D+'/propiedades.json'))['modificado']['J_pivote']; RS=json.load(open(D+'/../resorte.json')); TS,KS=RS['M_reposo'],RS['k_Nmm_rad']
A=5.6; AL=np.radians(90.); RN=1.5; ROD=11.5; NARIZ=6.35; ALTO=5.4; q0=np.arcsin(4.9/14)      # ALTO: eje del vástago sobre el pivote
C=json.load(open(D+'/curvas_tubulares.json')); G=np.linspace(0,12,2401); f16,f40=[np.interp(G,*np.array(C[f'51 cónico 60° {p} W']).T) for p in(16,40)]; EX=np.log(f40/f16)/np.log(2.5)
y=lambda q:1.5+14*np.sin(q)-4.3; qd=lambda d:brentq(lambda q:y(q)+d,-.75,q0); X=lambda q:A*np.cos(AL+q)
def E(d,P=40,T=8,eta=1,tr=.9,ge=.5,mu=None,F=None,ME=3.1):
    F=F or (lambda g:np.interp(g,G,f16*(P/16)**EX)); q=qd(d); Q=np.linspace(q0,q,800); H=A*np.sin(AL+Q); x=X(Q); g=ge+X(qd(T))-x; N=eta*F(g); R=TS+KS*(q0-Q)
    if mu is None: m=N*H*tr
    else: vol=x-RN-(X(qd(T))-RN+ge-ROD+NARIZ); m=N/(1+mu*mu*(1+2*vol/NARIZ))*(H-mu*np.abs(x-RN)-mu*.75)
    net=m-R; W=np.concatenate([[0],np.cumsum((net[1:]+net[:-1])/2*-np.diff(Q))]); Jt=J+ME*H**2; w=np.sqrt(2e6*np.maximum(W,1e-9)/Jt); xc=14*np.cos(q); me=Jt[-1]/xc**2; e=max(W[-1],0) if net.min()>0 else 0.
    if e==0: return dict(E=0.,arranque=round(float((m/R).min()),2))
    hz=M.hertz_impact(e*1e-3,me*1e-3,.0043,M.STEEL,M.G11_HERTZ); al=hz.F*xc/Jt[-1]*1e6
    r=dict(E=e,vib=M.sonido(e,me)/(1+.2*(1.5+d)/xc),MPa=hz.p_max/1e6,arranque=(m/R).min(),gap0=g[0],gap1=g[-1],ms=np.sum(2*-np.diff(Q)/(w[1:]+w[:-1]))*1e3,F_cuna=hz.F,F_vastago=ME*1e-6*al*H[-1],v=w[-1]*xc*1e-3)
    return {k:round(float(v),2) for k,v in r.items()}
if __name__=='__main__':
    pr=json.load(open(D+'/propiedades.json'))['modificado']; h=A*np.sin(AL+np.linspace(q0,qd(8),99)); out={}
    for P in(16,24,40):
        for d in(3,5,8):
            out[f'{P} W, cuña a {d}']=E(d,P); out[f'{P} W, cuña a {d}, roce 0,5']=E(d,P,mu=.5); out[f'{P} W, cuña a {d}, 75 % de fuerza']=E(d,P,eta=.75); out[f'{P} W, cuña a {d}, todo junto mal']=E(d,P,eta=.75,mu=.5,ge=1.)
        out[f'{P} W: roce al que deja de moverse']=next((round(float(m),2) for m in np.arange(.05,3,.01) if E(8,P,mu=m)['arranque']<=1),None)
    out['potencia para 5 mJ a 3, 5 y 8 mm']=[round(float(brentq(lambda p:E(d,p)['E']-5,5,40)),1) for d in(3,5,8)]
    out['geometria']={k:round(float(v),2) for k,v in dict(giro_reposo=np.degrees(q0),giro_3=np.degrees(qd(3)),giro_8=np.degrees(qd(8)),avance_3=X(qd(3))-X(q0),avance_8=X(qd(8))-X(q0),altura_min=h.min(),altura_max=h.max(),al_borde=min(h.min()-(ALTO-.8),ALTO+.8-h.max()),desliza=np.abs(np.diff(h)).sum(),par_peso=9.81e-3*(pr['masa_g']*np.hypot(pr['xg'],pr['zg'])+3.1*A),punta_a_rosca=X(q0)-RN-(X(qd(8))-RN+.5-ROD+NARIZ)).items()}
    json.dump(out,open(D+'/empujado.json','w'),indent=1,ensure_ascii=False); [print(k,v) for k,v in out.items() if '75' not in k]
