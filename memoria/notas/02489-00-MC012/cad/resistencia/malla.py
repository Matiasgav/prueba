import gmsh,sys; h=float(sys.argv[1]); gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.model.occ.importShapes('ch.step'); gmsh.model.occ.synchronize(); o=gmsh.option.setNumber
s=[t for d,t in gmsh.model.getEntities(2)]; f=gmsh.model.mesh.field
b=f.add('Cylinder'); f.setNumber(b,'Radius',2.6); f.setNumber(b,'VIn',h); f.setNumber(b,'VOut',1.1); f.setNumber(b,'XAxis',0);f.setNumber(b,'ZAxis',0);f.setNumber(b,'YAxis',16); f.setAsBackgroundMesh(b)
for k in('MeshSizeExtendFromBoundary','MeshSizeFromPoints','MeshSizeFromCurvature'): o('Mesh.'+k,0)
gmsh.model.mesh.generate(3); import numpy as np; t,x,_=gmsh.model.mesh.getNodes(); e=gmsh.model.mesh.getElementsByType(4)[1]; mp=np.zeros(int(t.max())+1,int); mp[t.astype(int)]=np.arange(len(t)); np.savez(sys.argv[2],p=x.reshape(-1,3).T,t=mp[e.astype(int)].reshape(-1,4).T); print(len(gmsh.model.mesh.getNodes()[0]))
