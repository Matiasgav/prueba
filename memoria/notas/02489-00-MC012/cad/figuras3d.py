"""Vistas 3D: fig_sensor.png (placa sin el chasis), fig_chasis.png (sin caparazón y en corte), fig_caparazon.png (puesto y levantado) y fig_gancho.png (corte por el solenoide)."""
import conjunto as K,vtk,sys; from vtk.util.numpy_support import numpy_to_vtk; import numpy as np
def actor(w,c):
    v,t=K.cq.Compound.makeCompound(w.vals()).tessellate(.02,.15); P=vtk.vtkPoints(); [P.InsertNextPoint(*p.toTuple()) for p in v]; A=vtk.vtkCellArray()
    for q in t: A.InsertNextCell(3); [A.InsertCellPoint(i) for i in q]
    D=vtk.vtkPolyData(); D.SetPoints(P); D.SetPolys(A); n=vtk.vtkPolyDataNormals(); n.SetInputData(D); n.SplittingOn(); n.SetFeatureAngle(25); m=vtk.vtkPolyDataMapper(); m.SetInputConnection(n.GetOutputPort()); a=vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetColor(*c); a.GetProperty().SetAmbient(.25); a.GetProperty().SetDiffuse(.8); return a
def foto(nombre,vistas,tam,arriba=(0,0,1)):
    W=vtk.vtkRenderWindow(); W.SetOffScreenRendering(1); W.SetSize(*tam); W.SetMultiSamples(8); N=len(vistas)
    for i,(ps,dir_,zoom) in enumerate(vistas):
        R=vtk.vtkRenderer(); R.SetBackground(1,1,1); R.SetViewport(0,1-(i+1)/N,1,1-i/N); W.AddRenderer(R); [R.AddActor(actor(w,c)) for w,c in ps]; k=R.GetActiveCamera(); k.SetPosition(*dir_); k.SetFocalPoint(0,0,0); k.SetViewUp(*arriba); k.ParallelProjectionOn(); R.ResetCamera(); k.Zoom(zoom)
    W.Render(); f=vtk.vtkWindowToImageFilter(); f.SetInput(W); f.ReadFrontBufferOff(); e=vtk.vtkPNGWriter(); e.SetFileName(K.D+'/../figuras/'+nombre); e.SetInputConnection(f.GetOutputPort()); e.Write()
    from PIL import Image,ImageChops; g=Image.open(K.D+'/../figuras/'+nombre).convert('RGB'); H=g.height//N; I=[g.crop((0,i*H,g.width,(i+1)*H)) for i in range(N)]; I=[x.crop(ImageChops.difference(x,Image.new('RGB',x.size,'white')).getbbox()) for x in I]      # sin márgenes
    q=Image.new('RGB',(max(x.width for x in I),sum(x.height+30 for x in I)-30),'white'); y=0
    for x in I: q.paste(x,((q.width-x.width)//2,y)); y+=x.height+30
    q.save(K.D+'/../figuras/'+nombre)
c=K.conjunto(33.367,3); rgb=lambda q:q.toTuple()[:3]; p=lambda *n:[(c[k][0],rgb(c[k][1])) for k in n]
sin=[k for k in c if k not in('cuna','caparazon')]; corte=lambda w:w.intersect(K.caja(-70,40,0,12,-9,40)); sec=lambda w:w.intersect(K.caja(-70,-20,-20,20,-9,40))
foto('fig_sensor.png',[(p('balancin','resorte','eje','placa_sensor','sensor','tornillos'),(.5,1,.35),1.5)],(1100,800))
foto('fig_chasis.png',[(p(*sin),(.25,1,.45),1.9),([(corte(c[k][0]) if k in('chasis','tapa','caparazon') else c[k][0],rgb(c[k][1])) for k in sin+['caparazon']],(0,-1,.12),1.9)],(1800,1100))
gris=(.23,.24,.27); foto('fig_caparazon.png',[(p(*sin)+[(c['caparazon'][0],gris)],(.35,1,.5),1.9),(p(*sin)+[(c['caparazon'][0].translate((0,0,19)),gris)],(.35,1,.28),1.7)],(1800,1300))
foto('fig_gancho.png',[([(sec(c[k][0]),rgb(c[k][1])) for k in('chasis','solenoide_cuerpo')]+[(sec(c['caparazon'][0]),(.85,.45,.2))],(1,0,.0),1.3)],(900,900))
