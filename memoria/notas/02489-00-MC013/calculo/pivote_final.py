"""Pivote con cartucho, ADXL1004 y conversor ADS7056: verificación en el tiempo con la rigidez y las masas del modelo 3D.  Uso: pivote_final.py despegue|lectura  (roce del perno en N, medido en la punta; usa las funciones de transitorio.py)"""
import sys,io,contextlib,json; modo=sys.argv[1]; sys.argv=['x','nada']
with contextlib.redirect_stdout(io.StringIO()): from transitorio import *
C=V.D+'/../cad/'; ma=json.load(open(C+'masas.json')); pu=json.load(open(C+'puente.json')); MM,MP=ma['Meq_g'],ma['mt_mg']*1e-3; KH={float(a):b for a,b in pu['k_altura'].items()}; X={3:17.5,10:22.}; B=((1000,3000),(3500,6000)); R={}
if modo=='despegue':
    for h,E,ps in((3,5.8,(.10,.14,.355,.68)),(3,8.2,(.10,.14,.68)),(10,5.8,(.10,.14,.68))):
        for p in ps:
            try: d=V.onda(f'o{E:g}/p{p:.3f}_c','base',h)
            except Exception as e: print('sin datos',h,E,p,repr(e)[:60]); continue
            a,f=corre(d,MP,MM,KH[h],ETA,S.fuerza(h)); R[f'{h}|{E}|{p}']=l=(float((f<=0).mean()*100),float(f.min()),float(abs(a).max()/9.81)); print(f'{h} mm, {E} mJ, {p} MPa: aire {l[0]:.1f} %, fuerza mínima {l[1]:.2f} N, pico {l[2]:.0f} g',flush=True)
else:                          # lectura: error por golpe con ruido, cuentas y resonancia del sensor, y corrimiento por el roce del perno (N en la punta)
    SN=dict(fs=200e3,fp=30e3,np=2,ru=190e-6,G=500,q=3300/2**14/2.64,fr=45e3); rng=np.random.default_rng(3); print('cuenta del conversor %.3f g'%SN['q'])
    for h in((3,10) if len(sys.argv)<9 else ()):
        for p in(.14,.68):
            d=V.onda(f'o5.8/p{p:.3f}_c','base',h); F0=S.fuerza(h); f1,W=fft(acel(d,3000)); l=[]
            for Ff in(0.,.02,.04,.1):
                a,_=corre(d,MP,MM,KH[h],ETA,F0,Ff); o={b:[] for b in B}; n=[]
                for _ in range(10):
                    t,y=leida(a,SN,rng); N=2**15; ff=np.fft.rfftfreq(N,1/SN['fs']); sg=1/TAU; Y=np.fft.rfft(np.r_[y*9.81*np.exp(-t/TAU),np.zeros(N-len(y))])/SN['fs']; T_=T(np.maximum(ff,1),h,M=MM,k=KH[h],eta=ETA,sg=sg); sc=(sg+2j*np.pi*ff)/2/np.pi/1j; pol=butter(2,30e3,analog=True,output='zpk'); H=np.prod([1/(1j*sc-r) for r in pol[1]],0)*pol[2]/(1-(sc/45e3)**2+1j*sc/45e3/5)
                    for b in B: o[b].append(10*math.log10(en(ff,Y/H/T_,b)/en(f1,W,b)))
                l.append({str(b):(round(float(np.mean(v)),2),round(float(np.std(v)),2)) for b,v in o.items()})
            R[f'{h}|{p}']=l+[{str(b):float(10*math.log10(en(f1,W,b))) for b in B}]; print(h,'mm',p,'MPa: sin roce',l[0],'| roce 0,02',l[1],'| 0,04',l[2],'| 0,1',l[3],'| nivel real dB',{k:round(v,1) for k,v in R[f'{h}|{p}'][-1].items()},flush=True)
json.dump(R,open(V.D+f'/pivote_{modo}.json','w'),indent=0)
