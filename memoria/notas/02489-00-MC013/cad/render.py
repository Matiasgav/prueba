"""Imágenes del modelo con VTK. render(lista de (forma, color, opacidad), archivo, ojo, foco, arriba, escala, tamaño)"""
import vtk,numpy as np,cadquery as cq
def render(ps,f,ojo,foco,escala,tam=(1500,950),arriba=(0,0,1)):
    ren=vtk.vtkRenderer(); ren.SetBackground(1,1,1)
    for w,c,op in ps:
        for s in w.vals():
            pd=s.toVtkPolyData(.02,.15); n=vtk.vtkPolyDataNormals(); n.SetInputData(pd); n.SetFeatureAngle(25); n.SplittingOn(); m=vtk.vtkPolyDataMapper(); m.SetInputConnection(n.GetOutputPort()); m.ScalarVisibilityOff()
            a=vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetColor(*c); a.GetProperty().SetOpacity(op); a.GetProperty().SetSpecular(.15); a.GetProperty().SetAmbient(.25); ren.AddActor(a)
            e=vtk.vtkFeatureEdges(); e.SetInputData(pd); e.SetFeatureAngle(28); e.BoundaryEdgesOff(); e.NonManifoldEdgesOff(); e.ManifoldEdgesOff(); em=vtk.vtkPolyDataMapper(); em.SetInputConnection(e.GetOutputPort()); em.ScalarVisibilityOff(); ea=vtk.vtkActor(); ea.SetMapper(em); ea.GetProperty().SetColor(.1,.1,.12); ea.GetProperty().SetLineWidth(1.6); ea.GetProperty().SetOpacity(min(1,op*1.3)); ren.AddActor(ea)
    w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(*tam); w.SetMultiSamples(8); w.AddRenderer(ren); c=ren.GetActiveCamera(); c.ParallelProjectionOn(); c.SetFocalPoint(*foco); c.SetPosition(*(np.array(foco)+100*np.array(ojo)/np.linalg.norm(ojo))); c.SetViewUp(*arriba); c.SetParallelScale(escala); ren.ResetCameraClippingRange(); w.Render()
    i=vtk.vtkWindowToImageFilter(); i.SetInput(w); i.ReadFrontBufferOff(); p=vtk.vtkPNGWriter(); p.SetFileName(f); p.SetInputConnection(i.GetOutputPort()); p.Write()
