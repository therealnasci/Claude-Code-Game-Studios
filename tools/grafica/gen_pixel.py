# Fondali pixel art originali (240x160 x5 = 1200x800, stile palmare anni 2000)
# Ambientazione: San Giovanni di Gerace / Siderno, inizio Novecento, tramonto caldo.
import random, math, sys
from PIL import Image
W,H=256,160
random.seed(7)
P={ # palette limitata
 'cielo0':(46,38,72),'cielo1':(94,58,92),'cielo2':(178,86,78),'cielo3':(232,142,86),'cielo4':(248,198,120),
 'sole':(255,236,170),'mare0':(52,70,108),'mare1':(84,104,140),'riflesso':(250,200,130),
 'coll0':(70,58,66),'coll1':(96,84,72),'oliv0':(58,70,50),'oliv1':(92,104,66),'oliv2':(132,138,84),
 'int0':(196,154,108),'int1':(222,184,130),'int2':(240,212,160),'ombra':(150,108,86),
 'rosa0':(208,130,124),'rosa1':(232,164,150),'tegola0':(140,64,48),'tegola1':(176,88,58),
 'legno0':(74,46,36),'legno1':(108,68,46),'nero':(34,26,32),'pietra0':(120,98,86),'pietra1':(162,136,114),'pietra2':(196,172,142),
 'acqua0':(92,140,170),'acqua1':(168,210,222),'gerani':(214,52,60),'verde':(66,110,58),'ferro':(48,44,52),'luce':(255,214,120),
 'bianco':(246,232,206),
}
img=Image.new('RGB',(W,H)); px=img.load()
B4=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
def put(x,y,c):
  if 0<=x<W and 0<=y<H: px[x,y]=P[c] if isinstance(c,str) else c
def rect(x0,y0,x1,y1,c):
  for y in range(max(0,y0),min(H,y1)):
    for x in range(max(0,x0),min(W,x1)): put(x,y,c)
def dith(x,y,t): return t*16 > B4[y%4][x%4]+0.5
# cielo a bande con dithering
bande=['cielo0','cielo1','cielo2','cielo3','cielo4']
for y in range(0,80):
  f=y/80*(len(bande)-1); i=int(f); t=f-i
  for x in range(W):
    c=bande[min(i+1,4)] if dith(x,y,max(0,(t-0.55)/0.45)) else bande[i]
    put(x,y,c)
# sole
for y in range(50,80):
  for x in range(150,190):
    if (x-170)**2+(y-66)**2<=11**2: put(x,y,'sole')
# nuvolette orizzontali
for (cx,cy,l) in [(40,22,30),(90,34,22),(200,28,34),(230,44,18),(130,46,26)]:
  for k in range(l): put(cx+k,cy,'cielo3'); 
  for k in range(2,l-4): put(cx+k,cy-1,'cielo4' if cy>30 else 'cielo2')
# mare lontano
for y in range(66,78):
  for x in range(W):
    put(x,y,'mare1' if (x*3+y*7)%11 else 'mare0')
    if 160<=x<=180 and y%2==0 and random.random()<0.6: put(x,y,'riflesso')
# colline con olivi
def collina(base,amp,fr,ph,col):
  for x in range(W):
    top=int(base-amp*(0.5+0.5*math.sin(x*fr+ph))-3*math.sin(x*0.17+ph))
    for y in range(top,H): put(x,y,col)
  return
collina(70,10,0.025,1.0,'coll0')
collina(80,8,0.04,2.5,'coll1')
for i in range(60):
  x=random.randrange(W); y=random.randrange(70,88)
  if px[x,y]==P['coll1']:
    for dx,dy in [(0,0),(1,0),(-1,0),(0,-1),(1,-1)]: put(x+dx,y+dy,'oliv0')
    put(x,y-1,'oliv1')
