# Fondale pixel art originale, versione dettagliata (320x200, x4 = 1280x800):
# la piazza della chiesa di notte, collina con case, mare a sinistra.
import random, math, sys
from PIL import Image
W,H=320,200
random.seed(21)
P={'c0':(10,16,40),'c1':(16,28,62),'c2':(24,44,90),'c3':(36,64,120),'c4':(56,88,140),'stella':(226,232,255),'luna':(240,236,210),
 'mare0':(10,28,64),'mare1':(20,48,96),'mare2':(46,84,138),'mare3':(110,140,180),'isola':(30,44,78),'isola1':(40,58,94),
 'coll0':(12,20,24),'coll1':(20,34,32),'coll2':(32,50,42),'coll3':(48,70,54),
 'muro0':(58,68,96),'muro1':(84,96,126),'muro2':(116,124,150),'muro3':(150,156,176),'ombraM':(40,46,72),
 'tet0':(66,40,46),'tet1':(98,56,54),'tet2':(132,76,62),
 'fin0':(255,214,130),'fin1':(255,176,86),'fin2':(255,240,190),'buio':(30,34,54),'pers0':(34,74,70),'pers1':(48,100,90),
 'ch0':(150,96,58),'ch1':(198,140,84),'ch2':(232,180,112),'ch3':(250,214,148),'ch4':(255,238,196),
 'cup0':(22,70,78),'cup1':(40,104,108),'cup2':(74,140,136),
 'rt0':(90,44,36),'rt1':(124,62,46),'rt2':(156,84,58),
 'legno0':(48,28,24),'legno1':(78,48,34),'nero':(8,10,20),
 'pz0':(120,86,60),'pz1':(170,126,82),'pz2':(208,164,108),'pz3':(234,198,140),
 'al0':(26,46,26),'al1':(52,84,30),'al2':(110,140,46),'al3':(186,190,76),'al4':(236,226,120),
 'bal0':(150,140,128),'bal1':(206,194,170),'bal2':(232,222,200),
 'mur0':(70,100,140),'mur1':(110,150,186),'mur2':(214,190,140),'mur3':(170,120,80),
 'str0':(30,30,46),'str1':(44,44,62),'str2':(70,66,80),'ferro':(22,22,32),'luce':(255,240,180),'rosso':(200,50,50),'rossoT':(150,40,50),
 'mat0':(110,64,48),'mat1':(146,90,64),'mat2':(176,118,84),'verdeI':(30,96,80),'verdeI1':(46,124,104),
 'auto0':(60,64,84),'auto1':(100,108,130),'auto2':(150,40,40),
}
img=Image.new('RGB',(W,H)); px=img.load()
B4=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
def put(x,y,c):
  x,y=int(x),int(y)
  if 0<=x<W and 0<=y<H: px[x,y]=P[c] if isinstance(c,str) else c
def get(x,y): return px[x,y] if 0<=x<W and 0<=y<H else None
def rect(x0,y0,x1,y1,c):
  for y in range(max(0,int(y0)),min(H,int(y1))):
    for x in range(max(0,int(x0)),min(W,int(x1))): put(x,y,c)
def dith(x,y,t): return t*16 > B4[y%4][x%4]+0.5
def ell(cx,cy,rx,ry,c):
  for y in range(int(cy-ry),int(cy+ry)+1):
    for x in range(int(cx-rx),int(cx+rx)+1):
      if ((x-cx)/rx)**2+((y-cy)/ry)**2<=1: put(x,y,c)
def glow(cx,cy,r,col,solo=None,f=0.6):
  for y in range(int(cy-r),int(cy+r)+1):
    for x in range(int(cx-r),int(cx+r)+1):
      d=((x-cx)**2+(y-cy)**2)**0.5
      if d<r and dith(x,y,(1-d/r)*f) and (solo is None or get(x,y) in [P[s] for s in solo]): put(x,y,col)
# ---------------- CIELO
bande=['c0','c1','c2','c3','c4']
for y in range(84):
  f=y/84*4; i=int(f); t=f-i
  for x in range(W): put(x,y,bande[min(i+1,4)] if dith(x,y,max(0,(t-0.55)/0.45)) else bande[i])
for i in range(55):
  x,y=random.randrange(W),random.randrange(50)
  put(x,y,'stella')
  if random.random()<0.12: put(x+1,y,'c3'); put(x-1,y,'c3'); put(x,y+1,'c3'); put(x,y-1,'c3')
