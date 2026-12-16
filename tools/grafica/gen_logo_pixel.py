# Logo pixel art di Cotrari, stile titolo da JRPG classico (originale).
import math, sys
sys.path.insert(0,'/home/user/tools')
from gen_madonna import madonna
from PIL import Image, ImageDraw, ImageFont
W,H=240,190
img=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
ORO=[(255,248,206),(255,224,120),(236,176,60),(186,118,34),(120,70,26)]
BLU=(18,22,52); BLU2=(40,56,110)
CX,CY=120,40
# raggiera grande dietro la Madonna
for i in range(64):
  a=math.pi*2*i/64
  r0=16; r1=76 if i%2==0 else 58
  for t in range(r0,r1):
    x=CX+math.cos(a)*t; y=CY-math.sin(a)*t
    if 0<=int(x)<W and 0<=int(y)<H:
      col=ORO[0] if t<r0+10 else ORO[1] if t<r1-14 else ORO[2] if t<r1-5 else ORO[3]
      img.putpixel((int(x),int(y)),col+(255,))
md=madonna()
img.alpha_composite(md,(CX-70,CY-36))
# dodici stelle attorno al capo
for k in range(12):
  a=math.pi*(0.08+0.84*k/11)
  sx_,sy_=int(CX+math.cos(a)*30),int(CY-8-math.sin(a)*24)
  for (dx,dy) in [(0,0),(1,0),(-1,0),(0,1),(0,-1)]:
    img.putpixel((sx_+dx,sy_+dy),(255,244,200,255) if (dx,dy)==(0,0) else (236,190,90,255))
# scritta COTRARI: font senza sfumature, riempimento metallico, contorno e ombra
font=ImageFont.truetype('/tmp/fonts/Cinzel-SemiBold.ttf',34)
txt='COTRARI'
m=Image.new('L',(W,H),0); md=ImageDraw.Draw(m); md.fontmode='1'
bb=md.textbbox((0,0),txt,font=font)
spazio=3; larg=sum(md.textbbox((0,0),c,font=font)[2] for c in txt)+spazio*(len(txt)-1)
x=(W-larg)//2; ty=128
for c in txt:
  md.text((x,ty-bb[1]),c,font=font,fill=255)
  x+=md.textbbox((0,0),c,font=font)[2]+spazio
mp=m.load(); P=img.load()
th=bb[3]-bb[1]
def dentro(x,y): return 0<=x<W and 0<=y<H and mp[x,y]>0
# ombra e contorno
for y in range(H):
  for x in range(W):
    if dentro(x-2,y-2) and not dentro(x,y): P[x,y]=BLU2+(255,)
for y in range(H):
  for x in range(W):
    if not dentro(x,y) and any(dentro(x+dx,y+dy) for dx in (-1,0,1) for dy in (-1,0,1)): P[x,y]=BLU+(255,)
for y in range(H):
  for x in range(W):
    if dentro(x,y):
      t=(y-ty)/max(1,th)
      c=ORO[0] if t<0.22 else ORO[1] if t<0.5 else ORO[2] if t<0.78 else ORO[3]
      if t>=0.5 and t<0.56: c=ORO[0]   # riga di luce metallica
      if not dentro(x,y-1): c=ORO[0]
      P[x,y]=c+(255,)
# sottotitolo in caratteri pixel 3x5
G={'U':['101','101','101','101','111'],'N':['1001','1101','1011','1001','1001'],'R':['110','101','110','101','101'],
'O':['111','101','101','101','111'],'G':['111','100','101','101','111'],'E':['111','100','110','100','111'],
'L':['100','100','100','100','111'],'I':['111','010','010','010','111'],'K':['101','101','110','101','101'],
'D':['110','101','101','101','110'],'S':['111','100','111','001','111'],'C':['111','100','100','100','111'],
'P':['111','101','111','100','100'],'A':['111','101','111','101','101'],' ':['000','000','000','000','000']}
sub='UN ROGUELIKE DI SCOPA'
sx=(W-(sum(len(G[c][0])+2 for c in sub)-2))//2; sy=ty+th+8
for c in sub:
  g=G[c]
  gw=len(g[0])
  for yy in range(5):
    for xx in range(gw):
      if g[yy][xx]=='1':
        for dx in (-1,0,1):
          for dy in (-1,0,1):
            X,Y=sx+xx+dx,sy+yy+dy
            if P[X,Y][3]==0 or P[X,Y][:3]==BLU2: P[X,Y]=BLU+(255,)
  for yy in range(5):
    for xx in range(gw):
      if g[yy][xx]=='1': P[sx+xx,sy+yy]=(244,240,255,255)
  sx+=gw+2
# lineette ai lati del sottotitolo
for k in range(14):
  for lx in ((W-(len(sub)*5-1))//2-18+k, (W+(len(sub)*5-1))//2+4+k):
    P[lx,sy+2]=ORO[2]+(255,)
img.save(sys.argv[1] if len(sys.argv)>1 else '/tmp/prev/logo_pixel.png')
img.resize((W*4,H*4),Image.NEAREST).save('/tmp/prev/logo_pixel_x4.png')
