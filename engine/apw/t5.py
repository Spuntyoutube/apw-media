import sys; sys.path.insert(0,'.')
from fx import *
s=skia.Surface(W,H)
def snap(d,t,name):
    c=s.getCanvas(); c.clear(skia.Color4f(0,0,0,1)); d.draw(c,t); s.makeImageSnapshot().save(f'chk/{name}.png')
g=Globe([(0,-20,20,380),(5,4,8,900)],5,focus=[('Nigeria',RED,2.6)],arcs=[((29.0,-94.8),(6.4,3.9),3.0,1.5,GOLD)],kicker='Lagos, Nigeria',title='Africa\'s biggest oil producer')
snap(g,1.0,'g1'); snap(g,4.8,'g2')
pm=PaperMap([(0,8,9,4.6,0,0),(5,6,8.5,5.6,20,0)],5,focus=[('Nigeria',(214,48,49))],lift=1.0,rivers=4,labels_serif=[('Gulf of Guinea',4.0,3.0,34,1.5),('Niger',2.5,14.5,30,1.5),('Cameroon',12.5,5.5,30,1.5)])
snap(pm,3,'p1')
snap(headline('Reuters','26 August 2026','As Nigeria\'s Dangote refinery nears record IPO, investors focus on oil supply costs',hl='oil supply costs'),3.5,'h1')
snap(lookat('87%','Still controlled by Aliko Dangote',sub='The public got just over 4%'),3,'l1')
m=Map([(0,3.9,6.43,12.2,0,0),(4,3.9,6.43,12.6,25,0)],4,kicker='Lekki Free Zone',title='Dangote refinery')
m.prefetch(); snap(m,2,'lekki')
from PIL import Image
im=Image.new('RGB',(1920,1080*2//2*1))
fs=['g1','g2','p1','h1','l1','lekki']
im=Image.new('RGB',(1920,1080))
for i,f in enumerate(fs): im.paste(Image.open(f'chk/{f}.png').resize((640,360)),((i%3)*640,(i//3)*360))
im.save('chk/t5.jpg')
