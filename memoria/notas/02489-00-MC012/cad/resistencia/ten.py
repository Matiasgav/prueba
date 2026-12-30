"""Chasis 7075, tiro errado a 40 W: el eje carga 209 N por lado sobre los dos agujeros; cola fija. Tetraedros cuadráticos."""
import sys,time,pypardiso,numpy as np,skfem as f,scipy.sparse as sp,scipy.sparse.linalg as sl
from skfem.models.elasticity import linear_elasticity,lame_parameters; from skfem.helpers import sym_grad,trace
z=np.load(sys.argv[1]); us=np.unique(z['t']); mp=np.zeros(z['p'].shape[1],int); mp[us]=np.arange(len(us)); m=f.MeshTet(z['p'][:,us],mp[z['t']]); la,mu=lame_parameters(71700.,.33); e=f.ElementVector(f.ElementTetP2()); b=f.Basis(m,e,intorder=2)
K=linear_elasticity(la,mu).assemble(b); fijo=b.get_dofs(lambda x:x[0]<-13.99).all(); lib=np.setdiff1d(np.arange(b.N),fijo); Kl=K[lib][:,lib].tocsr(); full=np.zeros((3,b.N))
for a in range(3): full[a,b.nodal_dofs[a]]=1; full[a,b.edge_dofs[a]]=1
ps=pypardiso.PyPardisoSolver(); ps.factorize(Kl); print('factor',time.process_time(),flush=True)
bf=m.boundary_facets(); c=m.p[:,m.facets[:,bf]].mean(1); ag=bf[(np.hypot(c[0],c[2])<.76)&(np.hypot(c[0],c[2])>.6)]; cy=m.p[1,m.facets[:,ag]].mean(0); print(sys.argv[1],'gdl',b.N,'agujeros y',[(round(v.min(),2),round(v.max(),2)) for v in(cy[cy>0],cy[cy<0])])
C=m.p[:,m.t].mean(1)
for nom,u in (('+x',(1,0)),('-x',(-1,0)),('+z',(0,1)),('-z',(0,-1))):
    q=f.LinearForm(lambda v,w:np.maximum((w.x[0]*u[0]+w.x[2]*u[1])/.75,0)*(v[0]*u[0]+v[2]*u[1])); un=u[0]*full[0]+u[1]*full[2]; F=np.zeros(b.N)
    for s in(cy>0,cy<0): G=f.asm(q,f.FacetBasis(m,e,facets=ag[s],intorder=3)); F+=G*209/(G@un)
    x=ps.solve(Kl,F[lib]); inf=''; U=b.zeros(); U[lib]=x; D=sym_grad(b.interpolate(U)); t=la*trace(D); S=2*mu*np.array(D)
    for a in range(3): S[a,a]+=t
    v=np.sqrt(.5*((S[0,0]-S[1,1])**2+(S[1,1]-S[2,2])**2+(S[2,2]-S[0,0])**2)+3*(S[0,1]**2+S[1,2]**2+S[0,2]**2)).mean(1); dx=b.dx.sum(1); o=np.argsort(-v); cv=np.cumsum(dx[o]); pv=[v[o][np.searchsorted(cv,z)] for z in(.001,.01,.05)]; k=o[np.searchsorted(cv,.01)]
    print(nom,inf,*('máx %.0f MPa'%v.max(),'0,01 mm3 en',C[:,k].round(2),'eje desplaz. %.4f mm'%abs(U).max(),'superado en 0,001 0,01 0,05 mm3: %.0f %.0f %.0f'%tuple(pv),'lado +y %.0f -y %.0f'%(v[C[1]>0].max(),v[C[1]<0].max()),'| más cargados',[(round(float(v[i])),round(float(dx[i]),5),C[:,i].round(2).tolist()) for i in o[:8]]),flush=True)
