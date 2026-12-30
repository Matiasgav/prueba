"""Verificaciones del modelo 3D. Uso: verificar.py giro i k | encierro
giro: choques en 16 posiciones entre retraído y tope (reparto i de k). encierro: corre cada pieza en las seis direcciones hasta que otra pieza maciza la frena."""
import sys,itertools,numpy as np,palpador as P,perfil as F
def vol(a,b): return sum(z.Volume() for u in a.solids().vals() for w in b.solids().vals() for z in u.intersect(w).Solids())
if __name__=='__main__':
    if sys.argv[1]=='giro':
        i,k=int(sys.argv[2]),int(sys.argv[3])
        for t in np.linspace(F.TR,F.TB,16)[i::k]: print('%.1f°'%np.degrees(t),P.choques(P.partes(t,True)) or 'sin choques',flush=True)
    else:
        for nom,t in(('retraído',F.TR),('10 mm',F.giro(10))):
            ps={k[5:]:w for k,(w,_) in P.partes(t,True).items()}; ps['pared del robot']=P.caja(-60,60,7.,12,-20,30); ps['balancín']=P.caja(P.X0-3.4,P.X0,-7,7,P.Z0,P.Z1)
            for n in('perno','resorte','brazo','boton','lamina','brida','grapa','placa'):
                o=[]
                for d,v in(('+x',(1,0,0)),('-x',(-1,0,0)),('+y',(0,1,0)),('-y',(0,-1,0)),('+z',(0,0,1)),('-z',(0,0,-1))):
                    for L in(.3,.7,1.5):
                        w=ps[n].translate(tuple(L*c for c in v)); f=[m for m in ps if m!=n and m!='flexible' and not(n=='boton' and m=='lamina') and vol(w,ps[m])>5e-3]      # el botón, sin contar la soldadura
                        if f: o.append(f'{d} {L}: {"+".join(f)}'); break
                    else: o.append(f'{d} LIBRE')
                print(nom,n,'|',' ; '.join(o),flush=True)