ell(40,18,6,6,'luna'); ell(43,16,6,6,'c0')
# nuvola sottile
for x in range(60,130): put(x,40+int(math.sin(x*0.1)),'c3')
for x in range(70,110): put(x,39,'c4')
# ---------------- MARE (sinistra)
OR=70
for y in range(OR,140):
  for x in range(0,170):
    c='mare1' if y<OR+10 else 'mare0' if (x*3+y*7)%5==0 else 'mare1'
    if y>OR+20: c='mare0' if (x+y*2)%3 else 'mare1'
    put(x,y,c)
    if (x*7+y*13)%29==0: put(x,y,'mare2')
    if y<OR+6 and (x*5+y)%17==0: put(x,y,'mare3')
# isola lontana
for x in range(0,110):
  h=int(5+3*math.sin(x*0.09)+2*math.sin(x*0.23)) if x<90 else max(0,int(6-(x-90)*0.4))
  for y in range(OR-h,OR): put(x,y,'isola' if (x+y)%7 else 'isola1')
for x in range(30,90,9): put(x,OR-2,'fin1')
# riflesso luna
for y in range(OR+2,OR+40,2):
  for x in range(36,46):
    if random.random()<0.35: put(x+random.randint(-2,2),y,'mare3')
# costa con lucine
for x in range(0,96):
  yc=int(138-x*0.28)
  for y in range(yc,yc+3): put(x,y,'pz1' if y==yc else 'coll1')
  if x%6==0: put(x,yc-1,'fin0')
# ---------------- COLLINA (destra)
def cresta(x): return int(112-80*(1/(1+math.exp(-(x-200)*0.035)))-2*math.sin(x*0.15)-1.5*math.sin(x*0.41))
for x in range(80,W):
  top=cresta(x)
  for y in range(top,H): put(x,y,'coll1')
  put(x,top,'coll2')
for i in range(1400):
  x=random.randrange(80,W); y=cresta(x)+random.randrange(1,70)
  c=random.choice(['coll0','coll2','coll2','coll3'])
  put(x,y,c); 
  if c=='coll3': put(x+1,y,'coll2')
# strada a tornanti con lampioni
for k in range(3):
  for x in range(200+k*10,W):
    y=cresta(x)+10+k*14+int(3*math.sin(x*0.05+k))
    put(x,y,'str2')
    if x%9==0: put(x,y-1,'fin0')
# case sulla collina, a terrazze
case=[]
for i in range(150):
  x=random.randrange(96,W-6); y=cresta(x)+random.randrange(4,48)
  case.append((y,x))
case.sort()
for (y,x) in case:
  w=random.randint(7,14); h=random.randint(5,9)
  col=random.choice(['muro1','muro2','muro2','muro3'])
  rect(x,y,x+w,y+h,col); rect(x+w-2,y,x+w,y+h,'muro0')
  rt=random.random()
  if rt<0.5:
    rect(x-1,y-2,x+w+1,y,'tet1'); rect(x-1,y-2,x+w+1,y-1,'tet2')
  else:
    rect(x-1,y-1,x+w+1,y,'muro3')  # terrazzo piatto
  for fy in range(y+2,y+h-1,3):
    for fx in range(x+1,x+w-2,3):
      r=random.random()
      put(fx,fy,'fin0' if r<0.35 else 'fin1' if r<0.45 else 'buio')
  if random.random()<0.4: rect(x,y+h-1,x+w,y+h,'ferro')
# ---------------- PALAZZI DI MEZZO
def palazzo(x0,x1,top,bot,col,tetto='falde',piani=None,pers='pers0',luci=0.45):
  rect(x0,top,x1,bot,col)
  rect(x1-3,top,x1,bot,'ombraM' if col!='muro3' else 'muro1')
  for y in range(top,bot):
    for x in range(x0,x1-3):
      if random.random()<0.04: put(x,y,'muro1' if col!='muro1' else 'muro0')
  if tetto=='falde':
    for k in range(5):
      rect(x0-2+k,top-5+k,x1+2-k,top-4+k,'rt1' if k%2 else 'rt2')
    for x in range(x0,x1,3):
      for k in range(5): put(x+k*0,top-5+k,'rt0')
  elif tetto=='piatto':
    rect(x0-1,top-2,x1+1,top,'muro3')
    for x in range(x0,x1,2): put(x,top-3,'ferro')
  # cornice marcapiano
  ph=piani or 9
  y=top+3
  while y+7<bot:
    for fx in range(x0+3,x1-6,7):
      r=random.random()
      if r<luci:
        rect(fx,y,fx+3,y+5,'fin0'); put(fx+1,y+1,'fin2'); rect(fx,y+4,fx+3,y+5,'fin1')
      else:
        rect(fx,y,fx+3,y+5,'buio')
        if random.random()<0.5: rect(fx-1,y,fx,y+5,pers); rect(fx+3,y,fx+4,y+5,pers)
      # balconcino
      if random.random()<0.5:
        rect(fx-2,y+5,fx+5,y+6,'ferro'); put(fx-2,y+4,'ferro'); put(fx+4,y+4,'ferro')
    rect(x0,y+7,x1,y+8,'muro3' if col!='muro3' else 'muro2')
    y+=ph
