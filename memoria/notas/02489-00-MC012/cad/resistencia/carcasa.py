"""Carcasa al trabar: separa cada gancho lo justo para pasar sobre el chasis (1 mm; el labio de abajo apoyado) y da el estiramiento; después, trabada, tira 10 N en la esquina delantera del lado de la placa, hacia la cuña y hacia afuera. Uso: carcasa.py."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/..'); import conjunto as K,gmsh,numpy as np,skfem as f,tempfile; from skfem.models.elasticity import linear_elasticity,lame_parameters; from skfem.helpers import sym_grad; import pypardiso
t=tempfile.mkdtemp()+'/c.step'; K.cq.exporters.export(K.carcasa(),t); gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.model.occ.importShapes(t); gmsh.model.occ.synchronize(); h=float(sys.argv[1]) if len(sys.argv)>1 else .7
gmsh.option.setNumber('Mesh.MeshSizeMax',h); gmsh.option.setNumber('Mesh.MeshSizeMin',.3); gmsh.model.mesh.generate(3); n,x,_=gmsh.model.mesh.getNodes(); e=gmsh.model.mesh.getElementsByType(4)[1]; mp=np.zeros(int(n.max())+1,int); mp[n.astype(int)]=np.arange(len(n)); p=x.reshape(-1,3).T; T=mp[e.astype(int)].reshape(-1,4).T; u=np.unique(T); q=np.zeros(p.shape[1],int); q[u]=np.arange(len(u)); m=f.MeshTet(p[:,u],q[T])
E,nu=3500.,.38; b=f.Basis(m,f.ElementVector(f.ElementTetP2()),intorder=2); A=linear_elasticity(*lame_parameters(E,nu)).assemble(b); X=b.doflocs; U=b.zeros(); D=[]; comp=np.zeros(b.N,int)
for a in range(3): comp[b.nodal_dofs[a]]=a; comp[b.edge_dofs[a]]=a
def fija(c,s,v): i=np.nonzero(s&(comp==c))[0]; D.append(i); U[i]=v; return i
base=X[2]<-1.599; fija(2,base,0); lado=base&(X[1]<K.YA)|base&(X[1]>K.YB); fija(1,lado&(np.abs(X[0])>1e9),0)
fija(1,base&(np.abs(X[0]-K.XT)<.9),0); fija(1,base&(np.abs(X[0]-K.XF)<.9),0); fija(0,base&(np.abs(X[0]-K.XF)<.9),0); G={}
for x0,x1 in K.GA: G[f'ciego {x0}']=fija(1,(abs(X[1]-K.YA-1)<.02)&(X[0]>=x0-.01)&(X[0]<=x1+.01)&(X[2]>11),-1.02)
for x0,x1 in K.GB: G[f'placa {x0}']=fija(1,(abs(X[1]-K.YB+.95)<.02)&(X[0]>=x0-.01)&(X[0]<=x1+.01)&(X[2]>8),.97)
fix=np.unique(np.concatenate(D)); lib=np.setdiff1d(np.arange(b.N),fix); A=A.tocsr(); U[lib]=pypardiso.spsolve(A[lib][:,lib].tocsr(),-(A[lib][:,fix]@U[fix])); F=A@U
S=np.array(sym_grad(b.interpolate(U))).transpose(2,3,0,1); w=np.linalg.eigvalsh(S)[...,-1].mean(1)*100; v=b.dx.sum(1); o=np.argsort(-w); cv=np.cumsum(v[o]); C=m.p[:,m.t].mean(1); print('gdl',b.N,'estiramiento en por ciento: máx %.2f'%w.max(),'superado en 0,01 0,1 1 mm3: %.2f %.2f %.2f'%tuple(w[o][np.searchsorted(cv,k)] for k in(.01,.1,1)))
for k,i in G.items(): c=[X[:,i][a].mean() for a in range(3)]; z=(abs(C[0]-c[0])<8)&(abs(C[1]-c[1])<3); print(k,'fuerza %.1f N'%abs(F[i].sum()),'máx %.2f %%'%w[z].max(),'en',C[:,z][:,w[z].argmax()].round(1))

D=[]; U=b.zeros(); H=((abs(X[1]-K.YA-.5)<.6)&(X[2]>11)&(X[2]<K.ZT+K.HC+.01)&np.any([(X[0]>=a)&(X[0]<=c) for a,c in K.GA],0))|((abs(X[1]-K.YB+.45)<.6)&(abs(X[2]-8.35)<.01)); fija(2,H,0); fija(1,H,0); fija(0,H,0); fix=np.unique(np.concatenate(D)); lib=np.setdiff1d(np.arange(b.N),fix)
for nom,a,zona in(('hacia la cuña, en la esquina delantera',2,(X[2]<-1.59)&(X[1]>K.YB)&(X[0]>26)),('hacia afuera, arriba y en el medio de la placa',1,(X[2]>12.3)&(X[1]>K.YB)&(abs(X[0]-10)<3)),('hacia afuera, abajo, frente al eje',1,(abs(X[2])<1)&(X[1]>K.YB)&(abs(X[0])<1))):
    i=np.nonzero(zona&(comp==a))[0]; L=b.zeros(); L[i]=(-10 if a==2 else 10)/len(i); U=b.zeros(); U[lib]=pypardiso.spsolve(A[lib][:,lib].tocsr(),L[lib]); print('10 N',nom,'cede %.2f mm'%abs(U[i]).max())
