"""Diseño con puente macizo de PEEK y sensor en el brazo: verificación con el resorte ondulado real, tolerancias, y efecto de la distancia al golpe.
Uso: puente.py diseno | tolerancias | distancia   -> puente_<..>.json.   Golpes: cuna_ondulado.py. Lectura: energía entre 1 y 2 kHz, en dB."""
import os,glob,re
from requisito import *
MA=json.load(open(V.D+'/../cad/masas.json')); PU=json.load(open(V.D+'/../cad/puente.json')); MQ,MT=MA['Meq_g'],MA['mt_mg']/1e3; BL=(1000,2000); ETA=.03; TOPE=.05
kh=lambda H:float(np.interp(H,[3,5,6.5,8,10],[PU['k_altura'][z] for z in('3','5','6.5','8','10')]))
def existe(E,p,s): return os.path.exists(f'{V.D}/datos/o{E:g}/p{p:.3f}_{s}__base.npz')
def punto(d,H,E,M=1.,k=1.,eta=ETA,mt=1.,F0=None,G=200):
    a,fc,_=dos(d,H,MT*mt,MQ*M,kh(H)*k,eta,F0); y,pk=Q.leer(a,G,3.2e3); q=(fc<=0).mean()*100; return float(q),float(fc.min()),float(pk),float(10*Q.ind(y,E*1e-3,b=BL)),float(fc.max())
AL={2.5:(3,),5.8:(3,10),8.2:(5,10),16.9:(10,)}
if __name__=='__main__':
    R={}; q=sys.argv[1]
    if q=='diseno':
        for E,hs in AL.items():
            for H in hs:
                for p in(.035,.1,.14,.2,.355,.68):
                    z=[punto(V.onda(f'o{E:g}/p{p:.3f}_{s}','base',H),H,E) for s in 'ce' if existe(E,p,s)]
                    if z: z=np.array(z); R[f'{E}|{H}|{p}']=z.tolist(); print(f'{E:4} mJ {H:2d} mm {p:.3f} MPa ({len(z)}) aire {z[:,0].max():5.1f}%  Fmin {z[:,1].min():.2f} N  Fmáx {z[:,4].max():.0f} N  pico {z[:,2].max():4.0f} g  lectura {z[:,3].min():6.1f} a {z[:,3].max():6.1f} dB',flush=True)
    if q=='tolerancias':
        c=[(E,H,p,s) for E,H in((5.8,3),(5.8,10)) for p in(.14,.68) for s in 'ce']; b={t:punto(V.onda(f'o{t[0]:g}/p{t[2]:.3f}_{t[3]}','base',t[1]),t[1],t[0]) for t in c}
        for nom,k in {'puente -15 %':dict(k=.85),'puente +15 %':dict(k=1.15),'puente -30 %':dict(k=.7),'puente +30 %':dict(k=1.3),'pérdida 1 %':dict(eta=.01),'pérdida 10 %':dict(eta=.1),'masa +10 %':dict(M=1.1),'masa -10 %':dict(M=.9),'punta +30 %':dict(mt=1.3),'fuerza 3 N':dict(F0=3.),'fuerza 4,5 N':dict(F0=4.5)}.items():
            z=[(punto(V.onda(f'o{t[0]:g}/p{t[2]:.3f}_{t[3]}','base',t[1]),t[1],t[0],**k),b[t]) for t in c]; d=[u[3]-v[3] for u,v in z]; R[nom]=dict(corrimiento=[min(d),max(d)],Fmin=min(u[1] for u,_ in z),aire=max(u[0] for u,_ in z)); print(f'{nom:14s} corre la lectura {min(d):+.1f} a {max(d):+.1f} dB; Fmin {R[nom]["Fmin"]:.2f} N; aire {R[nom]["aire"]:.1f} %',flush=True)
    if q=='distancia':
        for x in(12.5,15,17.5,20,25,30,40,50,60,70):
            r={}
            for p in(.035,.14,.355,.68):
                for s in 'ce':
                    z=np.load(f'{V.D}/datos/o5.8/p{p:.3f}_{s}__base.npz'); i=int(np.argmin(abs(z['d']-x))); d=dict(t=z['t'],w=z['w'][:,i:i+1],vw=z['vw'][:,i:i+1])
                    u=punto(d,6.5,5.8); r[f'{p}{s}']=[u[0],u[1],u[3],float(abs(z['w'][:,i]).max()*1e6)]
            R[x]=r; g=lambda p:[r[f'{p}{s}'][2] for s in 'ce']; dif=min(g(.14))-max(g(.68)); print(f'{x:5} mm  lectura 0,14: {min(g(.14)):.1f}..{max(g(.14)):.1f}  0,355: {min(g(.355)):.1f}..{max(g(.355)):.1f}  0,68: {min(g(.68)):.1f}..{max(g(.68)):.1f}  separación peor {dif:.1f} dB; dispersión por posición {max(abs(np.diff(g(p)))[0] for p in(.14,.355,.68)):.1f} dB  Fmin {min(v[1] for k,v in r.items() if k[:5]!="0.035"):.2f}  w {r["0.14e"][3]:.1f}/{r["0.68e"][3]:.1f} um',flush=True)
    if q=='pesado':            # sin filtro: punta de acero R 5 unida rígido a una masa m, apretada con F0; aire en % y energía 1-2 kHz
        for x in(17.5,30,50,70):
            for m,F0 in((4,5),(30,5),(100,5),(100,20)):
                r={}
                for p in(.14,.355,.68):
                    z=np.load(f'{V.D}/datos/o5.8/p{p:.3f}_e__base.npz'); i=int(np.argmin(abs(z['d']-x))); a,fc=Q._uno(z['t'],z['w'][:,i].astype(float),z['vw'][:,i].astype(float),1e-7,int(z['t'][-1]/1e-7),m*1e-3,0.,0.,0.,float(F0),.236,KC*math.sqrt(2.5)); r[p]=[float((fc<=0).mean()*100),float(fc.max())]
                R[f'{x}|{m}|{F0}']=r; print(f'a {x} mm, {m} g con {F0} N: en el aire',' / '.join(f'{r[p][0]:.1f}%' for p in r),'(0,14 / 0,355 / 0,68 MPa); Fmáx %.0f N'%max(v[1] for v in r.values()),flush=True)
    json.dump(R,open(f'{V.D}/puente_{q}.json','w'),indent=0)