palazzo(0,46,92,146,'muro2',luci=0.5)
palazzo(44,100,104,150,'muro3',pers='pers1',luci=0.55)
palazzo(98,122,112,150,'muro1',tetto='piatto')
palazzo(226,262,98,150,'muro3',luci=0.5)
palazzo(260,300,108,152,'muro2',luci=0.5)
palazzo(298,322,96,152,'muro1',tetto='piatto')
# ---------------- CHIESA
CX=164; FX0,FX1=132,196; FT=94; FB=150
# falde dei tetti della navata dietro la facciata
for k in range(22):
  rect(FX0-14+k,FT+8+k*0,FX0,FT+9,'rt1') if False else None
for y in range(FT-2,FB):
  for x in range(FX0-16,FX0):
    if y> FT+8+(FX0-x)*0.6: put(x,y,'rt1' if (x+y)%4 else 'rt0')
  for x in range(FX1,FX1+16):
    if y> FT+8+(x-FX1)*0.6: put(x,y,'rt1' if (x-y)%4 else 'rt0')
# tamburo e cupola
rect(CX-14,FT-22,CX+14,FT-8,'ch1'); rect(CX+8,FT-22,CX+14,FT-8,'ch0')
for x in range(CX-12,CX+12,5): rect(x,FT-19,x+2,FT-12,'fin1')
for y in range(FT-40,FT-21):
  for x in range(CX-18,CX+19):
    d=((x-CX)/18)**2+((y-(FT-21))/18)**2
    if d<=1:
      c='cup2' if x<CX-6 else 'cup1' if x<CX+5 else 'cup0'
      if (x-CX)%6==0: c='cup0'
      put(x,y,c)
rect(CX-3,FT-46,CX+3,FT-39,'ch2'); rect(CX-4,FT-47,CX+4,FT-46,'ch3'); rect(CX-1,FT-52,CX+1,FT-47,'ch3'); rect(CX-2,FT-50,CX+3,FT-49,'ch3')
# facciata: luce dal basso
for y in range(FT,FB):
  for x in range(FX0,FX1):
    t=(y-FT)/(FB-FT)
    c='ch3' if t>0.66 else 'ch2' if t>0.3 else 'ch1'
    if t>0.3 and t<=0.66 and dith(x,y,(t-0.3)/0.36*0.6): c='ch3'
    if t<=0.3 and dith(x,y,t/0.3*0.5): c='ch2'
    put(x,y,c)
# frontone
TT=FT-20
for y in range(TT,FT):
  half=(y-TT)/(FT-TT)*(FX1-FX0+8)/2
  for x in range(int(CX-half),int(CX+half)+1):
    put(x,y,'ch3' if abs(x-CX)<half-3 and y<FT-2 else 'ch4')
for y in range(TT,FT):
  half=(y-TT)/(FT-TT)*(FX1-FX0+8)/2
  put(CX-half,y,'ch4'); put(CX+half,y,'ch4'); put(CX+half-1,y,'ch1')
ell(CX,FT-7,3,3,'ch1'); ell(CX,FT-7,2,2,'fin1'); put(CX,FT-7,'fin2')
rect(FX0-4,FT,FX1+4,FT+3,'ch4'); rect(FX0-4,FT+3,FX1+4,FT+4,'ch0')
for x in range(FX0-4,FX1+4,3): put(x,FT+2,'ch2')
# acroteri
for ax in (FX0-2,FX1+1): rect(ax,FT-4,ax+2,FT,'ch4'); put(ax+1,FT-5,'ch4')
# lesene con capitelli (due ordini)
MID=FT+28
for lx in (FX0,FX0+12,FX1-15,FX1-3):
  rect(lx,FT+4,lx+3,FB,'ch4'); rect(lx+2,FT+4,lx+3,FB,'ch1')
  rect(lx-1,MID-3,lx+4,MID-1,'ch4'); rect(lx-1,FT+4,lx+4,FT+6,'ch4')
  rect(lx-1,FB-4,lx+4,FB,'ch3')
