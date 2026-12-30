import sys,cadquery as cq; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/..'); sys.argv=['x']
import conjunto as c
s=c.chasis(); print(s.val().isValid(),len(s.solids().vals()),s.val().Volume()); cq.exporters.export(s.intersect(c.caja(-14,29,-8,8,-2,13)),'ch.step')
