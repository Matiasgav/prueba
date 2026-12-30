"""Escala de 0 (pierde contacto) a 100 (ajustada) contra la presión de asiento de la cuña (golpes de cuna_balancin.py ... escala).
Con el sensor fijo a la punta, F = m a + F0: en vuelo la lectura cae a un piso conocido, -F0/m. Se compara con el palpador con filtro.   -> escala.json"""
import json,glob,os,math,numpy as np,filtro as Q,verificacion as V,resorte as S; from scipy.signal import butter,sosfilt,sosfiltfilt; from scipy.stats import spearmanr
B=(1000,3000); FSS=100e3      # muestreo supuesto del sensor analógico
MONT=[('rigido_1g',1.,0.,0.),('flex_1g',.4,.6,8400.),('rigido_15g',1.5,0.,0.),('flex_15g',.7,.8,8400.),('rigido_2g',2.,0.,0.),('flex_2g',.9,1.1,8400.)]      # masa en la punta, resto del brazo (g), modo libre (Hz)
def med(a,fc,M,F0,G,BW,E,ruido,rng):
    y=sosfilt(butter(2,BW,fs=1e6,output='sos'),a)/9.81; k=np.arange(0,len(y),int(1e6/FSS)); y=np.clip(y[k]+rng.normal(0,ruido*math.sqrt(FSS/2),len(k)),-G,G); piso=F0/M/9.81; e=math.sqrt(E/5e-3)
    o=dict(vuelo_real=float((fc<=0).mean()*100)); lp=lambda f:sosfiltfilt(butter(2,f,fs=FSS,output='sos'),y)
    o['vuelo_leido']=float((lp(10e3)<-.8*piso).mean()*100)
    for f in(3e3,5e3,10e3): o[f'desc{int(f/1e3)}']=float(-lp(f).min()/piso/e)
    o['rms5']=float(20*np.log10(np.sqrt(np.mean(lp(5e3)**2))/e)); z=np.r_[np.zeros(400),y,np.zeros(400)]
    for b in((500,1500),(1000,3000),(3000,6000),(8000,20000)): q=sosfiltfilt(butter(4,b,'band',fs=FSS,output='sos'),z); o['b%g_%g'%(b[0]/1e3,b[1]/1e3)]=float(10*np.log10((q*q).sum()/FSS/(E/5e-3)))
    o['cociente']=o['b1_3']-o['b8_20']; return o
def todo(hs=(3,10)):
    R=[]; rng=np.random.default_rng(3)
    for f in sorted(glob.glob(V.D+'/datos/p*__*.npz')):
        n,v=os.path.basename(f)[:-4].split('__'); E=float(np.load(f)['E'])
        for h in hs:
            F0=S.fuerza(h)
            for nom,mp,Mb,fb in MONT:
                a,fc=Q.montaje(n,v,h,'rigido',mp,Mb,fb,5e-3); R.append(dict(p=float(n[1:]),v=v,h=h,mont=nom,fmax=float(fc.max()),**med(a,fc,(mp+Mb)*1e-3,F0,500,24e3,E,125e-6,rng)))
            c=V.caso(n,v,h); R.append(dict(p=float(n[1:]),v=v,h=h,mont='filtro',vuelo_real=c['sep'],idx=10*c['indice']))
    json.dump(R,open(V.D+'/escala.json','w')); return R
if __name__=='__main__':
    R=todo(); print(len(R),'casos')
    for mt in [m[0] for m in MONT]+['filtro']:
        for h in(3,10):
            q=[r for r in R if r['mont']==mt and r['h']==h]; P=sorted({r['p'] for r in q}); K=[k for k in q[0] if k not in('p','v','h','mont')]; print('==',mt,h,'mm'); print('  MPa  '+' '.join(f'{k:>12s}' for k in K))
            for p in P: print('%5.2f  '%p+' '.join('%5.2f~%-6.2f'%(min(x),max(x)) if len(x:=[r[k] for r in q if r['p']==p])>1 else '%12.1f'%x[0] for k in K))
            print('  orden '+' '.join('%12.2f'%spearmanr([r['p'] for r in q],[r[k] for r in q])[0] for k in K))
