"""Bloque único, unión entre el impactador y el palpador: fuerza sobre el perno del palpador, con la parte del impactador fija (x < 20). Casos: apoyo normal de 10 N y manotazo de 100 N, en las tres direcciones. Lineal: un solo caso unitario por dirección. Uso: python bloque.py [malla en mm]"""
import sys,numpy as np,gmsh,pypardiso,skfem as f; sys.path.insert(0,__file__.rsplit('/',2)[0]); import conjunto as K
from skfem.models.elasticity import linear_elasticity,lame_parameters; from skfem.helpers import sym_grad,trace
h=float(sys.argv[1]) if len(sys.argv)>1 else .5; T='/tmp/bloque_%s.step'%h; K.cq.exporters.export(K.chasis().intersect(K.caja(18,99,-9,9,-9,20)),T)
gmsh.initialize(); o=gmsh.option.setNumber; o('General.Terminal',0); gmsh.model.occ.importShapes(T); gmsh.model.occ.synchronize(); w=gmsh.model.mesh.field
b=w.add('Box')
for k,v in dict(VIn=h,VOut=1.1,XMin=26.5,XMax=30.5,YMin=-8,YMax=8,ZMin=-3,ZMax=14,Thickness=3).items(): w.setNumber(b,k,v)
w.setAsBackgroundMesh(b)
for k in('MeshSizeExtendFromBoundary','MeshSizeFromPoints','MeshSizeFromCurvature'): o('Mesh.'+k,0)
o('Mesh.OptimizeNetgen',1); gmsh.model.mesh.generate(3); t,x,_=gmsh.model.mesh.getNodes(); e=gmsh.model.mesh.getElementsByType(4)[1]; mp=np.zeros(int(t.max())+1,int); mp[t.astype(int)]=np.arange(len(t)); p=x.reshape(-1,3).T; q=mp[e.astype(int)].reshape(-1,4).T
u=np.unique(q); r=np.zeros(p.shape[1],int); r[u]=np.arange(len(u)); m=f.MeshTet(p[:,u],r[q]); la,mu=lame_parameters(71700.,.33); el=f.ElementVector(f.ElementTetP2()); b=f.Basis(m,el,intorder=2); A=linear_elasticity(la,mu).assemble(b)
fijo=b.get_dofs(lambda x:x[0]<20).all(); lib=np.setdiff1d(np.arange(b.N),fijo); s=pypardiso.PyPardisoSolver(); Al=A[lib][:,lib].tocsr(); s.factorize(Al)
z=[52.5+.0,1.8]; bf=m.boundary_facets(); c=m.p[:,m.facets[:,bf]].mean(1); ag=bf[(np.hypot(c[0]-z[0],c[2]-z[1])<1.01)&(np.hypot(c[0]-z[0],c[2]-z[1])>.85)&(abs(c[1])>5.3)]; assert len(ag)
C=m.p[:,m.t].mean(1); dx=b.dx.sum(1); FB=f.FacetBasis(m,el,facets=ag,intorder=3); ar=f.asm(f.Functional(lambda w:1.+0*w.x[0]),FB); print('nodos',m.p.shape[1],'gdl',b.N)
for n,d in dict(largo=0,costado=1,alto=2).items():
    F=f.asm(f.LinearForm(lambda v,w:v[d]/ar),FB); U=b.zeros(); U[lib]=s.solve(Al,F[lib]); D=sym_grad(b.interpolate(U)); tr=la*trace(D); G=2*mu*np.array(D)
    for a in range(3): G[a,a]+=tr
    v=np.sqrt(.5*((G[0,0]-G[1,1])**2+(G[1,1]-G[2,2])**2+(G[2,2]-G[0,0])**2)+3*(G[0,1]**2+G[1,2]**2+G[0,2]**2)).mean(1); i=np.where(C[0]<47)[0]; k=i[np.argmax(v[i])]
    print(n,'con 10 N: %.1f MPa, %.4f mm; con 100 N: %.0f MPa, %.3f mm'%(10*v[k],10*abs(U).max(),100*v[k],100*abs(U).max()),'en',C[:,k].round(1))
