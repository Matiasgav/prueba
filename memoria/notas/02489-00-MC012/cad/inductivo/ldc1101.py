"""LDC1101 con una sola bobina (abanico de 30° a 143°, 12 vueltas): error de velocidad por resolución (modo LHR, reloj de 16 MHz, 4 MHz de sensor) y por corrimiento lateral. Lee una_*.npz"""
import numpy as np
z=[np.load(f'una_{p}.npz') for p in range(4)]; Q=z[0]['Q']; L=[a['L'][:,2] for a in z]; s=np.gradient(L[0],Q)/L[0]
for nom,q,w in(('3 mm',5,124),('10 mm',-25,212)):
    k=abs(np.interp(q,Q[::-1],s[::-1]))/2; T=np.radians(10)/w; b=[]
    for m in range(3,20):
        N=T*16e6/m-55; sg=4/N/k/np.sqrt(12); x=np.arange(m)*10/m; b.append((100*sg/np.sqrt(((x-x.mean())**2).sum()),m,1e-3*m/T))
    e=min(b); print(nom,'10° duran %.2f ms; mejor caso: %d lecturas, error de velocidad por resolución (1 sigma) %.1f %%'%(T*1e3,e[1],e[0]))
d=(L[1]-L[0])/np.gradient(L[0],Q); print('0,05 mm de costado = grados',np.round(d,1)); print('0,01 mm durante 10° = %% de velocidad: %.0f a %.0f'%(abs(d).min()/5*10,abs(d).max()/5*10)); print('0,05 mm fijo: %.0f %%'%(100*abs(np.gradient(d,Q)).max()))
