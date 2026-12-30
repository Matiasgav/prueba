import numpy as np
# Ruido de la velocidad justo al golpear (parábola) y media (recta): ruido_golpe.py
z=[np.log(np.load(f'rea_{p}.npz')['L']+np.load('rea_0.npz')['La']) for p in range(5)]; d=np.load('rea_0.npz'); Q=d['Q']; L=d['L']+d['La']; N=['-3..43','47..143']
print('vueltas',d['n'],'L uH',(L.mean(0)*1e6).round(2))
for i,j in((0,1),):
    n=z[0][:,[i,j]]; s=np.gradient(n,Q,axis=0); gg=(z[1]-z[0])[:,[i,j]]/.05
    J=np.stack([s,gg],-1); W=np.linalg.inv(J)[:,0]      # q = W . ln L, elimina la separación
    e=lambda k:(W*(z[k]-z[0])[:,[i,j]]).sum(1); v=lambda e:(abs(np.diff(e))/8*100).max()
    print(N[i],N[j],'pend %/°',(s*100).round(2).T.tolist()); print('   lat .05:',e(1).round(3),' .15: ang %.2f vel %.1f%%'%(abs(e(2)).max(),v(e(2))),'| eje .02 x %.2f° %.1f%%  z %.2f° %.1f%%'%(abs(e(3)).max(),v(e(3)),abs(e(4)).max(),v(e(4))),'| en movimiento .01 en 10°: %.1f%%'%(max(abs(e(3)).max(),abs(e(4)).max())*5))
    for nom,q,w in(('3 mm',5,124),('10 mm',-25,212)):
        k=2/np.linalg.norm([np.interp(q,Q[::-1],W[::-1,c]) for c in(0,1)])/2/2      # por grado; frecuencia = L/2
        for vv in(10,20):
            T=np.radians(vv)/w; b=min((100*4/(T*16e6/m-55)/k/12**.5/np.sqrt((((np.arange(m)-(m-1)/2)*vv/m)**2).sum()),m) for m in range(3,20)); print('     ',nom,vv,'°: %.1f%% con %d'%b,end='')
    print(); c=259.4e-6; print('  RCOUNT 0x100:',*['%s, 20 grados: %d lecturas, ruido %.1f %%'%(nm,(m:=int(np.radians(20)/w/c)),4*100/(4096)/(2/np.linalg.norm([np.interp(q,Q[::-1],W[::-1,e]) for e in(0,1)])/4)/12**.5/(np.sqrt((((np.arange(m)-(m-1)/2)*np.degrees(w*c))**2).sum()))) for nm,q,w in(('3 mm',8,124),('5 mm',0,147),('8 mm',-12,185),('10 mm',-21,212))])
t0,t1=[(5.1e-4,7.2e-4),(7.2e-4,5.1e-4),(6.5e-4,2.8e-4)],[(3.8e-4,5.5e-4),(5.5e-4,3.9e-4),(4.9e-4,2e-4)]; n=z[0]; s=np.gradient(n,Q,axis=0); W=np.linalg.inv(np.stack([s,(z[1]-z[0])/.05],-1))[:,0]
for nom,tt,dt,sg in(('70',t0,50,1),('50',[(a*.6,b*.6) for a,b in t0],30,1),('-20',t1,40,-1)):
    t=np.c_[[np.interp(Q,[-30,9,33],[tt[2][i],tt[1][i],tt[0][i]]) for i in(0,1)]].T*sg
    r=[]
    for a in(-1,0,1):
        for b in(-1,0,1): e=(W*(t+np.array([a,b])*30e-6*dt)).sum(1); f=e-e[0]; r.append((abs(e).max(),(abs(np.diff(e))/8*100).max(),(abs(e[2:]-e[:-2])/16*100).max()))
    print(nom,'°C sin corregir: peor ángulo %.2f, velocidad en 10° %.1f %%, en 20° %.1f %%'%tuple(np.max(r,0)))
