# Fondale pixel art originale: la piazza della chiesa di notte (riferimento: foto aerea dell'utente).
import random, math, sys
from PIL import Image
W,H=256,160
random.seed(11)
P={'c0':(12,20,46),'c1':(20,34,72),'c2':(30,52,100),'c3':(44,74,128),'stella':(220,228,255),
 'mare0':(14,34,74),'mare1':(26,58,110),'mare2':(60,96,150),'isola':(36,50,84),
 'coll0':(16,26,30),'coll1':(26,40,38),'coll2':(40,56,48),
 'casa0':(54,66,96),'casa1':(78,90,120),'casan':(110,118,140),'tettoN':(70,46,50),'tettoN2':(96,58,56),
 'fin':(255,210,120),'fin2':(255,170,80),
 'chiesa0':(196,140,84),'chiesa1':(236,186,116),'chiesa2':(255,226,160),'chiesa3':(255,244,206),
 'cupola0':(30,84,90),'cupola1':(52,118,118),'tetto0':(104,52,40),'tetto1':(140,72,52),
 'legno':(60,36,28),'nero':(10,12,22),'piazza0':(150,110,76),'piazza1':(196,152,100),'piazza2':(226,190,130),
 'albero0':(40,64,30),'albero1':(92,120,40),'albero2':(176,182,70),'albero3':(230,220,110),
 'balaustra':(208,196,170),'balaustra0':(140,128,116),'murale0':(90,120,150),'murale1':(200,170,120),
 'strada':(40,40,56),'strada1':(60,58,74),'lampione':(30,30,40),'luce':(255,236,170),'verdeP':(30,90,80),
}
img=Image.new('RGB',(W,H)); px=img.load()
B4=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
def put(x,y,c):
  if 0<=x<W and 0<=y<H: px[x,y]=P[c] if isinstance(c,str) else c
def rect(x0,y0,x1,y1,c):
  for y in range(max(0,y0),min(H,y1)):
    for x in range(max(0,x0),min(W,x1)): put(x,y,c)
def dith(x,y,t): return t*16 > B4[y%4][x%4]+0.5
# cielo
bande=['c0','c1','c2','c3']
for y in range(62):
  f=y/62*3; i=int(f); t=f-i
  for x in range(W): put(x,y,bande[min(i+1,3)] if dith(x,y,max(0,(t-0.6)/0.4)) else bande[i])
for i in range(30):
  x,y=random.randrange(W),random.randrange(36)
  put(x,y,'stella')
# mare a sinistra con isola lontana
for y in range(56,92):
  for x in range(0,110):
    put(x,y,'mare1' if (x+y*3)%7 else 'mare0')
    if y>60 and (x*5+y*11)%23==0: put(x,y,'mare2')
for x in range(0,70):
  h=int(3+2*math.sin(x*0.12)) if x<55 else max(0,int(3-(x-55)*0.3))
  for y in range(56-h,56): put(x,y,'isola')
# collina a destra con case illuminate
def cresta(x): return int(78-40*(1/(1+math.exp(-(x-150)*0.045)))-2*math.sin(x*0.2))
for x in range(60,W):
  top=cresta(x)
  for y in range(top,H): put(x,y,'coll1' if (x*7+y*3)%9 else 'coll0')
for i in range(140):
  x=random.randrange(70,W); y=cresta(x)+random.randrange(2,30)
  put(x,y,'coll2'); put(x+1,y,'coll2')
# casette sulla collina (bianche con finestre gialle)
for i in range(70):
  x=random.randrange(80,W-4); y=cresta(x)+random.randrange(3,24)
  if y>95: continue
  w=random.randint(5,9); h=random.randint(3,5)
  rect(x,y,x+w,y+h,random.choice(['casa1','casan']))
  rect(x-1,y-1,x+w+1,y,'tettoN2')
  for k in range(x+1,x+w-1,2):
    if random.random()<0.55: put(k,y+1,random.choice(['fin','fin2']))
# spiaggia/costa

# file di case basse (fondo)
def palazzo(x0,x1,top,bot,col,tetto=True,luci=0.5,rig=4):
  rect(x0,top,x1,bot,col)
  rect(x1-2,top,x1,bot,'casa0')
  if tetto:
    rect(x0-1,top-3,x1+1,top,'tetto0'); 
    for x in range(x0-1,x1+1,3): put(x,top-2,'tetto1')
  for y in range(top+3,bot-3,rig):
    for x in range(x0+2,x1-3,4):
      put(x,y,'fin' if random.random()<luci else 'casa0'); put(x+1,y,'fin' if random.random()<luci*0.8 else 'casa0')
      put(x,y+1,'casa0'); put(x+1,y+1,'casa0')
palazzo(0,20,70,112,'casan',luci=0.3)
palazzo(18,58,80,118,'casan',luci=0.6)
palazzo(56,80,74,112,'casa1',luci=0.5)
palazzo(176,206,76,112,'casa1',luci=0.5)
palazzo(204,236,82,118,'casan',luci=0.6)
palazzo(232,258,72,118,'casa1',luci=0.4)
# chiesa (facciata illuminata)
cx=128
rect(104,70,152,116,'chiesa1')
# tetti laterali e cupola dietro
for k in range(10): rect(96+k,74+k*0-k+10-10,104,76,'tetto1') if False else None
rect(96,82,104,116,'tetto0'); rect(152,82,160,116,'tetto0')
for y in range(54,64):
  for x in range(112,145):
    if (x-128)**2/256+(y-64)**2/100<=1: put(x,y,'cupola1' if x<126 else 'cupola0')
