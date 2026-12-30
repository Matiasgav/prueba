"""Cuánto amplifica el ruido de cada lectura (0,12 grados a 3 mm y 0,17 a 10 mm) el ajuste de una recta o de una parábola, según el tramo de giro."""
import numpy as np
c=259.4e-6
for nm,base10,w,vs in(('3 mm',None,124,(20,30)),('10 mm',None,212,(20,30,40,60))):
    for g in vs:
        m=int(np.radians(g)/w/c); t=np.arange(m)*np.degrees(w*c); t=t-t[-1]
        A=np.c_[np.ones(m),t]; B=np.c_[A,t*t]; f=lambda M:np.sqrt(np.linalg.inv(M.T@M)[1,1])
        print(nm,g,'lecturas',m,'recta',round(f(A)*100,2),'parábola en el golpe',round(f(B)*100,2),'(% por grado de ruido)')
