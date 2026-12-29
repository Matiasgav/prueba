"""Alternativas al S-69-38-H solo, con el mismo balancín: dos en fila, uno que tira, y cada una con fallas."""
import robustez as B, mecanismo as M, numpy as np, json, os
S0=['S-69-38-H push']; out={}
print([k for k in M.__dict__ if k.isupper()][:20])
xc=lambda d:(lambda q:14*np.cos(q)-5*np.sin(q))(B.qd(d))
def fila(n,S,ME,eta=1,**k):
    B.S,B.ME=S,ME; r=[round(float(B.E(d,eta=eta,**k)[0]),2) for d in(3,8)]; me=B.J/xc(3)**2
    p=M.hertz_impact(r[0]*1e-3,me*1e-3,.012,M.STEEL,M.G11_HERTZ).p_max/1e6; out[n]=r+[round(float(p))]; print(n,out[n])
for t,a,m in(('uno',1,1.95),('dos en fila',2,3.75)):   # segundo émbolo: +1,8 g
    fila(t,S0,m,a); fila(t+', 75 %',S0,m,.75*a); fila(t+', todo junto mal',S0,m,.75*a,tr=.8,ge=1.); fila(t+', 50 %',S0,m,.5*a)
B.KS*=2; fila('dos en fila, resorte doble',S0,3.75,2,Ts=1.7); fila('dos en fila, resorte doble, todo junto mal',S0,3.75,1.5,Ts=1.7,tr=.8,ge=1.)
json.dump(out,open(os.path.dirname(os.path.abspath(__file__))+'/alternativas.json','w'),indent=1,ensure_ascii=False)
