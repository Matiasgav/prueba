"""Sonido que llega al micrófono según dónde se lo monte: ecuación de Helmholtz en 3D, elementos cuadráticos. Uso: acustica.py CASO cuña(mm) malla(mm); escribe /tmp o $SAL/ac_CASO_cuña.json.
Casos: hueco (diseño anterior: parado en el alojamiento del palpador), abajo (centrado, mirando a la cuña, agujero de 1 mm en un piso de 1), placa (soldado a la placa rígida, conducto de Ø2 en codo hasta la cara de abajo), placa3 (lo mismo, con la bajada de Ø3), central (como placa3, con la bajada en el centro del bloque), boca (soldado a la placa, que da a un hueco ancho abierto hacia abajo), ventana (ese hueco, comunicado con la ventana del balancín).
La cuña vibra con aceleración pareja en un disco de 6 mm de radio bajo el golpe; alrededor, aire con borde absorbente. Módulo rígido y simplificado: ventana y alojamiento vacíos, sin balancín ni brazo. Sin rozamiento del aire en los conductos: los picos reales son más bajos."""
import sys,json,os,numpy as np,gmsh
C,d,h=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); PX,PZ=23.11,1.25; c0=343.
g=gmsh; g.initialize(); g.option.setNumber('General.Terminal',0); o=g.model.occ
bx=lambda x0,x1,y0,y1,z0,z1:(3,o.addBox(x0,y0,z0,x1-x0,y1-y0,z1-z0)); cy=lambda p,v,r:(3,o.addCylinder(*p,*v,r)); ZF=-1.5-d
aire=bx(-28,76,-26,26,ZF,31); mod=bx(-20,57.7,-7,7,-1.5,12.5); hu=[bx(-4.4,19.1,-4.3,4.3,-1.5,12.5),bx(28.4,56.9,-5.32,5.32,-1.5,11.5)]      # ventana del balancín, pasante; alojamiento del palpador
if C=='hueco': hu+=[bx(26.9,30.,-3.3,1.1,.1,12.5)]; hu2=[bx(26.9,28.0,-2.85,.65,.1,12.5)]; pm=(28.0,-1.1,.65)       # la lámina con el micrófono tapa el fondo de la ranura; escucha en x=28
if C=='abajo': hu+=[cy((23.11,0,-1.5),(0,0,1.),.5)]; hu2=[]; pm=(23.11,0,-.5)
if C[:5]=='placa': r=1.5 if C=='placa3' else 1.; hu+=[cy((PX,2.4,PZ),(0,2.3,0),1.),cy((PX,3.4,-1.5),(0,0,PZ+1.5),r),cy((PX,4.6,PZ),(0,.9,0),.4)]; hu2=[]; pm=(PX,5.5,PZ)
if C in('boca','ventana'): hu+=[bx(20.4 if C=='boca' else 19.,24.9,-4.2,4.7,-1.5,2.25),cy((PX,4.6,PZ),(0,.9,0),.4)]; hu2=[]; pm=(PX,5.5,PZ)
if C=='central': hu+=[cy((PX,-1.,PZ),(0,5.7,0),1.),cy((PX,0,-1.5),(0,0,PZ+1.5),1.5),cy((PX,4.6,PZ),(0,.9,0),.4)]; hu2=[]; pm=(PX,5.5,PZ)
if hu2: hu,_=o.cut(hu,hu2)
m,_=o.cut([mod],hu); a,_=o.cut([aire],m); 
dk=(2,o.addDisk(13.,0,ZF,6.,6.)); o.fragment(a,[dk]); o.synchronize(); vol=g.model.getEntities(3)
F=g.model.mesh.field; b=F.add('Ball'); [F.setNumber(b,k,v) for k,v in dict(Radius=3.2 if C!='central' else 4.5,VIn=.45,VOut=h,Thickness=9,XCenter=pm[0],YCenter=pm[1]*(.7 if C!='central' else .5),ZCenter=0).items()]; F.setAsBackgroundMesh(b)
for k in('MeshSizeExtendFromBoundary','MeshSizeFromPoints','MeshSizeFromCurvature'): g.option.setNumber('Mesh.'+k,0)
g.model.mesh.generate(3); t,x,_=g.model.mesh.getNodes(); e=np.concatenate([g.model.mesh.getElementsByType(4,v)[1] for _,v in vol]); mp=np.zeros(int(t.max())+1,int); mp[t.astype(int)]=np.arange(len(t)); X=x.reshape(-1,3).T; T=mp[e.astype(int)].reshape(-1,4).T; u,T=np.unique(T,return_inverse=True); X=X[:,u]; T=T.reshape(4,-1)
import skfem as f; from skfem.helpers import dot,grad; import scipy.sparse as sp, pypardiso
M=f.MeshTet(X,T); B=f.Basis(M,f.ElementTetP2(),intorder=4); K=f.BilinearForm(lambda u,v,w:dot(grad(u),grad(v))).assemble(B); Q=f.BilinearForm(lambda u,v,w:u*v).assemble(B)
bf=M.facets_satisfying(lambda x:(x[0]<-27.99)|(x[0]>75.99)|(abs(x[1])>25.99)|(x[2]>30.99),True); sf=M.facets_satisfying(lambda x:(x[2]<ZF+1e-6)&(np.hypot(x[0]-13,x[1])<6),True)
R=f.BilinearForm(lambda u,v,w:u*v).assemble(f.FacetBasis(M,f.ElementTetP2(),facets=bf)); L=f.LinearForm(lambda v,w:v).assemble(f.FacetBasis(M,f.ElementTetP2(),facets=sf)); n=B.N; iv=B.nodal_dofs[0]; i=iv[np.argmin(((X.T-np.array(pm))**2).sum(1))]
print(C,d,'nodos',n,'disco',round(L.sum(),1),'punto a',round(float(np.linalg.norm(X.T[np.argmin(((X.T-np.array(pm))**2).sum(1))]-pm)),2),flush=True)
fr=[.5,1,2,3,4,4.5,5,5.5,6,7,8,9,10,12,14,16,18,20]; out=[]; s=pypardiso.PyPardisoSolver(mtype=11)
for q in fr:
    k=2*np.pi*q*1e3/c0; A=(K-(k/1e3)**2*Q); Z=(k/1e3)*R; J=sp.bmat([[A,-Z],[Z,A]]).tocsr(); r=s.solve(J,np.concatenate([L,0*L])); p=r[i]+1j*r[n+i]; out.append(abs(p)*1.2*1e-3); s.free_memory()      # Pa por m/s2
db=[round(float(20*np.log10(v/out[1])),1) for v in out]; print(dict(zip(fr,db)),'nivel a 1 kHz',round(20*np.log10(out[1]/2e-5),1)); json.dump(dict(f=fr,p=[float(v) for v in out]),open(os.environ.get('SAL','/tmp')+f'/ac_{C}_{d:g}.json','w'))
