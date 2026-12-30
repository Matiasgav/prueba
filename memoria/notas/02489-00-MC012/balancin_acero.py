"""Balancín de una sola pieza: chapa de acero de espesor parejo, sin rodillo ni martillo aparte.
Optimiza el perfil para el S-69-38-H y verifica tensiones en el golpe. Escribe balancin_acero.json."""
import os,json,numpy as np
from scipy.optimize import differential_evolution as DE
import mecanismo as M
RHO=7.85e-3; YP=1.5; A=8.; XE=-1.; RT=12.; S=['S-69-38-H push']; ME=1.95; GE=.5
h=.2; X,Y=np.meshgrid(np.arange(-3,26,h)+h/2,np.arange(-9,10,h)+h/2)
def cono(a,b,r1,r2):
    a,b=np.array(a),np.array(b); d=b-a; u=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1])/(d@d),0,1)
    return np.hypot(X-a[0]-u*d[0],Y-a[1]-u*d[1])<=r1+(r2-r1)*u
def perfil(R,t,L,beta,wb):
    P=(A*np.sin(beta),A*np.cos(beta)); f=-7+RT-np.sqrt(np.maximum(RT**2-(X-R)**2,0))
    mart=(abs(X-R)<=L/2)&(Y>=f)&(Y<=-7+t)
    fin=(R-L/2+.8,-7+min(t,3.4)-1.0+.4)
    return (cono((0,0),P,1.5,1.)|cono((0,0),fin,wb,wb)|mart)&(np.hypot(X,Y)>.75),fin
def sim(p,e,fk=1.,mu=.2,det=False):
    R,t,L=p; ys=lambda q:YP+R*np.sin(q)+(RT-7)*np.cos(q)-RT
    q=np.linspace(-.6,1.2,1801); top=np.max([YP+(R+s*L/2)*np.sin(q)+(t-7)*np.cos(q) for s in(-1,1)],axis=0)
    ok=np.where((top<=10.7)&(q>0))[0]
    if not len(ok): return None
    q0=q[ok[-1]]; qs=np.linspace(-.6,q0,1500); yq=ys(qs)
    if yq[0]>-8 or yq[-1]<.3: return None
    q3,q8=np.interp(-3,yq,qs),np.interp(-8,yq,qs)
    if max(abs(RT*np.sin(q3)),abs(RT*np.sin(q8)))>L/2-.2: return None
    be=np.arcsin(XE/A); beta=be+q3; m_,fin=perfil(R,t,L,beta,1.3); dm=RHO*e*h*h; m=m_.sum()*dm; J=((X**2+Y**2)*m_).sum()*dm
    Q=np.linspace(q0,q3,200); b=be-(Q-q3); H=A*np.cos(b); xP=A*np.sin(b); g=GE+xP[-1]-xP
    if g[0]>6.3 or b[0]<-1.1: return None
    xg=(X*m_).sum()*dm/m; Ts=1.3*9.81e-3*(m*np.hypot(xg,(Y*m_).sum()*dm/m)+ME*A)
    E=np.trapezoid(M.F(S,g)*fk*H*.9-Ts,-Q); 
    if E<=0: return None
    E3=E*J/(J+ME*H[-1]**2); E8=E3-Ts*(q3-q8); r={}
    for d,qq,Ed in((3,q3,E3),(8,q8,E8)):
        xc=R*np.cos(qq)-(RT-7)*np.sin(qq); me=J/xc**2
        r[d]=dict(E=Ed,m_ef=me,v=np.sqrt(2*Ed/me),ang=np.degrees(np.arctan((YP+d)/xc)),son=M.sonido(max(Ed,1e-6),me)/(1+.2*(YP+d)/xc)); 
        hz=M.hertz_impact(max(Ed,1e-6)*1e-3,me*1e-3,.012,M.STEEL,M.G11_HERTZ); r[d].update(p=hz.p_max/1e6,F=hz.F)
    if not det: return r[3]['son']
    # golpe: cuerpo rígido; reacción en el pivote y flexión de cada brazo por inercia
    F=r[3]['F']; xc=R*np.cos(q3)-(RT-7)*np.sin(q3); al=F*xc/J                      # rad/s2 en unidades N,mm,g -> 1e6
    lad=(cono((0,0),(A*np.sin(beta),A*np.cos(beta)),1.5,1.)&(Y>1.5)); Mn=al*((X**2+Y**2)*lad).sum()*dm
    Rp=F*(1-m*xg*xc/J); c=R-L/2; brazo=(X<c)&m_; Mb=abs(Rp*c)+al*((X*np.maximum(c-X,0))*brazo).sum()*dm
    Z=e*2.6**2/6
    return dict(R=R,alto=t,largo=L,espesor=e,masa=m,J=J,q0=np.degrees(q0),q3=np.degrees(q3),q8=np.degrees(q8),beta=np.degrees(beta),fin=fin,s=g[0]-GE,Ts=Ts,yrest=float(ys(q0)),F=F,Rpivote=Rp,s_brazo=Mb/Z,s_leva=Mn/(e*2.6**2/6),tau_eje=abs(Rp)/(2*np.pi*.75**2),d3=r[3],d8=r[8])
fm=lambda o:{k:fm(v) for k,v in o.items()} if isinstance(o,dict) else [round(float(i),2) for i in o] if isinstance(o,tuple) else round(float(o),3)
if __name__=='__main__':
    out={}
    for e in(3,4,5,6,8):
        x=DE(lambda p:-(sim(p,e) or 0),((11,18),(3,8),(7,11)),seed=1,maxiter=14,popsize=8,polish=False).x
        d=fm(sim(x,e,det=True)); out[f'opt_{e}']=d; print(e,{k:d[k] for k in('R','alto','largo','masa','s_brazo','tau_eje','Rpivote')},d['d3'],d['d8']['E'])
    for e in(5,6,8):
        for p in((14,5.5,9),(14,6,8),(13.5,5.5,9)):
            d=sim(p,e,det=True); 
            if d: d=fm(d); out[f'redondo_{e}_{p}']=d; print(e,p,d)
    json.dump(out,open(os.path.join(M.AQUI,'balancin_acero.json'),'w'),indent=1)