rect(127,50,129,55,'chiesa2')
# timpano
for k in range(12):
  rect(104+k*2,70-k,152-k*2,71-k,'chiesa2')
rect(102,70,154,72,'chiesa3')
put(128,63,'chiesa3'); put(127,64,'luce'); put(129,64,'luce')
# lesene
for x in (106,118,137,149):
  rect(x,72,x+2,116,'chiesa2'); rect(x+2,72,x+3,116,'chiesa0')
# cornicione mediano
rect(104,90,152,92,'chiesa3'); rect(104,92,152,93,'chiesa0')
# finestre
for x in (110,143): rect(x,96,x+3,103,'legno'); put(x+1,95,'chiesa0')
for x in (122,131): rect(x,76,x+3,83,'fin2')
# portale con nicchia e statua
rect(123,100,133,116,'chiesa3'); rect(125,104,131,116,'legno'); rect(128,104,129,116,'nero')
rect(126,94,130,100,'chiesa0'); put(128,95,'chiesa3'); put(128,96,'chiesa3'); put(127,97,'chiesa3'); put(129,97,'chiesa3'); put(128,98,'chiesa3')
# luci della facciata
for x in (107,119,138,150):
  put(x,113,'luce'); put(x,89,'luce')
# campanile a destra
bx=158
rect(bx,40,bx+14,116,'chiesa1'); rect(bx+12,40,bx+14,116,'chiesa0')
rect(bx-1,62,bx+15,64,'chiesa3'); rect(bx-1,80,bx+15,82,'chiesa3'); rect(bx-1,40,bx+15,42,'chiesa3')
for y in range(44,52):
  for x in range(bx+3,bx+11):
    if (x-(bx+7))**2+(y-48)**2<=12: put(x,y,'chiesa3')
put(bx+7,48,'nero'); put(bx+7,47,'nero'); put(bx+8,48,'nero')
for x in (bx+3,bx+8):
  rect(x,66,x+3,77,'fin2'); put(x+1,65,'fin2')
for k in range(14):
  rect(bx+k//2,40-k,bx+14-k//2,41-k,'chiesa2' if k<12 else 'chiesa3')
rect(bx+6,24,bx+8,27,'chiesa3')
rect(bx+5,100,bx+9,116,'legno')
# sagrato e piazza
rect(0,116,W,140,'piazza1')
for y in range(116,140):
  for x in range(W):
    d=abs(x-128)/80
    c='piazza2' if d<0.35 else 'piazza1' if d<0.8 else 'piazza0'
    if (y-116)%6==0 or (x+((y-116)//6)*5)%10==0: c={'piazza2':'piazza1','piazza1':'piazza0','piazza0':'piazza0'}[c] if (x+y)%2 else c
    put(x,y,c)
# gradini a scacchi del sagrato
for y in range(116,121):
  for x in range(110,148):
    put(x,y,'chiesa3' if (x//2+y//2)%2==0 else 'nero')
rect(106,121,152,123,'chiesa2')
# alberello di natale e persone
for k in range(6): rect(141-k,108+k,142+k,109+k,'albero0')
put(141,107,'luce'); put(139,111,'fin'); put(143,112,'fin2')
for (x,c) in [(136,'nero'),(146,'casa0')]:
  rect(x,116,x+2,121,c); put(x,115,c)
# chiome illuminate degli alberi
for cx_ in (72,94,116,140,162,186):
  cy=126
  rect(cx_,128,cx_+2,139,'legno')
  for i in range(520):
    a=random.random()*6.28; r=random.random()**0.6*11
    x=int(cx_+1+math.cos(a)*r*1.0); y=int(cy+math.sin(a)*r*0.75)
    lum=(y-cy+9)/18*0.9+random.random()*0.25
    c='albero3' if lum>0.95 else 'albero2' if lum>0.7 else 'albero1' if lum>0.4 else 'albero0'
    put(x,y,c)
# balaustra
rect(56,138,204,140,'balaustra')
for x in range(57,204,3): rect(x,140,x+1,144,'balaustra')
rect(56,144,204,146,'balaustra')
# muro con archi e murales
rect(56,146,204,160,'balaustra0')
for i,ax in enumerate(range(62,200,24)):
  for y in range(148,160):
    for x in range(ax,ax+18):
      if y>152 or (x-(ax+8.5))**2/81+(y-152)**2/16<=1:
        put(x,y,'murale1' if (y>155 and (x+i)%5<3) else 'murale0')
# strade e lampioni ai lati
rect(0,118,56,160,'strada'); rect(204,118,W,160,'strada')

for (lx,ly) in [(12,118),(44,126),(214,120),(244,128)]:
  rect(lx,ly,lx+1,ly+20,'lampione'); rect(lx-1,ly-2,lx+2,ly,'luce')
  for y in range(ly-6,ly+22):
    for x in range(lx-10,lx+11):
      d=((x-lx)**2+((y-ly)*0.6)**2)**0.5
      if d<10 and px[x,y]==P['strada'] and dith(x,y,1-d/10): put(x,y,'strada1')
# stella luminosa (addobbo) sulla via di destra
for (dx,dy) in [(0,-2),(0,-1),(0,0),(0,1),(0,2),(-2,0),(-1,0),(1,0),(2,0),(-1,-1),(1,1),(1,-1),(-1,1)]:
  put(220+dx,104+dy,'luce')
img=img.resize((W*5,H*5),Image.NEAREST)
img.save(sys.argv[1] if len(sys.argv)>1 else '/tmp/prev/pixel_notte.png')
