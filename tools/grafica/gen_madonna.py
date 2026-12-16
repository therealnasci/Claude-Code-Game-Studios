# Madonna in pixel art (originale), tono sacro e solenne:
# proporzioni allungate, viso dipinto pixel per pixel con gli occhi bassi,
# manto blu oltremare con bordo d'oro, veste cremisi, corona, dodici stelle,
# luna sotto i piedi e nuvole scure. Tiene tre carte davanti al petto.
import math
import gen_sprite as g

VISO = [
  "....hhhhhhhh....",
  "..hhhHHhhHHhhh..",
  ".hhHHllhhllsdhh.",
  ".hhllllllsssssh.",
  "hhlllllllssssddh",
  "hhllbbblllsbbbdh",
  "hhlbllllllsssbdh",
  "hhleeeellseeeedh",
  "hhleiIwllsiIwedh",
  "hhllsddllssddsdh",
  "hhllllllnsssssdh",
  "hhllllllnssssddh",
  ".vlllllldnssdddv",
  ".vvllllldDsssdv.",
  ".vvllllssssssdv.",
  ".vvllllmMMmssdv.",
  "..vvlllllsssdv..",
  "...vvllssssdv...",
  "....vvdsssdvv...",
  ".....vvdddvv....",
]
COL_VISO = {'h':(104,52,34),'H':(150,84,52),'s':(238,210,192),'l':(252,232,216),'d':(212,172,156),
            'D':(176,134,122),'e':(60,34,30),'b':(120,70,48),'n':(200,156,140),'m':(206,110,110),'M':(160,62,70),
            'w':(246,242,236),'v':(206,186,150),'i':(110,66,42),'I':(28,18,18)}

