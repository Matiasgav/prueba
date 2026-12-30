"""Elementos finitos (gmsh y CalculiX): tetraedros cuadráticos.  fe.py lamina | brazo | lateral   [tamaño de malla]"""
import sys,os,subprocess,tempfile,math,json,numpy as np,cadquery as cq,gmsh; D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); import palpador as P,perfil as F
def malla(w,h,fino=None):
    f=tempfile.mktemp('.step'); cq.exporters.export(w,f); gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.model.occ.importShapes(f); gmsh.model.occ.synchronize(); o=gmsh.option.setNumber; o('Mesh.MeshSizeMax',h); o('Mesh.MeshSizeMin',h*.35); o('Mesh.MeshSizeFromCurvature',10); o('Mesh.ElementOrder',2); o('Mesh.HighOrderOptimize',1); o('Mesh.SecondOrderLinear',1)
    gmsh.model.mesh.generate(3); n,x,_=gmsh.model.mesh.getNodes(); et,_,en=gmsh.model.mesh.getElements(3); e=en[list(et).index(11)].reshape(-1,10)[:,[0,1,2,3,4,5,6,7,9,8]]; us=np.unique(e); m={int(a):i for i,a in enumerate(us)}; X=dict(zip(n.astype(int),x.reshape(-1,3))); X=np.array([X[int(a)] for a in us]); e=np.vectorize(lambda a:m[int(a)])(e); gmsh.finalize(); return X,e
def ccx(X,e,mats,sets,pasos,extra='',el=None):
    d=tempfile.mkdtemp(); s='*NODE,NSET=N\n'+''.join(f'{i+1},{a:.6f},{b:.6f},{c:.6f}\n' for i,(a,b,c) in enumerate(X))+'*ELEMENT,TYPE=C3D10,ELSET=E\n'+''.join(f'{i+1},'+','.join(str(v+1) for v in q)+'\n' for i,q in enumerate(e))
    for k,v in sets.items(): s+=f'*NSET,NSET={k}\n'+'\n'.join(str(i+1) for i in v)+'\n'
    if isinstance(mats,tuple): mats=[(np.arange(len(e)),*mats)]
    for i,(ie,E,nu,rho) in enumerate(mats): s+=f'*ELSET,ELSET=E{i}\n'+'\n'.join(str(v+1) for v in ie)+f'\n*MATERIAL,NAME=M{i}\n*ELASTIC\n{E},{nu}\n*DENSITY\n{rho:.4e}\n*SOLID SECTION,ELSET=E{i},MATERIAL=M{i}\n'
    s+=extra+pasos; open(d+'/a.inp','w').write(s); r=subprocess.run(['ccx','a'],cwd=d,capture_output=True,text=True,env={**os.environ,'OMP_NUM_THREADS':'1'}); return d,r.stdout
def dat(d): return open(d+'/a.dat').read()
def bloques(d):             # una matriz de desplazamientos por cada *NODE PRINT
    o=[];b=None
    for l in dat(d).split('\n'):
        if 'displacements' in l: b=[]; o.append(b)
        elif 'stresses' in l or 'forces' in l: b=None
        elif b is not None and len(l.split())==4: b.append([float(v) for v in l.split()[1:]])
    return [np.array(b) for b in o]
def despl(d,n):            # promedio de desplazamientos por paso, de *NODE PRINT,NSET=..
    o=[];b=None
    for l in dat(d).split('\n'):
        if 'displacements' in l: b=[]; o.append(b)
        elif 'stresses' in l or 'forces' in l: b=None
        elif b is not None and len(l.split())==4: b.append([float(v) for v in l.split()[1:]])
    return [np.array(b).mean(0) for b in o]
def tens(d):
    o=[];b=None
    for l in dat(d).split('\n'):
        if 'stresses' in l: b=[]; o.append(b)
        elif 'displacements' in l: b=None
        elif b is not None and len(l.split())==8: b.append([float(v) for v in l.split()])
    R=[]
    for b in o:
        b=np.array(b); s=b[:,2:]; R.append((b[:,0].astype(int)-1,np.sqrt(.5*((s[:,0]-s[:,1])**2+(s[:,1]-s[:,2])**2+(s[:,2]-s[:,0])**2)+3*(s[:,3:]**2).sum(1))))
    return R
def modos(d):
    o=[]
    for l in dat(d).split('\n'):
        q=l.split()
        if len(q)==5 and q[0].isdigit(): o.append(float(q[3]))
        elif 'P A R T I C' in l: break
    return o[:8]
