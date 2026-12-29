"""Mismo balancín con solenoides más fáciles de comprar. Curvas de ../02489-00-MC005/curvas.json (hojas oficiales). 'x2 W': extrapolado
con el exponente fuerza-potencia de las dos curvas publicadas, tope de exponente 1 (SUPUESTO). RD-A420 representa al formato 0420 genérico."""
import os,json,numpy as np,empujado as B
D=B.D; C=json.load(open(D+'/../../02489-00-MC005/curvas.json')); g=np.linspace(0,8,801); me={'Ledex B12':1.4,'Geeplus RD-A420':2.0,'NSF SDT1020S':3.0}
def cur(m,p):
    a=np.array(C[m][p]); return np.interp(g,a[:,0],a[:,1],right=0)
V={'S-69-38-H 20 W':('S-69-38-H push',1.8)}
for m,a,b,pa,pb in(('Ledex B12','5.2 W (25% ED)','13 W (10% ED)',5.2,13),('Geeplus RD-A420','4.4 W (25% ED)','11 W (10% ED)',4.4,11),('NSF SDT1020S','9.2 W (25% ED)','23 W (10% ED)',9.2,23)):
    fa,fb=cur(m,a),cur(m,b); ex=np.clip(np.log(np.maximum(fb,1e-6)/np.maximum(fa,1e-6))/np.log(pb/pa),0,1); ex[g<.6]=np.interp(.6,g,ex)
    for n,f in((f'{pb} W',fb),(f'{2*pb} W (extrap.)',fb*2**ex))+(((f'20.8 W, 24 V (extrap.)',fb*1.6**ex),) if m=='Ledex B12' else ()):
        k=f'{m} {n}'; B.M.SOL[k]=((g,f),me[m]); V[k]=(k,me[m])
A0,L0=B.A,B.AL; out={}
def corre(k,T,d,A=A0,lean=None,**c):
    B.S[:]=[V[k][0]]; B.ME=V[k][1]; B.A=A; B.AL=L0 if lean is None else np.pi/2-np.radians(lean)-B.qd(8); return B.E(d,T,**c)
for k in V:
    f=lambda x:round(float(B.M.F([V[k][0]],x)),2); r={'F a 0,5/2/3,5 mm':[f(.5),f(2),f(3.5)]}
    for T in(3,5,8): e=corre(k,T,T); r[f'E{T}']=e['E'] if e['minimo_neto']>0 else 0; r[f'arr{T}']=e['arranque']; r[f'vib{T}']=e['vib']
    r['E3 y E8 al 75 %']=[corre(k,T,T,eta=.75)['E'] for T in(3,8)]; r['fijo a 8, cuña a 3']=corre(k,8,3)['E']
    r['mejor brazo']=max(((round(corre(k,3,3,A=a)['E']+corre(k,8,8,A=a)['E'],2),a,corre(k,3,3,A=a)['E'],corre(k,8,8,A=a)['E'],corre(k,8,8,A=a)['arranque']) for a in np.arange(3.4,5.6,.2).round(1) if corre(k,8,8,A=a)['arranque']>2),default=None)
    out[k]=r; print(k,r)
json.dump(out,open(D+'/solenoides_comunes.json','w'),indent=1,ensure_ascii=False,default=float)