def madonna():
  g.SW,g.SH=140,156
  s=g.S(); cx=70
  # luna crescente sotto i piedi e nuvole scure
  for (x,y,rx,ry) in [(44,146,18,8),(70,150,24,7),(96,146,18,8),(54,140,12,6),(86,140,12,6)]: s.ell(x,y,rx,ry,'nuvola')
  for y in range(128,142):
    for x in range(40,101):
      d1=((x-70)/30)**2+((y-128)/12)**2
      d2=((x-70)/27)**2+((y-123)/11)**2
      if d1<=1 and d2>1: s.p(x,y,'luna')
  # manto blu: scende dal capo, si apre sulle spalle e cade fino ai piedi
  s.poly([(cx-11,14),(cx+11,14),(cx+19,40),(cx+27,62),(cx+33,100),(cx+36,134),(cx-36,134),(cx-33,100),(cx-27,62),(cx-19,40)],'manto')
  # fodera interna più scura vicino alla veste
  s.poly([(cx-12,52),(cx+12,52),(cx+19,134),(cx-19,134)],'fodera')
  # veste cremisi
  s.poly([(cx-10,50),(cx+10,50),(cx+16,134),(cx-16,134)],'veste')
  # busto (veste) e collo
  s.poly([(cx-9,38),(cx+9,38),(cx+12,58),(cx-12,58)],'veste')
  s.rect(cx-2,34,cx+3,40,'pelle')
  # velo bianco sotto il manto, attorno al viso
  s.ell(cx,25,11,14,'velo')
  for k in range(40):
    a=math.pi*(0.15+0.7*k/39)
    s.px(cx+math.cos(a)*10.5,25-math.sin(a)*13.5+0*k,(214,170,80)) if k%2==0 else None
  # braccia: maniche cremisi che vanno verso il centro
  s.poly([(cx-19,42),(cx-13,40),(cx-4,60),(cx-10,64)],'manica')
  s.poly([(cx+19,42),(cx+13,40),(cx+4,60),(cx+10,64)],'manica')
  # pieghe profonde del manto (linee scure diagonali)
  for (x0,y0,x1,y1) in [(cx-22,64,cx-30,132),(cx-16,70,cx-22,132),(cx+22,64,cx+30,132),(cx+16,70,cx+23,132),(cx-26,90,cx-33,130),(cx+26,90,cx+33,130)]:
    for k in range(80):
      t=k/79; s.px(x0+(x1-x0)*t,y0+(y1-y0)*t,(16,30,70))
  for (x0,x1) in [(cx-4,cx-7),(cx+4,cx+7),(cx,cx)]:
    for y in range(66,134):
      t=(y-66)/68; s.px(x0+(x1-x0)*t,y,(96,18,32))
  # luce dall'alto a sinistra sul manto
  for (x0,y0,x1,y1) in [(cx-20,46,cx-27,100),(cx+18,44,cx+24,80)]:
    for k in range(60):
      t=k/59; s.px(x0+(x1-x0)*t,y0+(y1-y0)*t,(84,124,196))
  # bordo d'oro del manto
  for y in range(50,134):
    t=(y-50)/84
    s.px(cx-12-7*t,y,(222,170,64)); s.px(cx+12+7*t,y,(196,140,48))
  for x in range(cx-36,cx+37): s.px(x,133,(210,156,56))
  for y in range(16,48):
    t=(y-16)/32
    s.px(cx-11-8*t,y,(222,170,64)); s.px(cx+11+8*t,y,(196,140,48))
  # cintura d'oro
  s.rect(cx-11,62,cx+12,64,'oro')
  # carte tenute davanti al petto, in ventaglio
  for (dx,ang,seme,mat) in [(-10,-30,'coppa','carta1'),(10,30,'spada','carta3'),(0,0,'denaro','carta2')]:
    a=math.radians(ang); w,h=11,16; ccx,ccy=cx+dx,52+abs(dx)*0.25
    def ang_pts(w,h):
      return [(ccx+px*math.cos(a)-py*math.sin(a), ccy+px*math.sin(a)+py*math.cos(a)) for (px,py) in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]]
    s.poly(ang_pts(w+2,h+2),'bordo')
    s.poly(ang_pts(w,h),mat)
    sx,sy=int(ccx),int(ccy-1)
    if seme=='coppa':
      for (x,y) in [(-2,-2),(-1,-2),(0,-2),(1,-2),(2,-2),(-1,-1),(0,-1),(1,-1),(0,0),(0,1),(-1,2),(0,2),(1,2)]: s.px(sx+x,sy+y,(150,30,40))
    elif seme=='denaro':
      for y in range(-2,3):
        for x in range(-2,3):
          if x*x+y*y<=5: s.px(sx+x,sy+y,(200,140,40) if x*x+y*y>1 else (255,226,130))
    else:
      for y in range(-4,3): s.px(sx,sy+y,(50,80,150))
      s.px(sx-1,sy+1,(50,80,150)); s.px(sx+1,sy+1,(50,80,150)); s.px(sx,sy+3,(110,64,24)); s.px(sx,sy+4,(110,64,24))
  # mani affusolate che reggono le carte
  for (hx,dirx) in ((cx-8,-1),(cx+8,1)):
    s.ell(hx,61,3,2.2,'pelle')
    for k in range(3): s.px(hx-dirx*(1+k),59-k%2,(238,210,192))
  # corona d'oro a fiori, alta
  s.rect(cx-8,7,cx+9,12,'oro')
  for k in (-8,-4,0,4,8):
    s.rect(cx+k,2,cx+k+1,7,'oro'); s.ell(cx+k+0.5,2,1.4,1.4,'oro')
  s.rect(cx-1,-1,cx+2,2,'oro')
  for (x,c) in [(cx,(170,24,40)),(cx-5,(40,80,160)),(cx+5,(40,80,160))]: s.px(x,9,c)
  # dettagli di luce sulla corona
  for x in range(cx-8,cx+9,2): s.px(x,7,(255,236,160))
  mats={'nuvola':(66,72,104),'luna':(214,196,140),'manto':(34,62,124),'fodera':(22,36,80),'veste':(150,32,48),
        'manica':(136,28,44),'velo':(236,222,190),'pelle':(238,210,192),'oro':(214,160,52),'bordo':(120,80,36),
        'carta1':(246,238,216),'carta2':(250,244,228),'carta3':(240,230,206)}
  im=s.render(mats)
  # viso dipinto a mano (sopra il rendering)
  P=im.load(); ox,oy=cx-8,13
  for y,row in enumerate(VISO):
    for x,ch in enumerate(row):
      if ch!='.': P[ox+x,oy+y]=COL_VISO[ch]+(255,)
  return im