rect(FX0-2,MID-1,FX1+2,MID+2,'ch4'); rect(FX0-2,MID+2,FX1+2,MID+3,'ch0')
# volute laterali tra i due ordini
for (vx,dirx) in ((FX0-1,-1),(FX1,1)):
  for k in range(8): put(vx+dirx*(k//2),MID-1-k,'ch4')
# finestre ordine superiore
for wx in (CX-12,CX+8):
  rect(wx-1,FT+9,wx+5,FT+22,'ch4'); rect(wx,FT+10,wx+4,FT+21,'fin1'); rect(wx+1,FT+11,wx+3,FT+20,'fin0')
  rect(wx-2,FT+8,wx+6,FT+9,'ch4')
# portale
rect(CX-8,MID+10,CX+8,FB,'ch4')
rect(CX-6,MID+13,CX+6,FB,'legno0')
for y in range(MID+11,MID+14):
  for x in range(CX-6,CX+7):
    if ((x-CX)/6)**2+((y-(MID+14))/3)**2<=1: put(x,y,'legno0')
rect(CX-1,MID+14,CX+1,FB,'nero')
for y in range(MID+16,FB-1,4): put(CX-4,y,'legno1'); put(CX+3,y,'legno1')
# timpanino e nicchia con statua
for k in range(5): rect(CX-10+k*2,MID+9-k,CX+11-k*2,MID+10-k,'ch4')
rect(CX-3,MID+1,CX+4,MID+5,'ch1')
rect(CX-1,MID+1,CX+2,MID+5,'ch4'); put(CX,MID,'ch4'); put(CX,MID-1,'fin2')
# finestre ordine inferiore
for wx in (FX0+5,FX1-11):
  rect(wx,MID+12,wx+4,MID+24,'legno0'); rect(wx-1,MID+11,wx+5,MID+12,'ch4')
  ell(wx+2,MID+11,2,2,'legno0')
# fari a terra
for lx in (FX0+2,FX0+14,FX1-13,FX1-1): glow(lx,FB-1,6,'ch4',solo=['ch3','ch2'],f=0.8)
# ---------------- CAMPANILE
BX0,BX1=204,222; BT=52
rect(BX0,BT,BX1,FB,'ch2'); rect(BX1-4,BT,BX1,FB,'ch1')
for y in range(BT+60,FB):
  for x in range(BX0,BX1-4):
    if dith(x,y,(y-BT-60)/40): put(x,y,'ch3')
for cy_ in (BT,BT+20,BT+44,BT+64):
  rect(BX0-2,cy_,BX1+2,cy_+2,'ch4'); rect(BX0-2,cy_+2,BX1+2,cy_+3,'ch0')
# orologio
ell(CX0:=(BX0+BX1)//2-1, BT+10,5,5,'ch4'); ell(CX0,BT+10,4,4,'fin2')
put(CX0,BT+7,'nero'); put(CX0,BT+8,'nero'); put(CX0,BT+9,'nero'); put(CX0+1,BT+10,'nero'); put(CX0+2,BT+10,'nero'); put(CX0,BT+10,'nero')
rect(BX0+2,BT+17,BX1-2,BT+19,'ch1')   # fascia iscrizione
for x in range(BX0+3,BX1-3,2): put(x,BT+18,'ch0')
# cella campanaria con due bifore illuminate e campane
for ox in (BX0+3,BX0+10):
  rect(ox,BT+25,ox+5,BT+40,'ch4')
  rect(ox+1,BT+27,ox+4,BT+39,'fin1'); ell(ox+2.5,BT+27,1.5,1.5,'fin1')
  ell(ox+2.5,BT+32,1.5,2,'mat0'); put(ox+2,BT+35,'mat0'); put(ox+3,BT+35,'mat0')
# finestrella e porta
rect(BX0+6,BT+50,BX0+10,BT+58,'fin1'); rect(BX0+5,FB-14,BX0+11,FB,'legno0')
# guglia piramidale
for k in range(26):
  half=(BX1-BX0+4)/2*(1-k/26)
  cxb=(BX0+BX1)/2-0.5
  for x in range(int(cxb-half),int(cxb+half)+1):
    put(x,BT-1-k,'ch3' if x<cxb else 'ch1')
rect(BX0-2,BT-2,BX1+2,BT,'ch4')
rect(int((BX0+BX1)/2)-1,BT-33,int((BX0+BX1)/2),BT-26,'ch4'); rect(int((BX0+BX1)/2)-3,BT-31,int((BX0+BX1)/2)+2,BT-30,'ch4')
# corpo basso tra chiesa e campanile
rect(FX1+16,120,BX0,FB,'ch1'); rect(FX1+18,130,FX1+22,140,'fin1')
rect(BX1,118,BX1+6,FB,'muro2')
# ---------------- SAGRATO E PIAZZA
PY=150
for y in range(PY,186):
  for x in range(0,W):
    d=abs(x-CX)/110+(y-PY)/90
    c='pz3' if d<0.35 else 'pz2' if d<0.7 else 'pz1' if d<1.05 else 'pz0'
    if ((y-PY)%7==0 or (x+((y-PY)//7)*4)%11==0) and (x+y)%2==0:
      c={'pz3':'pz2','pz2':'pz1','pz1':'pz0','pz0':'pz0'}[c]
    put(x,y,c)
# gradini a scacchi (prospettiva)
for i,y in enumerate(range(PY,PY+8)):
  x0=FX0-4-i*2; x1=FX1+4+i*2
  for x in range(x0,x1):
    put(x,y,'ch4' if ((x-CX)//3+y//2)%2==0 else 'nero')
rect(FX0-22,PY+8,FX1+22,PY+10,'ch3'); rect(FX0-22,PY+10,FX1+22,PY+11,'ch0')
# albero di natale
TX=186
for k in range(14):
  rect(TX-k//2,PY-8+k,TX+k//2+1,PY-7+k,'al0' if k%3 else 'al1')
put(TX,PY-9,'luce'); put(TX,PY-10,'luce')
for k in range(18):
  put(TX+random.randint(-k//3,k//3),PY-7+random.randint(0,13),random.choice(['fin0','rosso','fin2','mur1']))
# persone
def persona(x,y,col,testa='pz0'):
  rect(x,y-5,x+2,y,col); put(x,y-6,testa); put(x+1,y-6,testa); put(x,y-7,'legno0'); put(x+1,y-7,'legno0')
  put(x,y,'nero'); put(x+1,y,'nero')
persona(176,PY+4,'mur0'); persona(180,PY+4,'rossoT'); persona(183,PY+5,'legno1')
persona(120,PY+16,'auto0'); persona(242,PY+20,'verdeI')
# panchine e vasi
for bx in (100,140,190,226):
  rect(bx,PY+24,bx+10,PY+25,'legno1'); put(bx,PY+26,'ferro'); put(bx+9,PY+26,'ferro')
for vx in (112,214):
  rect(vx,PY-4,vx+4,PY,'mat1'); ell(vx+2,PY-6,3,2,'al1')
# ---------------- ALBERI ILLUMINATI
TY=172
for (tx,r) in [(78,13),(102,14),(128,13),(154,14),(180,13),(206,14),(232,13),(254,12)]:
  rect(tx,TY,tx+2,TY+14,'mat0'); put(tx+1,TY,'mat1')
  for y in range(TY+2,TY+14,2): put(tx+(y//2)%3,y,'luce')   # lucine sul tronco
  for i in range(int(r*r*4.2)):
    a=random.random()*6.28; rr=random.random()**0.55*r
    x=tx+1+math.cos(a)*rr*1.05; y=TY-6+math.sin(a)*rr*0.8
    lum=(y-(TY-6)+r*0.8)/(r*1.6)*0.85+random.random()*0.3
    c='al4' if lum>1.0 else 'al3' if lum>0.8 else 'al2' if lum>0.55 else 'al1' if lum>0.3 else 'al0'
    put(x,y,c)
  for k in range(5): put(tx+random.randint(-r+2,r-2),TY-6+random.randint(-r//2,r//2),'fin2')
# ---------------- BALAUSTRA E MURO CON ARCHI DIPINTI
BY=186
rect(60,BY,262,BY+2,'bal2'); rect(60,BY+2,262,BY+3,'bal0')
for x in range(62,262,3):
  rect(x,BY+3,x+2,BY+7,'bal1'); put(x+1,BY+4,'bal0'); put(x,BY+5,'bal2')
rect(60,BY+7,262,BY+8,'bal2')
rect(60,BY+8,262,H,'bal0')
for i,ax in enumerate(range(66,256,32)):
  for y in range(BY+9,H):
    for x in range(ax,ax+26):
      if y>BY+14 or ((x-(ax+12.5))/13)**2+((y-(BY+14))/5)**2<=1:
        c='mur1' if y<BY+15 else 'mur0' if y<BY+18 else 'mur2'
        if i%2==0 and y==BY+15 and abs(x-(ax+18))<3: c='mur2'  # barca
        if i%2==1 and BY+11<y<BY+16 and abs(x-(ax+6))<3: c='mur3'  # casetta
        put(x,y,c)
  rect(ax-1,BY+9,ax,H,'bal1'); rect(ax+26,BY+9,ax+27,H,'bal1')
# ---------------- STRADE AI LATI, AUTO, LAMPIONI
for y in range(146,H):
  for x in list(range(0,60))+list(range(262,W)):
    if y>150 or x<44 or x>270:
      put(x,y,'str0' if (x*3+y)%11 else 'str1')
for y in range(150,H,4):
  put(272+(y-150)//6,y,'str2'); put(273+(y-150)//6,y,'str2')
def auto(x,y,col):
  rect(x,y-4,x+12,y,col); rect(x+3,y-7,x+10,y-4,col); rect(x+4,y-6,x+9,y-4,'muro0')
  rect(x+2,y,x+4,y+1,'nero'); rect(x+8,y,x+10,y+1,'nero'); put(x+12,y-3,'luce')
auto(276,168,'auto1'); auto(290,184,'auto0'); auto(8,176,'auto2')
# scia rossa dei fanalini
for k in range(40): put(300+k*0.4,150+k,'rosso' if k%3 else 'rossoT'); put(301+k*0.4,150+k,'rossoT')
for (lx,ly) in [(30,150),(50,170),(268,152),(310,170)]:
  rect(lx,ly,lx+1,ly+22,'ferro'); rect(lx-2,ly-3,lx+3,ly,'ferro'); rect(lx-1,ly-2,lx+2,ly,'luce')
  glow(lx,ly+8,14,'str2',solo=['str0','str1'],f=0.7)
# stella luminosa
SX,SY=286,128
for k in range(-5,6):
  put(SX+k,SY,'luce'); put(SX,SY+k,'luce')
  if abs(k)<4: put(SX+k,SY+k,'fin2'); put(SX+k,SY-k,'fin2')
rect(SX,SY+6,SX+1,152,'ferro')
# ---------------- PALAZZO IN PRIMO PIANO A SINISTRA (pietra e mattoni, persiane verdi)
LX0,LX1,LT=0,62,150
for y in range(LT,H):
  for x in range(LX0,LX1):
    c='mat1'
    if (y-LT)%4==0: c='mat0'
    elif (x+((y-LT)//4)*3)%7==0: c='mat0'
    elif random.random()<0.08: c='mat2'
    put(x,y,c)
rect(LX1-3,LT,LX1,H,'mat0')
for k in range(7): rect(LX0-2+k,LT-7+k,LX1+2-k,LT-6+k,'rt2' if k%2 else 'rt1')
for x in range(LX0,LX1,3):
  for k in range(7): put(x+k//3,LT-7+k,'rt0')
for fx in (8,26,44):
  rect(fx-1,LT+6,fx+9,LT+20,'bal1')
  rect(fx,LT+7,fx+4,LT+19,'verdeI'); rect(fx+4,LT+7,fx+8,LT+19,'verdeI1')
  for y in range(LT+8,LT+19,2): rect(fx,y,fx+8,y+1,'verdeI' if y%4 else 'pers0')
  rect(fx-2,LT+19,fx+10,LT+20,'ferro'); 
  for x in range(fx-2,fx+10,2): put(x,LT+20,'ferro'); put(x,LT+21,'ferro')
  rect(fx-2,LT+22,fx+10,LT+23,'ferro')
rect(LX0,LT+28,LX1,LT+30,'bal1')
for fx in (12,40):
  rect(fx-1,LT+34,fx+11,H,'bal1'); rect(fx,LT+35,fx+10,H,'verdeI')
  ell(fx+5,LT+35,5,3,'verdeI'); rect(fx+5,LT+36,fx+6,H,'pers0')
glow(8,LT+30,12,'mat2',solo=['mat1','mat0'],f=0.5)
img=img.resize((W*4,H*4),Image.NEAREST)
img.save(sys.argv[1] if len(sys.argv)>1 else '/tmp/prev/pixel_notte2.png')
