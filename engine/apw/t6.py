import sys; sys.path.insert(0,'.')
from fx import *
s=skia.Surface(W,H)
m=Map([(0,4.02,6.44,13.6,0,0)],1,hud=True)
m.add(Dot(6.43,4.00,0,'6.43,4.00',RED,'R'),Dot(6.44,4.05,0,'6.44,4.05',CYAN,'R'),Dot(6.42,3.95,0,'6.42,3.95',GOLD,'R'))
m.prefetch(); c=s.getCanvas(); m.draw(c,0.9); s.makeImageSnapshot().save('chk/lekki2.png')