if __name__=='__main__':
    q=sys.argv[1]; h=float(sys.argv[2])
    if q=='lamina':
        # la lámina con el botón, el marco, la placa y el sensor (como masa en la densidad de la placa); apretada bajo la brida
        w=P.lamina().union(P.boton()).union(P.marco()).union(P.placa()); X,e=malla(w,h); M=P.masas(); cz=X[e].mean(1)
        fij=np.where((X[:,0]>P.XB+P.CD)&(X[:,2]>P.ZL-1e-3)&(X[:,2]<P.ZL+P.TL+1e-3))[0]; z0=X[:,2].min(); pt=np.where(X[:,2]<z0+.03)[0]; n=len(pt); top=np.where((X[:,2]>P.ZL+P.TL+P.HM+P.HPL-1e-3)&(abs(X[:,0]-P.XB)<1.45)&(abs(X[:,1])<1.5))[0]
        ep=np.where(cz[:,2]>P.ZL+P.TL+P.HM)[0]; el_=np.where((cz[:,2]<=P.ZL+P.TL+P.HM))[0]; A=X[e[:,:4]]; V=lambda i:abs(np.einsum('ij,ij->i',np.cross(A[i,1]-A[i,0],A[i,2]-A[i,0]),A[i,3]-A[i,0])).sum()/6
        rp=(M['plataforma_mg']['placa']+M['plataforma_mg']['sensor']+10)*1e-9/V(ep); mats=[(el_,197e3,.3,7.8e-9),(ep,24e3,.2,rp)]
        pr='*NODE PRINT,NSET=PT\nU\n*NODE PRINT,NSET=TOP\nU\n*EL PRINT,ELSET=E\nS\n'; st=lambda i,v:'*STEP\n*STATIC\n*CLOAD,OP=NEW\nPT,%d,%g\n%s*END STEP\n'%(i,v/n,pr); S_=dict(FIJ=fij,PT=pt,TOP=top)
        d,o=ccx(X,e,mats,S_,st(3,1.)+st(1,1.)+st(2,1.),'*BOUNDARY\nFIJ,1,3\n')
        nt=len(top); b_=bloques(d); u=[(b_[2*i].mean(0),b_[2*i+1]) for i in range(3)]; a=u[0][0][2]; tp=u[0][1]; T=tens(d); el,s=T[0]; c=X[e].mean(1)[el]; lam=(c[:,2]>P.ZL-1e-3)&(c[:,2]<P.ZL+P.TL)
        Xt=X[top]; inc_=np.polyfit(Xt[:,0],tp[:,2],1)[0],np.polyfit(Xt[:,1],tp[:,2],1)[0]
        h2=tp[:,2].mean()/a; print('nodos',len(X),'k total %.2f N/mm; la plataforma se mueve %.3f de la punta (k araña %.1f, k patas %.1f)'%(1/a,h2,1/(a*(1-h2)),1/(a*h2)),'inclinación por N: %.4f %.4f grados'%tuple(np.degrees(inc_)),'desvío lateral de la punta por mm: x %.3f y %.3f'%(u[0][0][0]/a,u[0][0][1]/a),'k lateral de la punta: x %.0f, y %.0f N/mm'%(1/u[1][0][0],1/u[2][0][1]))
        if h==.3: json.dump(dict(k1=1/(a*(1-h2)),k2=1/(a*h2),ktot=1/a,MPa_por_N=float(s[lam].max()),MPa_vol=float(np.quantile(s[lam],.99)),incl=np.degrees(inc_).tolist()),open(D+'/lamina.json','w'))
        im=np.argsort(np.where(lam,s,0))[-3:]; print('  máximo en (x, y del botón):',(c[im]-np.array([P.XB,P.YB,P.ZL])).round(2).tolist())
        for F0 in(2.5,3.2,3.9,(P.F.HUND+P.F.ASOMA-.2)/a+3.5): print('  F=%.2f N: %.3f mm, máx %.0f MPa; superado en 1%% del volumen de la lámina %.0f'%(F0,F0*a,s[lam].max()*F0,np.quantile(s[lam],.99)*F0))
        d,o=ccx(X,e,mats,S_,'*STEP\n*FREQUENCY\n6\n*NODE PRINT,NSET=TOP\nU\n*END STEP\n','*BOUNDARY\nFIJ,1,3\nPT,1,3\n')
        for f_,m in zip(modos(d),bloques(d)): s_=abs(m).max(); print('   modo con la punta apoyada %.2f kHz'%(f_/1e3),'plataforma x y z',(m.mean(0)/s_).round(2),'dispersión z %.2f'%(np.ptp(m[:,2])/s_))
    else:
        P.TOL=.02; w=P.cuerpo(); rho=1.45e-6/w.val().Volume()      # la masa de placa, brida y tornillos, repartida
        X,e=malla(w,h); R=np.hypot(X[:,0],X[:,2]); o1=np.where((R<P.DP/2+.03)&(X[:,1]>0))[0]; o2=np.where((R<P.DP/2+.03)&(X[:,1]<0))[0]; N=len(X)
        ex=''.join(f'*NODE\n{N+1+2*k},0,{y},0\n{N+2+2*k},0,{y},0\n*RIGID BODY,NSET=O{k},REF NODE={N+1+2*k},ROT NODE={N+2+2*k}\n*BOUNDARY\n{N+1+2*k},1,3\n{N+2+2*k},1,1\n{N+2+2*k},3,3\n' for k,y in((0,4.8),(1,-4.8)))
        sets=dict(O0=o1,O1=o2)
        if q=='brazo':
            
            ce=lambda p,r:np.argsort(((X-np.array(p))**2).sum(1))[:r]; sets.update(CHIP=ce((P.XB+P.CD+P.CX,0,P.ZL),20),PUN=ce((P.XB,P.YB,P.ZL),20)); d,o=ccx(X,e,(71.7e3,.33,rho),sets,'*STEP\n*FREQUENCY\n6,1.\n*NODE PRINT,NSET=N\nU\n*END STEP\n',ex)
            bl=[];b=None
            for l in dat(d).split('\n'):
                if 'displacements' in l: b=[]; bl.append(b)
                elif b is not None and len(l.split())==4: b.append([float(v) for v in l.split()[1:]])
            for m,f_ in zip(bl,modos(d)):      # autovectores normalizados a la masa: la respuesta del sensor (normal a la placa) a una fuerza en la punta sale directa
                U=np.array(m); s=abs(U).max(); c=U[sets['CHIP']].mean(0); p_=U[sets['PUN']].mean(0); rig=.6/1.28e-6
                print('   %.1f kHz'%(f_/1e3),'chip x y z',(c/s).round(3),'punta',(p_/s).round(3),'máximo en',X[np.argmax((U**2).sum(1))%N].round(1),'| aporte con Q=30 frente al giro: fuerza z %.3f, fuerza y %.3f'%(30*abs(c[2]*p_[2])/rig,30*abs(c[2]*p_[1])/rig))
            print(o[-400:],dat(d)[:1500]) if '-v' in sys.argv else None; print('nodos',N,'modos elásticos del brazo sobre el perno, kHz',[round(v/1e3,1) for v in modos(d)])
        else:              # empujón lateral y frontal de 50 N en el patín, brazo a 10 mm; de costado lo guía la ranura del chasis
            t=F.giro(10); Y=F.rot(X[:,[0,2]],t); patin=np.where((Y[:,1]<Y[:,1].min()+1.2))[0]; dentro=np.where((X[:,1]<-P.AN+.02)&(Y[:,1]>-F.HP)&(Y[:,1]<-F.HP+.8))[0]
            lat=patin[X[patin,1]>P.AN-.02]; niz=np.where((abs(X[:,1])<2.)&(Y[:,0]<Y[:,0].min()+.8))[0]; sets.update(LAT=lat,GUIA=dentro,PAT=patin,NIZ=niz)
            pr='*EL PRINT,ELSET=E\nS\n*NODE PRINT,NSET=PAT\nU\n'; c,s_=math.cos(-t),math.sin(-t)
            for nom,ns,(fx,fy,fz),bc in(('de costado, 50 N en el patín','LAT',(0,-50,0),'GUIA,2,2\n'),('de frente, 50 N en la nariz','NIZ',(50,0,0),'PAT,3,3\n')):
                gx,gz=fx*c-fz*s_,fx*s_+fz*c; m=len(sets[ns]); d,o=ccx(X,e,(71.7e3,.33,3e-9),sets,'*STEP\n*STATIC\n*BOUNDARY\n'+bc+'*CLOAD\n'+''.join(f'{ns},{i},{v/m:g}\n' for i,v in((1,gx),(2,fy),(3,gz)) if v)+pr+'*END STEP\n',ex)
                el,sg=tens(d)[0]; cc=X[e].mean(1)[el]; far=np.hypot(cc[:,0],cc[:,2])>P.DP/2+.4; k=np.argmax(np.where(far,sg,0)); print(nom,{k:len(v) for k,v in sets.items()},'nodos cargados',m,'máx %.0f MPa en %s, 0,1%% del volumen %.0f'%(sg[k],cc[k].round(1),np.quantile(sg[far],.999)),'patín se mueve',despl(d,0)[0].round(3))