# Santuario sulla collina (a sinistra): facciata + campanile
def santuario(x0,y0):
  rect(x0,y0,x0+26,y0+18,'int1'); rect(x0+26,y0+4,x0+30,y0+18,'ombra')
  for k in range(14): rect(x0+13-k,y0-1-k//2*0+0- (13-k)//2, x0+13+k+1,y0-(13-k)//2+1,'int2') if False else None
  # timpano
  for k in range(8):
    rect(x0+k*1+5-0,y0-k,x0+21-k,y0-k+1,'int2')
  rect(x0+11,y0+8,x0+15,y0+18,'legno0'); put(x0+12,y0+7,'legno0'); put(x0+13,y0+7,'legno0')
  put(x0+13,y0-4,'ombra'); put(x0+12,y0-4,'ombra')  # rosone
  # campanile
  rect(x0+30,y0-14,x0+38,y0+18,'int1'); rect(x0+36,y0-14,x0+38,y0+18,'ombra')
  rect(x0+32,y0-10,x0+36,y0-5,'nero'); put(x0+33,y0-6,'luce'); put(x0+34,y0-6,'luce')
  rect(x0+29,y0-16,x0+39,y0-14,'int2')
  for k in range(5): rect(x0+30+k,y0-21+k,x0+38-k,y0-20+k,'tegola0')
  put(x0+34,y0-23,'nero'); put(x0+34,y0-22,'nero'); put(x0+33,y0-22,'nero'); put(x0+35,y0-22,'nero')
santuario(30,58)
# --- primo piano: piazzetta ---
SUOLO=124
def casa(x0,x1,top,col0,col1,tetto=True,finestre=2,portone=True,gerani=False,balcone=False):
  rect(x0,top,x1,SUOLO,col1)
  for y in range(top,SUOLO):  # texture intonaco
    for x in range(x0,x1):
      r=random.random()
      if r<0.06: put(x,y,col0)
  rect(x1-3,top,x1,SUOLO,col0)  # spigolo in ombra
  if tetto:
    rect(x0-2,top-4,x1+2,top,'tegola1')
    for x in range(x0-2,x1+2,3): rect(x,top-4,x+1,top,'tegola0')
    rect(x0-2,top,x1+2,top+1,'ombra')
  w=x1-x0
  for i in range(finestre):
    fx=x0+int((i+0.5)*w/finestre)-4; fy=top+8
    rect(fx-1,fy-1,fx+9,fy+13,'int2'); rect(fx,fy,fx+8,fy+12,'legno0')
    rect(fx+1,fy+1,fx+4,fy+11,'legno1'); rect(fx+5,fy+1,fx+8,fy+11,'legno1')
    if gerani or balcone:
      rect(fx-2,fy+12,fx+10,fy+13,'ferro')
      for x in range(fx-2,fx+10,2): put(x,fy+13,'ferro'); put(x,fy+14,'ferro')
      rect(fx-2,fy+15,fx+10,fy+16,'ferro')
    if gerani:
      for x in range(fx-1,fx+9):
        put(x,fy+11,'verde')
        if random.random()<0.6: put(x,fy+10,'gerani')
      for k in range(4): put(fx-1-k%2,fy+16+k,'verde')
  if portone:
    dx=x0+w//2-6
    rect(dx-2,SUOLO-24,dx+14,SUOLO,'pietra2')
    rect(dx,SUOLO-22,dx+12,SUOLO,'legno0')
    for y in range(SUOLO-26,SUOLO-22):
      for x in range(dx-2,dx+14):
        if (x-(dx+6))**2/64+(y-(SUOLO-22))**2/16<=1: put(x,y,'pietra2')
    for y in range(SUOLO-25,SUOLO-22):
      for x in range(dx,dx+12):
        if (x-(dx+5.5))**2/40+(y-(SUOLO-22))**2/10<=1: put(x,y,'legno0')
    rect(dx+6,SUOLO-22,dx+7,SUOLO,'nero'); put(dx+4,SUOLO-11,'luce'); put(dx+8,SUOLO-11,'luce')
casa(-4,58,70,'ombra','int1',finestre=2,gerani=False,balcone=True)
casa(58,108,78,'rosa0','rosa1',finestre=2,gerani=True)          # casa rosa coi gerani
casa(196,260,66,'ombra','int0',finestre=2,balcone=True)
# arco (viozza) tra le case di destra
rect(170,84,198,SUOLO,'int1'); rect(170,80,198,84,'tegola1')
for y in range(90,SUOLO):
  for x in range(176,193):
    if y>98 or (x-184.5)**2/72+(y-98)**2/64<=1: put(x,y,'nero' if y<104 else 'legno0')
for y in range(104,SUOLO):
  for x in range(178,191): put(x,y,'pietra0' if (x+y)%5 else 'pietra1')
# lampione
rect(163,86,165,SUOLO,'ferro'); rect(160,82,168,86,'ferro'); rect(161,83,167,85,'luce'); rect(161,80,167,82,'ferro')
# selciato
for y in range(SUOLO,H):
  for x in range(W):
    c='pietra1'
    if (y-SUOLO)%6==0 or ((x+ (3 if ((y-SUOLO)//6)%2 else 0))%9==0): c='pietra0'
    elif random.random()<0.05: c='pietra2'
    put(x,y,c)
rect(0,SUOLO,W,SUOLO+1,'ombra')
# fontana (tre cannelle) al centro
fx=116
rect(fx,98,fx+40,SUOLO,'pietra2'); rect(fx+37,98,fx+40,SUOLO,'pietra0')
rect(fx-2,96,fx+42,98,'pietra1'); rect(fx+4,92,fx+36,96,'pietra2')
for k in range(3):
  x=fx+8+k*12
  rect(x,104,x+3,106,'ferro')
  for y in range(106,120): put(x+1,y,'acqua1' if y%3 else 'acqua0')
rect(fx-6,118,fx+46,SUOLO+6,'pietra1'); rect(fx-6,118,fx+46,119,'pietra2')
rect(fx-4,120,fx+44,123,'acqua0'); 
for x in range(fx-4,fx+44,4): put(x,120,'acqua1')
rect(fx+14,99,fx+26,102,'pietra0')  # targa 1907 (senza testo)
# ulivo in vaso a sinistra
for y in range(112,SUOLO+4): put(30,y,'legno1'); put(31,y,'legno0')
for i in range(260):
  a=random.random()*6.28; r=random.random()*11
  put(int(31+math.cos(a)*r*1.3),int(106+math.sin(a)*r*0.7),random.choice(['oliv0','oliv1','oliv2']))
rect(25,SUOLO+2,37,SUOLO+9,'tegola1'); rect(25,SUOLO+2,37,SUOLO+3,'tegola0')
# tavolino con le carte e due sedie (la partita a Scopa in piazza)
tx=212
rect(tx,128,tx+22,130,'legno1'); rect(tx,130,tx+22,131,'legno0')
rect(tx+2,131,tx+3,142,'legno0'); rect(tx+19,131,tx+20,142,'legno0')
for k,(cx,cc) in enumerate([(tx+5,'bianco'),(tx+9,'gerani'),(tx+14,'bianco')]):
  rect(cx,126,cx+3,128,cc)
for sx in (tx-8,tx+26):
  rect(sx,130,sx+6,132,'legno1'); rect(sx,131,sx+1,142,'legno0'); rect(sx+5,131,sx+6,142,'legno0')
  bx=sx if sx<tx else sx+5
  rect(bx,118,bx+1,131,'legno0')
  for y in range(119,129,3): rect(min(bx,sx),y,max(bx,sx)+6 if False else bx+1,y+1,'legno1')
# gatto sul gradino della fontana
for (dx,dy) in [(0,0),(1,0),(2,0),(3,0),(0,-1),(1,-1),(2,-1),(3,-1),(3,-2),(4,-2),(3,-3),(5,-3),(-1,-1),(-2,-2),(-2,-3)]:
  put(108+dx,SUOLO+3+dy,'nero')
# uccelli
for (bx,by) in [(120,30),(128,26),(136,32)]:
  put(bx,by,'cielo0'); put(bx+1,by+1,'cielo0'); put(bx+2,by,'cielo0'); put(bx-1,by+1,'cielo0') if False else None
img=img.resize((W*5,H*5),Image.NEAREST)
img.save(sys.argv[1] if len(sys.argv)>1 else '/tmp/prev/pixel_piazza.png')
