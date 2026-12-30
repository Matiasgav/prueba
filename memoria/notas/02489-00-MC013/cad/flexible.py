"""Lazo del circuito flexible entre la grapa del brazo y el techo del chasis: elástica plana (mínima energía de flexión); el rollo del resorte no la toca en ninguna posición.
Ejes del perno. El tramo sale de la grapa siguiendo al brazo y llega al techo mirando hacia el impactador.   flexible.py -> radios, tensiones, par y holguras"""
import math,functools,numpy as np,os,sys; from scipy.optimize import minimize
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../calculo'); import perfil as F
L=19.; XA=-12.; N=40; AL=math.radians(45)        # largo libre, dónde empieza el tramo pegado al techo, tramos, ángulo con que lo larga la grapa
def extremo(t):
    import palpador as P; return F.rot(P.EJF[-1],t),np.array([XA,P.ZT-P.TF/2-.02])
@functools.lru_cache(None)
def angulos(t):                # (ángulos, puntos): se llega a t de a poco desde la posición media, para no saltar a otra forma de equilibrio
    a,b=extremo(t); ds=L/N; t0=t+AL; t1=math.pi; q0=np.linspace(t0,t1,N) if abs(t)<.09 else angulos(t-math.copysign(.08,t))[0]
    def en(q): k=np.diff(np.r_[t0,q,t1]); return (k*k).sum(),2*(k[:-1]-k[1:])
    r=minimize(en,q0,jac=True,method='SLSQP',constraints=[dict(type='eq',fun=lambda q:a+ds*np.array([np.cos(q).sum(),np.sin(q).sum()])-b,jac=lambda q:ds*np.vstack([-np.sin(q),np.cos(q)]))],options=dict(maxiter=300,ftol=1e-9)); assert r.success,r.message
    return r.x,a+np.vstack([[0,0],np.cumsum(ds*np.c_[np.cos(r.x),np.sin(r.x)],0)])
def lazo(t): return angulos(float(t))[1]
if __name__=='__main__':
    import palpador as P
    EI=P.FAN*(3000*P.TF**3/12)+.6*P.FAN*117e3*.018**3/12; ds=L/N; K=[];U=[]; T=np.linspace(F.TR,F.TB,9); print('EI %.2f N mm2 (en el lazo, una sola capa de cobre de 18 um al medio del espesor)'%EI)
    for t in T:
        q,p=angulos(float(t)); k=np.diff(np.r_[t+AL,q,math.pi])/ds; K.append(k); U.append(EI*(k*k).sum()*ds/2); r=np.hypot(*p.T)
        print('%.1f°: radio mínimo %.1f mm; al rollo %.2f; x de %.1f a %.1f; al techo %.2f'%(math.degrees(t),1/abs(k).max(),r.min()-2.95-P.TF/2,p[:,0].min(),p[:,0].max(),P.ZT-p[:-3,1].max()))
    K=np.array(K); print('cobre: deformación máxima %.3f %%, variación por ciclo %.3f %%'%(abs(K).max()*.011*100,np.ptp(K,0).max()*.011*100)); M=-np.gradient(U,T); print('par sobre el brazo, N mm:',M.round(2),'contra 50 del resorte')
    Lf=P.FX0-P.XB-P.MX; print('tramo libre junto al sensor: %.1f mm, %.3f N/mm contra las patas de la lámina'%(Lf,12*EI/Lf**3))
