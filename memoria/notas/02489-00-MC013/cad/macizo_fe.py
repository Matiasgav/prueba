"""Brazo macizo por elementos finitos (PEEK 4000 MPa; la resina y la placa se toman como PEEK).  macizo_fe.py lengueta | modos | cargas | tope  tamaño"""
import sys,math,json,numpy as np,macizo as M,perfil as F,palpador as P,fe
from fe import malla,ccx,bloques,tens,modos,dat
q,h=sys.argv[1],float(sys.argv[2]); P.TOL=.02; E_=float(sys.argv[3]) if len(sys.argv)>3 else 4000.; w=M.cuerpo().union(M.resina().union(M.placa()).union(M.chip())).union(M.punta()); ZT=M.F.CT[1]-1.5
X,e=malla(w,h); c=X[e].mean(1); esf=np.where((np.hypot(c[:,0]-M.XB,c[:,2]-F.CT[1])<F.R)&(c[:,1]>M.YP0)&(c[:,1]<M.YP1))[0]; pk=np.setdiff1d(np.arange(len(e)),esf)
v=X[e[:,:4]]; vol=abs(np.einsum('ij,ij->i',np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),v[:,3]-v[:,0]))/6; m_=M.masas()['gira_g']*1e-6; rho=(m_-vol[esf].sum()*3.2e-9)/vol[pk].sum(); mats=[(esf,3e5,.27,3.2e-9),(pk,E_,.38,rho)]
R=np.hypot(X[:,0],X[:,2]); N=len(X); o=[np.where((R<M.DP/2+.05)&(s*X[:,1]>0))[0] for s in(1,-1)]
hub=lambda gira:''.join(f'*NODE\n{N+1+2*k},0,{y},0\n{N+2+2*k},0,{y},0\n*RIGID BODY,NSET=O{k},REF NODE={N+1+2*k},ROT NODE={N+2+2*k}\n*BOUNDARY\n{N+1+2*k},1,3\n{N+2+2*k},1,{1 if gira else 3}\n'+(f'{N+2+2*k},3,3\n' if gira else '') for k,y in((0,4.8),(1,-4.8)))
sets=dict(O0=o[0],O1=o[1]); ce=lambda p,n:np.argsort(((X-np.array(p))**2).sum(1))[:n]; pun=np.where(X[:,2]<X[:,2].min()+.04)[0]; chip=ce((M.PX0+2.85,M.YC1-1.95,M.ZC+2.8),30); sets.update(PUN=pun,CHIP=chip)
def frec(d):
    o=[]
    for l in dat(d).split('\n'):
        q=l.split()
        if len(q)==5 and q[0].isdigit(): o.append(float(q[3]))
        elif 'P A R T I C' in l: break
    return o
lib=np.hypot(c[:,0],c[:,2])>M.DP/2+.6
if q in('lengueta','cargas'):
    cuerpo=np.where((X[:,2]>M.ZC+.5)&(X[:,0]<-12))[0]; pr='*NODE PRINT,NSET=PUN\nU\n*EL PRINT,ELSET=E\nS\n'
    if q=='lengueta':      # sensor fijo: rigidez entre la punta y el cuerpo
        sets['FIJ']=cuerpo; d,s=ccx(X,e,mats,sets,''.join('*STEP\n*STATIC\n*CLOAD,OP=NEW\nPUN,%d,%g\n%s*END STEP\n'%(i,1/len(pun),pr) for i in(3,1,2)),'*BOUNDARY\nFIJ,1,3\n'); u=np.array([b.mean(0) for b in bloques(d)]); T=tens(d); C=np.array([[u[1][0],u[0][0]],[u[1][2],u[0][2]]]); kh={}
        for z in(3,5,6.5,8,10): t=F.giro(z); n=np.array([math.sin(t),math.cos(t)]); kh[z]=float(1/(n@C@n))
        print('nodos',N,'k vertical %.0f, a lo largo %.0f, de costado %.0f N/mm'%(1/u[0][2],1/u[1][0],1/u[2][1]),'| k por altura',{a:round(b) for a,b in kh.items()})
        sg=[max(float(np.quantile(t[1][np.isin(t[0],pk)],.9995)),0) for t in T]; print('MPa por N (z, x, y)',np.round(sg,2)); E1=17.7*M.masas()['Meq_g']/1.8; k=1/u[0][2]; Fc=math.sqrt(2*E1*k); print('caída de 1 m: %.0f mJ, %.0f N, %.0f MPa, se hunde %.2f mm; con 4 N %.1f MPa'%(E1,Fc,Fc*sg[0],Fc/k,4*sg[0]))
        json.dump(dict(k_altura=kh,k=k,MPa_por_N=sg),open(P.D+'/macizo_k.json','w'))
    else:
        for nom,ns,f,bc in(('50 N de costado abajo',ce((M.XB,5.2,M.ZF+1.5),40),(0,-50,0),None),('50 N de frente en la nariz',ce((-21.6,0,-5.),60),(50,0,0),None)):
            t=F.giro(10.); Y=F.rot(X[:,[0,2]],t); sets['CAR']=ns; sets['GUIA']=np.where((X[:,1]<-M.AN+.02)&(Y[:,1]>-F.HP)&(Y[:,1]<-F.HP+.8))[0]; sets['PAT']=ce((M.XB+4,0,M.ZF+1.5),40)
            d,s=ccx(X,e,mats,sets,'*STEP\n*STATIC\n*BOUNDARY\n'+('GUIA,2,2\n' if f[1] else 'PAT,3,3\n')+'*CLOAD\n'+''.join(f'CAR,{i+1},{a/len(ns)}\n' for i,a in enumerate(f) if a)+pr+'*END STEP\n',hub(1)); el,sg=tens(d)[0]; k=np.argmax(np.where(lib[el],sg,0)); print(nom,'99,95 %% %.0f MPa, máx %.0f en %s; punta se mueve %s'%(np.quantile(sg[lib[el]],.9995),sg[k],c[el][k].round(1),bloques(d)[0].mean(0).round(2)))
