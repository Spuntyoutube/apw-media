import sys, time; sys.path.insert(0,'.')
from foot import *
B='../bis/src/'
f=Foot(B+'ET_RUNWAY.mp4',140,4,crop=(0.15,0.165,0.70),credit='Footage: Just Planes',lower=('Addis Ababa Bole','Ethiopian Airlines hub'),status=('AT CAPACITY',RED),coming=True)
t=time.time(); f.render('chk/t3.mp4',preview=[2.5]); print('runway',time.time()-t)
f=Foot(B+'BIS_ET.mp4',60,3,crop=(0.10,0,0.80),credit='Render: Ethiopian Airlines / Zaha Hadid Architects',tag='ARCHITECT RENDER')
f.render('chk/t4.mp4',preview=[2]); 
f=Foot(B+'DXB_7N.mp4',9,3,crop=(0.13,0,0.74),credit='Footage: 7NEWS Australia')
f.render('chk/t5.mp4',preview=[1]); print(time.time()-t)
