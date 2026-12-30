"""¿Cuál es la presión más baja que la escala todavía distingue?  Índice con filtro (dB) para sensores de 60, 200 y 500 g, y tiempo en el aire sin filtro; base y variantes.
Límite: la presión más alta p tal que toda presión menor queda dentro de la dispersión, es decir min(variantes en p_i) > max(variantes en p_i+1) deja de cumplirse."""
import glob,json,os,numpy as np,filtro as Q,verificacion as V,escala as X,resorte as S
def adxl372(a,rng,fs=1e6):    # antialias de 4 polos en 3,2 kHz, 6,4 kHz de muestreo, 0,1 g por cuenta; ruido 5 mg/raíz(Hz) SUPUESTO; recorta en +-200 g antes del filtro
    from scipy.signal import butter,sosfilt,sosfiltfilt
    k=(np.arange(int(len(a)*6400/fs))*fs/6400+rng.uniform(0,fs/6400)).astype(int); y=sosfilt(butter(4,3200,fs=fs,output='sos'),np.clip(a/9.81,-200,200))[k[k<len(a)]]
    y=np.clip(np.round((y+rng.normal(0,5e-3*3200**.5,len(y)))/.1)*.1,-204,204); z=np.r_[np.zeros(64),y,np.zeros(64)]; q=sosfiltfilt(butter(4,(1000,3000),'band',fs=6400,output='sos'),z); return (q*q).sum()/6400
def tabla(h):
    R={}
    for f in sorted(glob.glob(V.D+'/datos/p*__*.npz'))+sorted(glob.glob(V.D+'/datos/muy_floja_juego__*.npz')):
        n,v=os.path.basename(f)[:-4].split('__')
        if v=='fuerte': continue
        E=float(np.load(f)['E']); a,_=Q.montaje(n,v,h,'filtro')
        for g in(60,200,500): y,_p=Q.leer(a,g,8e3); R.setdefault(('filtro %d g'%g),{}).setdefault(n,{})[v]=10*Q.ind(y,E)
        R.setdefault('pico filtro',{}).setdefault(n,{})[v]=float(_p)
        w=[10*np.log10(adxl372(a,np.random.default_rng(i))/(E/5e-3)) for i in range(8)]; R.setdefault('ADXL372',{}).setdefault(n,{}).update({v:float(np.mean(w)),v+'-':float(min(w)),v+'+':float(max(w))}); R.setdefault('separado %, con filtro',{}).setdefault(n,{})[v]=float((_<=0).mean()*100)
        a,fc=Q.montaje(n,v,h,'rigido',2.,0,0,5e-3); R.setdefault('sin filtro 2 g',{}).setdefault(n,{})[v]=X.med(a,fc,2e-3,S.fuerza(h),500,24e3,E,125e-6,np.random.default_rng(3))['vuelo_leido']
    return R
if __name__=='__main__':
    J={}
    for h in(3,10):
        R=tabla(h); J[h]=R
        for k,q in R.items(): print(f'== {k}, {h} mm'); print('  '.join(f"{n.replace('muy_floja_juego','juego50um')}:{c['base']:.1f}"+(f"[{min(c.values()):.1f},{max(c.values()):.1f}]" if len(c)>=3 else '') for n,c in sorted(q.items(),key=lambda z:('' if z[0][0]=='m' else z[0]))))
    json.dump(J,open(V.D+'/escala_suelta.json','w'))
