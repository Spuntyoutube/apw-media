import sys; sys.path.insert(0,'.')
from apw import *
import time
m = Map([(0, 38.9, 8.9, 4.2, 0, 0), (6, 38.95, 8.8, 9.5, 35, -4)], 6, layer='bm', kicker='Oromia, Ethiopia', title='Bishoftu International Airport', focus=[('Ethiopia', GOLD)],
        labels=[])
m.add(PinDrop(8.75, 38.98, 1.0, 'Bishoftu site', RED, sub='Abusera'), Dot(8.98, 38.80, 0.6, 'Addis Ababa', WHITE, 'L'), Badge(8.5, 39.4, 2, '≈40 km south-east', GOLD, 30))
t=time.time(); print(m.prefetch(), 'tiles', time.time()-t)
t=time.time(); m.render('chk/t1.mp4', preview=[1.0, 5.6]); print('render', time.time()-t)
