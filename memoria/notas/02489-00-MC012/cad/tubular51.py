"""Ledex 195203 (tamaño 51, empuje, cono 60°) con el balancín: regulado por distancia o fijo para 8 mm. Barrido del brazo. Émbolo 3,1 g."""
import os,json,numpy as np,empujado as B
D=B.D; C=json.load(open(D+'/curvas_tubulares.json')); g=np.linspace(0,12,1201); W={}
for n,k in(('cono','51 cónico 60°'),('plano','51 plano')):
    f={p:np.interp(g,*np.array(C[f'{k} {p} W']).T) for p in(16,40)}; ex=np.log(f[40]/f[16])/np.log(2.5)
    for p in(16,24,30,40): W[f'{n} {p} W']=f[16]*(p/16)**ex
for k,f in W.items(): B.M.SOL[k]=((g,f),3.1)
def corre(k,d,T,A,lean,**c):
    B.S[:]=[k]; B.ME=3.1 if k in W else 1.8; B.A=A; B.AL=np.pi/2-np.radians(lean)-B.qd(8); return B.E(d,T,**c)
if __name__=='__main__':
    for A in(4.2,5,5.5,6,6.5,7):
        for k in('cono 16 W','cono 24 W','cono 40 W'):
            r=[corre(k,d,T,A,22) for d,T in((3,3),(8,8),(3,8),(5,8))]; h=A*np.sin(B.AL+np.linspace(B.q0,B.qd(8),99))
            print(A,k,'reg 3/8:',r[0]['E'],r[1]['E'],'| fijo 3/5/8:',r[2]['E'],r[3]['E'],r[1]['E'],'arr',r[1]['arranque'],'vib fijo 3/8',r[2]['vib'],r[1]['vib'],'MPa',r[1]['MPa'],'ms',r[1]['ms'],'h',round(h.min(),2),round(h.max(),2),'gap0',r[1]['gap0'],'todo mal 3',corre(k,3,8,A,22,eta=.75,tr=.8,ge=1.)['E'],'arr',corre(k,8,8,A,22,eta=.75,tr=.8,ge=1.)['arranque'])
    for k in('plano 24 W','plano 40 W'): print(k,[corre(k,d,T,5.5,22)['E'] for d,T in((3,3),(8,8),(3,8))])
    print('actual',[corre('S-69-38-H push',d,T,4.2,22)['E'] for d,T in((3,3),(8,8),(3,8))])
