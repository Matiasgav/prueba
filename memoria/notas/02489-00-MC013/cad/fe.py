"""Elementos finitos (gmsh y CalculiX): tetraedros cuadráticos.  fe.py puente | brazo | lateral   [tamaño de malla]"""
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
    if q=='puente':
        # puente de PEEK con el botón de acero; las puntas, apretadas entre el piso del brazo y la tapa
        E_,b_=(float(sys.argv[3]),float(sys.argv[4])) if len(sys.argv)>4 else (4000.,P.BPU); P.BPU=b_; w=P.puente().union(P.boton()); X,e=malla(w,h); c=X[e].mean(1); r_=np.hypot(c[:,0]-P.XB,c[:,1]); ac=np.where((c[:,2]<P.ZP)|(r_<.5+np.clip((c[:,2]-P.ZTA+.33)/.33,0,1)*.3))[0]; pk=np.setdiff1d(np.arange(len(e)),ac)
        fij=np.where((abs(X[:,1])>P.LP-1e-3)&((abs(X[:,2]-P.ZP)<1e-3)|(abs(X[:,2]-P.ZTA)<1e-3)))[0]; z0=X[:,2].min(); pt=np.where(X[:,2]<z0+.03)[0]; n=len(pt)
        pr='*NODE PRINT,NSET=PT\nU\n*EL PRINT,ELSET=E\nS\n'; st=lambda i,v:'*STEP\n*STATIC\n*CLOAD,OP=NEW\nPT,%d,%g\n%s*END STEP\n'%(i,v/n,pr)
        d,o=ccx(X,e,[(ac,200e3,.3,7.7e-9),(pk,E_,.38,1.3e-9)],dict(FIJ=fij,PT=pt),st(3,1.)+st(1,1.)+st(2,1.),'*BOUNDARY\nFIJ,1,3\n')
        u=bloques(d); C_=np.array([v.mean(0) for v in u]); T=tens(d); kz,kx,ky=1/C_[0,2],1/C_[1,0],1/C_[2,1]
        k_=lambda a:1/(math.cos(a)**2/kz+math.sin(a)**2/kx); print('E %.0f ancho %.1f nodos %d | k %.0f N/mm; lateral x %.0f y %.0f'%(E_,2*b_,len(X),kz,kx,ky),'| k en la normal de la cuña a 3, 6,5 y 10 mm:',[round(k_(F.giro(z))) for z in(3,6.5,10)])
        for nm,(el,sg) in zip(('eje','x','y'),T):
            m=np.isin(el,pk); a=np.isin(el,ac); print('  1 N en',nm,'PEEK máx %.2f MPa, 99,9 %% %.2f; acero %.1f'%(sg[m].max(),np.quantile(sg[m],.999),sg[a].max()),end=' |')
        F1=kz*P.GAP; print('\n  toca el tope con %.0f N: PEEK %.0f MPa; con 4 N %.1f MPa'%(F1,F1*np.quantile(T[0][1][np.isin(T[0][0],pk)],.999),4*np.quantile(T[0][1][np.isin(T[0][0],pk)],.999)))
        json.dump(dict(k=kz,kx=kx,ky=ky,k_altura={str(z):k_(F.giro(z)) for z in(3,5,6.5,8,10)},MPa_por_N=float(np.quantile(T[0][1][np.isin(T[0][0],pk)],.999)),tope_N=F1),open(D+'/puente.json','w')) if len(sys.argv)<=4 else None
    elif q=='talon':       # el brazo sale de golpe y el talón pega en el tornillo de regulación; perno fijo
        P.TOL=.02; w=P.cuerpo().intersect(P.caja(-9,9,-9,9,-9,9)); X,e=malla(w,h); Fz=float(sys.argv[3]); R=np.hypot(X[:,0],X[:,2]); o1=np.where(R<P.DP/2+.03)[0]; Y=F.rot(X[:,[0,2]],F.TB); ca=np.where((abs(Y[:,0]-P.TX-.02)<2e-3)&(abs(Y[:,1]-P.ZS)<.75)&(X[:,1]<-2.7))[0]; lej=np.where(X[:,0]<-8.99)[0]; c_,s_=math.cos(-F.TB),math.sin(-F.TB)
        d,o=ccx(X,e,(71.7e3,.33,2.81e-9),dict(PER=o1,CARA=ca,LEJ=lej),'*STEP\n*STATIC\n*CLOAD\nCARA,1,%g\nCARA,3,%g\n*NODE PRINT,NSET=CARA\nU\n*EL PRINT,ELSET=E\nS\n*END STEP\n'%(Fz*c_/len(ca),Fz*s_/len(ca)),'*BOUNDARY\nPER,1,3\nLEJ,1,3\n'); el,sg=tens(d)[0]; c=X[e].mean(1)[el]; far=np.hypot(c[:,0],c[:,2])>P.DP/2+.4; k=np.argmax(np.where(far,sg,0)); print('talón con %.0f N, nodos %d, cargados %d: máx %.0f MPa en %s; 99,9 %% %.0f; se mueve %.3f mm'%(Fz,len(X),len(ca),sg[k],c[k].round(1),np.quantile(sg[far],.999),np.linalg.norm(bloques(d)[0].mean(0))))
    elif q=='tapa':        # caída: el botón pasa la luz del tope y golpea la tapa con la cara del puente (el tetón queda 0,05 más abajo); la tapa, apoyada en los cuatro tornillos (sin contar la placa del sensor)
        EM=float(sys.argv[3]) if len(sys.argv)>3 else 71.7e3; P.HT=float(sys.argv[4]) if len(sys.argv)>4 else P.HT; X,e=malla(P.tapa(),h); tz=X[:,2]; fij=np.where((np.minimum.reduce([np.hypot(X[:,0]-P.XB-a,X[:,1]-b) for a in(-P.SX,P.SX) for b in(-P.SY,P.SY)])<1.5)&(tz>P.ZTA+P.HT-1e-3))[0]; pt=np.where((np.hypot(X[:,0]-P.XB,X[:,1])<P.RP)&(np.hypot(X[:,0]-P.XB,X[:,1])>.8)&(abs(tz-P.ZTA-P.GAP)<1e-3))[0]
        d,o=ccx(X,e,(EM,.3,2.81e-9),dict(FIJ=fij,PT=pt),'*STEP\n*STATIC\n*CLOAD\nPT,3,%g\n*NODE PRINT,NSET=PT\nU\n*EL PRINT,ELSET=E\nS\n*END STEP\n'%(1/len(pt)),'*BOUNDARY\nFIJ,1,3\n'); kt=1/(bloques(d)[0].mean(0)[2]+P.TP/(4000*math.pi*(P.RP**2-.8**2)));      # en serie, el PEEK aplastado entre la pestaña y la tapa
        sg=float(np.quantile(tens(d)[0][1],.999)); M=P.masas()['gira_g'] and json.load(open(D+'/masas.json'))['Meq_g']*1e-3; kp=json.load(open(D+'/puente.json'))['k']
        for H in(.3,1.,1.5): v=math.sqrt(2*9.81*H); Ec=.5*M*v*v*1e3; g=P.GAP; E1=.5*kp*g*g; x=(-kp*g+math.sqrt((kp*g)**2+2*(kp+kt)*max(Ec-E1,0)))/(kp+kt); Ft=kt*x; print('tapa %.0f N/mm; caída %.1f m: %.1f m/s, %.1f mJ, fuerza en el tope %.0f N, tapa %.0f MPa, PEEK bajo la pestaña %.0f, botón %.0f, por tornillo %.0f N'%(kt,H,v,Ec,Ft,Ft*sg,Ft/(math.pi*(P.RP**2-.8**2)),(Ft+kp*(g+x))/(math.pi*.36),Ft/4))
    else:
        P.TOL=.02; w=P.cuerpo(); w=w.union(P.tapa()).union(P.placa()); [w:=w.union(P.cz(P.XB+a,b,1.3,P.ZTA-.1,P.ZTA+.1)) for a in(-P.SX,P.SX) for b in(-P.SY,P.SY)]; rho=2.5e-6/w.val().Volume()      # la masa de todo lo que gira, repartida
        X,e=malla(w,h); R=np.hypot(X[:,0],X[:,2]); o1=np.where((R<P.DP/2+.03)&(X[:,1]>0))[0]; o2=np.where((R<P.DP/2+.03)&(X[:,1]<0))[0]; N=len(X)
        ex=''.join(f'*NODE\n{N+1+2*k},0,{y},0\n{N+2+2*k},0,{y},0\n*RIGID BODY,NSET=O{k},REF NODE={N+1+2*k},ROT NODE={N+2+2*k}\n*BOUNDARY\n{N+1+2*k},1,3\n{N+2+2*k},1,1\n{N+2+2*k},3,3\n' for k,y in((0,4.8),(1,-4.8)))
        sets=dict(O0=o1,O1=o2)
        if q=='brazo':
            
            ce=lambda p,r:np.argsort(((X-np.array(p))**2).sum(1))[:r]; sets.update(CHIP=ce((P.XB,P.YP0-P.HPL,P.ZC+2.5),20),PUN=ce((P.XB,P.LP+.4,P.ZP),20)); d,o=ccx(X,e,(71.7e3,.33,rho),sets,'*STEP\n*FREQUENCY\n6,1.\n*NODE PRINT,NSET=N\nU\n*END STEP\n',ex)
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
