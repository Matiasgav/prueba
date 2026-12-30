"""Bobinas PCB en abanico frente al balancín. Metales = chapas conductoras perfectas (a varios MHz la corriente queda en la superficie).
Cada celda de h es una espira; se impone flujo normal nulo. Coordenadas x,z en mm; y: 0 = bobinas, -g = costado del balancín, +b = pared de atrás."""
import numpy as np,math,sys,json
from scipy.linalg import lu_factor,lu_solve,cho_factor,cho_solve
from matplotlib.path import Path
MU=4e-7*math.pi*1e-3   # H/mm
def tabla(h,n):         # mutua entre celdas cuadradas de una misma chapa
    a=.2235*h; m=12; s=(np.arange(m)+.5)/m*h-h/2; T=np.zeros((n,n))
    X,Y=np.meshgrid(np.arange(n)*h,np.arange(n)*h,indexing='ij')
    ds=h/m
    for sx,o in((1,h/2),(-1,-h/2)):
        for sx2,o2 in((1,h/2),(-1,-h/2)):
            for u in s:
                # integral exacta en una variable
                for A,B in((X,Y),(Y,X)):
                    d=np.sqrt((A+o2-o)**2+a*a); T+=sx*sx2*ds*(np.arcsinh((B-u+h/2)/d)-np.arcsinh((B-u-h/2)/d))
    return T*MU/(4*math.pi)
def Bseg(P,a,b):        # componente y (normal) de B por un tramo a->b (corriente 1 A)
    ab=b-a; L=np.linalg.norm(ab); u=ab/L; ap=P-a; t=ap@u; d2=(ap**2).sum(1)-t*t+1e-6
    cr=u[2]*ap[:,0]-u[0]*ap[:,2]
    return MU/(4*math.pi)*cr/d2*(t/np.sqrt(d2+t*t)+(L-t)/np.sqrt(d2+(L-t)**2))
def Blazo(P,L):
    r=0
    for i in range(len(L)): r=r+Bseg(P,L[i],L[(i+1)%len(L)])
    return r
def cruz(P,Q,h):        # flujo en celdas P por corriente en celdas Q (planos distintos)
    c=np.array([(-1,-1),(1,-1),(1,1),(-1,1)])*h/2; Z=np.zeros((len(P),len(Q)))
    dx=P[:,None,0]-Q[None,:,0]; dz=P[:,None,2]-Q[None,:,2]; dy=P[:,None,1]-Q[None,:,1]
    for i in range(4):
        a,b=c[i],c[(i+1)%4]; u=(b-a)/h; ax=dx-a[0]; az=dz-a[1]; t=ax*u[0]+az*u[1]; d2=ax**2+az**2+dy**2-t*t+1e-9
        Z+=(u[1]*ax-u[0]*az)/d2*(t/np.sqrt(d2+t*t)+(h-t)/np.sqrt(d2+(h-t)**2))
    return Z*MU/(4*math.pi)*h*h
def sector(r1,r2,a,b,y=0.,n=None):
    n=n or max(2,int(abs(b-a)/4)); t=np.radians(np.linspace(a,b,n+1)); 
    return np.array([(r2*math.cos(x),y,r2*math.sin(x)) for x in t]+[(r1*math.cos(x),y,r1*math.sin(x)) for x in t[::-1]])
def malla(f,h,y,caja):
    x=np.arange(caja[0]+h/2,caja[1],h); z=np.arange(caja[2]+h/2,caja[3],h); I,J=np.meshgrid(range(len(x)),range(len(z)),indexing='ij'); I=I.ravel();J=J.ravel()
    k=f(x[I],z[J]); return np.c_[x[I],np.full(len(I),y),z[J]][k],I[k],J[k]
def perfil(RS):         # contorno del balancín a 0 grados, con el codo hasta RS
    def f(x,z):
        r=np.hypot(x,z); al=math.radians(87); s=x*math.cos(al)+z*math.sin(al); o=-x*math.sin(al)+z*math.cos(al)
        lev=(s>0)&(s<5.8)&(o>-1.5)&(o<1.144)&(np.hypot(s-2.9,o-3.431)>3)
        return (r<1.5)|lev|(np.hypot(x-.3036,z-5.792)<1.5)|((x>0)&(x<14)&(abs(z)<1.5))|(np.hypot(x-14,z)<4.3)|((r<RS)&(x>.05*z)&(z>0))
    return f
class Caso:
    def __init__(s,h=.35,g=1.,b=1.5,RS=5.6,W=(2.,6.6,-8,148),chasis=True):
        s.h,s.g,s.b=h,g,b; s.T=tabla(h,90)
        s.bl,s.i,s.j=malla(perfil(RS),h,0,(-6,19,-5,8))
        def alu(x,z):
            r=np.hypot(x,z);a=np.degrees(np.arctan2(z,x)); return ~((r>W[0])&(r<W[1])&(a>W[2])&(a<W[3])&(z>-1.15))
        caja=(-8,11,-1.5,10.2)
        s.st=[malla(alu,h,0.,caja)] if chasis else []
        if b: s.st.append(malla(lambda x,z:x<99,h,b,caja))
    def L(s,a,b): return s.T[abs(a[1][:,None]-b[1][None]),abs(a[2][:,None]-b[2][None])]
    def respuesta(s,q,lazos,dg=0,dx=0,dz=0,tilt=0):       # matriz de acoplamiento entre lazos con todos los metales
        c,k=math.cos(math.radians(q)),math.sin(math.radians(q)); P=s.bl; T=np.c_[c*P[:,0]-k*P[:,2]+dx,-(s.g+dg)+0*P[:,0],k*P[:,0]+c*P[:,2]+dz]; keep=(T[:,2]<11)&(T[:,2]>-7)&(T[:,0]<13); T=T[keep]
        T[:,1]+=math.tan(math.radians(tilt))*T[:,0]
        B=[(T,s.i[keep],s.j[keep])]+s.st; n=[len(x[0]) for x in B]; o=np.cumsum([0]+n); M=np.zeros((o[-1],)*2)
        for i in range(len(B)):
            for j in range(i,len(B)):
                Z=s.L(B[i],B[j]) if i==j else cruz(B[i][0],B[j][0],s.h); M[o[i]:o[i+1],o[j]:o[j+1]]=Z; M[o[j]:o[j+1],o[i]:o[i+1]]=Z.T
        A=np.vstack([b[0] for b in B]); F=np.array([Blazo(A,l)*s.h**2 for l in lazos]).T
        return -F.T@np.linalg.solve(M,F)
if __name__=='__main__':
    import time
    # prueba: espira circular de 3 mm de radio sobre chapa grande a 1 mm = espira imagen
    from scipy.special import ellipk,ellipe
    h=.35;C=Caso(h,chasis=False,b=None); t=np.radians(np.arange(0,360,7.5)); l=np.c_[3*np.cos(t),0*t,3*np.sin(t)]
    A,i,j=malla(lambda x,z:x<99,h,-1.,(-10,10,-10,10)); M=C.L((A,i,j),(A,i,j)); F=Blazo(A,l)*h*h
    k2=4*9/(36+4);k=math.sqrt(k2); print('dL sim nH',-F@np.linalg.solve(M,F)*1e9,'imagen',-MU*3*((2/k-k)*ellipk(k2)-2/k*ellipe(k2))*1e9)
    C=Caso(); t0=time.time(); C.respuesta(0,[l]); print('t',time.time()-t0,'celdas',len(C.bl),[len(x[0]) for x in C.st])