elif q=='modos':
    fe.modos_n=24; d,s=ccx(X,e,mats,sets,'*STEP\n*FREQUENCY\n24,1.\n*NODE PRINT,NSET=N\nU\n*END STEP\n',hub(1)); J=M.masas()['J']; rig=16.6*17.5/J/1e-6*1e-0
    B=bloques(d); fr=frec(d)[:len(B)]; np.savez(P.D+'/macizo_modos_%g_%g_%g.npz'%(M.LEN,M.EL,E_),f=np.r_[0,fr],pun=np.array([[-X[pun,2].mean(),0,X[pun,0].mean()]]+[list(b[pun].mean(0)*math.sqrt(J*1e-6)) for b in B])/math.sqrt(J*1e-6),chip=np.array([[-X[chip,2].mean(),0,X[chip,0].mean()]]+[list(b[chip].mean(0)*math.sqrt(J*1e-6)) for b in B])/math.sqrt(J*1e-6))
    for f_,b in list(zip(fr,B))[:8]: c_=b[chip].mean(0); p=b[pun].mean(0); print('%.1f kHz: sensor (x y z) %s, punta %s | respuesta del sensor en z a fuerza z en la punta: %.3g'%(f_/1e3,(c_/abs(b).max()).round(2),(p/abs(b).max()).round(2),c_[2]*p[2]))
    print('giro rígido: %.3g'%(abs(X[chip,0].mean())*abs(M.XB)/(J*1e-6)))      # 1/t
elif q=='tope':            # frenado contra el perno de tope: carga de inercia de giro, apoyado en la cara radial del alojamiento, a los dos lados del tornillo; se escala hasta la energía del resorte
    ua=M.UA; u_=np.array(M.pol(1,ua)); tg=np.array([-math.sin(ua),math.cos(ua)]); W=X[:,[0,2]]; mn=np.zeros(N); np.add.at(mn,e[:,4:],np.where(np.isin(np.arange(len(e)),esf),3.2e-9,rho)[:,None]*vol[:,None]/6)
    f=mn[:,None]*np.c_[-X[:,2],0*R,X[:,0]]*1e9; tgl=1; AT_=math.pi*1.57**2/4*1.07
    for d_,En in ((10.,37.6),(5.,19.7),(3.,11.9)):
        RT=float(F.rot((M.XT,M.ZP(d_)),-F.giro(d_))@u_); ap=np.where((abs(W@tg)<.09)&(abs(W@u_-RT)<.45)&(X[:,1]<M.YL+.01))[0]; sets['AP']=ap
        ex=hub(1)+f'*TRANSFORM,NSET=AP,TYPE=R\n{tg[0]},0,{tg[1]},0,1,0\n*BOUNDARY\nAP,1,1\n'
        d,s=ccx(X,e,mats,sets,'*STEP\n*STATIC\n*CLOAD\n'+''.join(f'{i+1},{j+1},{f[i,j]:.5e}\n' for i in np.where(mn>0)[0] if i not in set(ap) for j in(0,2))+'*NODE PRINT,NSET=N,GLOBAL=YES\nU\n*EL PRINT,ELSET=E\nS\n*END STEP\n',ex); u=bloques(d)[0][:N]; U=abs(.5*(np.delete(f,ap,0)*np.delete(u,ap,0)).sum()); Fa=abs((mn*R*R).sum()*1e9/RT); kp=1/(1/3.7e4+1/1.5e4); el,sg=tens(d)[0]; s0=np.quantile(sg[lib[el]],.9995)
        k=math.sqrt(En/(U+.5*Fa**2/kp)); b=abs(M.YL-(-M.AN))-M.DS-.24; print('de 0 a %g mm, %.1f mJ, radio %.1f: fuerza %.0f N; brazo 99,95 %% %.0f MPa (99,5 %% %.0f, máx %.0f en %s); tornillo %.0f MPa; perno %.0f MPa; apoyo medio %.0f MPa; nodos %d, y de %.1f a %.1f'%(d_,En,RT,k*Fa,k*s0,k*np.quantile(sg[lib[el]],.995),k*sg[lib[el]].max(),c[el][np.argmax(np.where(lib[el],sg,0))].round(1),k*Fa/AT_,k*Fa/2*(b/4+M.DS/2)/(math.pi*27/32*(1-16*M.DS/(3*math.pi*M.DT*2)*.5)),k*Fa/(b*.9),len(ap),X[ap,1].min(),X[ap,1].max()),flush=True)
