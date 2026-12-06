import sys; sys.path.insert(0,'.')
from apw import *
m = Map([(0, 38.9, 8.9, 4.2, 0, 0), (6, 38.95, 8.85, 10.5, 35, -4)], 6, kicker='Oromia, Ethiopia', title='Bishoftu International Airport', focus=[('Ethiopia', GOLD)])
m.add(PinDrop(8.75, 38.98, 1.0, 'Bishoftu site', RED, sub='Abusera'), Dot(8.98, 38.80, 0.6, 'Addis Ababa', WHITE, 'L'), Badge(8.55, 39.3, 2, '≈40 km south-east', GOLD, 30))
m.prefetch(); s=skia.Surface(W,H)
for i,t in enumerate([0.8, 3.0, 5.9]):
    c=s.getCanvas(); c.clear(skia.Color4f(0,0,0,1)); m.draw(c,t); s.makeImageSnapshot().save(f'chk/t2_{i}.png')
from PIL import Image
im=Image.new('RGB',(1920,360))
for i in range(3): im.paste(Image.open(f'chk/t2_{i}.png').resize((640,360)),(i*640,0))
im.save('chk/t2.jpg')
