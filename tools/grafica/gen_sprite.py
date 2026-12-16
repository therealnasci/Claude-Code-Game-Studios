# Sprite originali dei personaggi di Cotrari (pixel art, contorno scuro, ombre morbide).
import math, sys, os
from PIL import Image
SW,SH=36,60
OUT=(16,10,16)
def ramp(c):  # luce, medio, ombra, ombra profonda
  r,g,b=c
  f=lambda k,add=(0,0,0): tuple(max(0,min(255,int(v*k+a))) for v,a in zip(c,add))
  return [f(1.22,(14,10,4)),c,f(0.72,(0,0,10)),f(0.5,(0,0,14))]
class S:
  def __init__(s): s.m=[[None]*SW for _ in range(SH)]; s.fix={}
  def p(s,x,y,mat):
    x,y=int(x),int(y)
    if 0<=x<SW and 0<=y<SH: s.m[y][x]=mat
  def rect(s,x0,y0,x1,y1,mat):
    for y in range(int(y0),int(y1)):
      for x in range(int(x0),int(x1)): s.p(x,y,mat)
  def ell(s,cx,cy,rx,ry,mat):
    for y in range(int(cy-ry-1),int(cy+ry+2)):
      for x in range(int(cx-rx-1),int(cx+rx+2)):
        if ((x+0.5-cx)/rx)**2+((y+0.5-cy)/ry)**2<=1: s.p(x,y,mat)
  def poly(s,pts,mat):
    xs=[q[0] for q in pts]; ys=[q[1] for q in pts]
    for y in range(int(min(ys)),int(max(ys))+1):
      for x in range(int(min(xs)),int(max(xs))+1):
        X,Y=x+0.5,y+0.5; inside=False; j=len(pts)-1
        for i in range(len(pts)):
          xi,yi=pts[i]; xj,yj=pts[j]
          if (yi>Y)!=(yj>Y) and X<(xj-xi)*(Y-yi)/(yj-yi)+xi: inside=not inside
          j=i
        if inside: s.p(x,y,mat)
  def px(s,x,y,col): s.fix[(int(x),int(y))]=col  # pixel di dettaglio (colore esatto)
  def render(s,mats):
    img=Image.new('RGBA',(SW,SH),(0,0,0,0)); P=img.load()
    for y in range(SH):
      for x in range(SW):
        m=s.m[y][x]
        if m is None: continue
        R=ramp(mats[m])
        # ombreggiatura: luce da sinistra-alto, ombra a destra e verso il basso del materiale
        left=x-1>=0 and s.m[y][x-1]==m; right=x+1<SW and s.m[y][x+1]==m
        up=y-1>=0 and s.m[y-1][x]==m; down=y+1<SH and s.m[y+1][x]==m
        c=R[1]
        # distanza dal bordo destro dello stesso materiale
        dr=0
        while x+dr+1<SW and s.m[y][x+dr+1]==m and dr<6: dr+=1
        dl=0
        while x-dl-1>=0 and s.m[y][x-dl-1]==m and dl<6: dl+=1
        if dr<=1 and dl>=2: c=R[2]
        if not right and dl>=3: c=R[3] if not down else R[2]
        if (not left or not up) and dr>=2: c=R[0]
        if not down and up and dl>=1 and dr>=1: c=R[2]
        P[x,y]=c+(255,)
        # contorno interno tra materiali diversi: scurisci il lato sotto/destra
        if (y-1>=0 and s.m[y-1][x] not in (None,m) and m not in ('pelle','occhio')) : P[x,y]=R[3]+(255,)
    for (x,y),col in s.fix.items():
      if 0<=x<SW and 0<=y<SH: P[x,y]=col+(255,)
    # contorno esterno
    out=img.copy(); Q=out.load()
    for y in range(SH):
      for x in range(SW):
        if P[x,y][3]==0:
          for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            X,Y=x+dx,y+dy
            if 0<=X<SW and 0<=Y<SH and P[X,Y][3]>0: Q[x,y]=OUT+(255,); break
    # ombra a terra
    sh=Image.new('RGBA',(SW,SH),(0,0,0,0)); Sp=sh.load()
    for x in range(SW):
      for y in range(SH-4,SH):
        if ((x+0.5-SW/2)/11)**2+((y+0.5-(SH-2.5))/2)**2<=1: Sp[x,y]=(20,10,20,110)
    sh.alpha_composite(out)
    return sh

# --- Tono serio: proporzioni adulte, visi asciutti, colori sobri -------------
SK={'chiara':(222,180,150),'olivastra':(198,146,108),'scura':(166,112,80),'anziana':(206,162,134)}
NERO=(26,18,20); BIANCO=(232,226,214)
HX,HY,HRX,HRY=18,12,5.4,6.6     # testa: centro e raggi
TOP=20                          # inizio del busto

def testa(s,cx=HX,cy=HY):
  s.ell(cx,cy-0.5,HRX,HRY-1,'pelle')
  s.poly([(cx-HRX+0.3,cy),(cx+HRX-0.3,cy),(cx+3,cy+5.5),(cx-2,cy+6.5),(cx+1.5,cy+6.5)],'pelle')
  s.rect(cx-1,cy+5,cx+2,TOP+1,'pelle')   # collo

def faccia(s,cx=HX,ey=HY,occhi=NERO,baffi=None,barba=None,rughe=False,occhiali=False,
           bocca=(120,62,56),sopracc=(50,34,30),pelle=None):
  sh=tuple(int(v*0.78) for v in (pelle or (200,150,120)))
  # occhi stretti e sopracciglia aggrottate: sguardo serio
  for (bianco,nero) in ((cx-3,cx-2),(cx+3,cx+2)):
    s.px(bianco,ey,(214,204,194)); s.px(nero,ey,occhi)
    s.px(bianco,ey-2,sopracc); s.px(nero,ey-2,sopracc)
  s.px(cx-1,ey-1,sopracc); s.px(cx+1,ey-1,sopracc)
  # naso e bocca
  s.px(cx,ey+2,sh); s.px(cx+1,ey+2,sh)
  s.px(cx-1,ey+4,bocca); s.px(cx,ey+4,bocca); s.px(cx+1,ey+4,bocca)
  if rughe:
    s.px(cx-3,ey+3,sh); s.px(cx+4,ey+3,sh); s.px(cx-1,ey-3,sh); s.px(cx+1,ey-3,sh)
  if baffi:
    for k in range(-2,3): s.px(cx+k,ey+3,baffi)
    s.px(cx-2,ey+4,baffi); s.px(cx+2,ey+4,baffi)
  if barba:
    s.poly([(cx-5,ey+2),(cx+6,ey+2),(cx+5,ey+6),(cx+2,ey+8),(cx-1,ey+8),(cx-4,ey+6)],'barba')
    for k in range(-1,2): s.px(cx+k,ey+4,bocca)
    for k in range(-2,3): s.px(cx+k,ey+3,tuple(int(v*0.8) for v in (60,44,38)))
  if occhiali:
    for ox in (-4,1):
      for k in range(4): s.px(cx+ox+k,ey-1,(30,30,40)); s.px(cx+ox+k,ey+1,(30,30,40))
      s.px(cx+ox,ey,(30,30,40)); s.px(cx+ox+3,ey,(30,30,40))
    s.px(cx,ey-1,(30,30,40))

def corpo(s,cx=HX,top=TOP,w=8,h=17,giacca='giacca',gambe='pant',scarpe='scarpe',gonna=False,braccia=None,gamba_h=17):
  braccia=braccia or giacca
  sp=w; vita=w-2
  s.poly([(cx-2,top),(cx+3,top),(cx+sp-1,top+1),(cx+sp,top+4),(cx+vita+1,top+h),(cx-vita,top+h),(cx-sp+1,top+4),(cx-sp+2,top+1)],giacca)
  s.ell(cx-sp+1.5,top+3.5,2.4,2.6,braccia); s.ell(cx+sp-0.5,top+3.5,2.4,2.6,braccia)
  s.poly([(cx-sp-1,top+4),(cx-sp+2,top+4),(cx-sp+1,top+h+1),(cx-sp-2,top+h+1)],braccia)
  s.poly([(cx+sp-1,top+4),(cx+sp+2,top+4),(cx+sp+2,top+h+1),(cx+sp-1,top+h+1)],braccia)
  s.ell(cx-sp-0.5,top+h+2,1.7,1.9,'pelle'); s.ell(cx+sp+0.5,top+h+2,1.7,1.9,'pelle')
  fy=top+h+gamba_h
  if gonna:
    s.poly([(cx-vita,top+h-1),(cx+vita+1,top+h-1),(cx+vita+3,fy-2),(cx-vita-2,fy-2)],gonna)
    s.rect(cx-4,fy-2,cx-1,fy+1,scarpe); s.rect(cx+2,fy-2,cx+5,fy+1,scarpe)
  else:
    s.poly([(cx-vita,top+h),(cx,top+h),(cx-1,fy),(cx-vita,fy)],gambe)
    s.poly([(cx+1,top+h),(cx+vita+1,top+h),(cx+vita+1,fy-1),(cx+2,fy-1)],gambe)
    s.rect(cx-vita-2,fy-1,cx,fy+2,scarpe)
    s.rect(cx+2,fy-2,cx+vita+3,fy+1,scarpe)

PERS={}
def personaggio(f):
  PERS[f.__name__]=f; return f

def coppola(s,col='coppola'):
  s.ell(HX,6,6,2.6,col); s.rect(HX-6,6,HX+6,8,col); s.rect(HX-1,8,HX+9,9,col)

@personaggio
def cotraru():
  s=S(); cx=HX
  corpo(s,giacca='camicia',gambe='pant',scarpe='scarpe')
  for y in range(TOP+1,TOP+17): s.p(cx-3,y,'bretelle'); s.p(cx+4,y,'bretelle')
  s.rect(cx-6,TOP+3,cx-2,TOP+4,'camicia')
  testa(s); s.ell(cx,7,5.8,3,'capelli'); s.rect(cx-6,7,cx-4,12,'capelli')
  coppola(s)
  faccia(s,pelle=SK['olivastra'])
  return s,{'pelle':SK['olivastra'],'camicia':(214,206,188),'pant':(92,72,54),'scarpe':(46,32,28),'bretelle':(110,40,38),'capelli':(36,26,22),'coppola':(78,76,74),'barba':(50,36,30)}

@personaggio
def gioielliere():
  s=S(); cx=HX
  corpo(s,giacca='gilet',gambe='pant',scarpe='scarpe',braccia='camicia')
  s.poly([(cx-2,TOP),(cx+3,TOP),(cx,TOP+6)],'camicia'); s.rect(cx,TOP,cx+1,TOP+6,'cravatta')
  testa(s); s.ell(cx,6.5,5.8,3.2,'capelli'); s.rect(cx-6,6,cx-4,11,'capelli'); s.rect(cx+5,6,cx+7,11,'capelli')
  faccia(s,baffi=(34,24,22),pelle=SK['chiara'])
  for k in range(7): s.px(cx-6+k,TOP+9+(k%2),(214,176,70))
  s.px(cx+9,TOP+19,(230,190,80))
  return s,{'pelle':SK['chiara'],'gilet':(56,36,54),'camicia':(214,208,196),'cravatta':(110,30,36),'pant':(36,34,44),'scarpe':(22,18,20),'capelli':(28,24,24),'barba':(34,24,22)}

@personaggio
def nonna():
  s=S(); cx=HX
  corpo(s,top=TOP+1,h=14,giacca='scialle',gonna='vestito',scarpe='scarpe',braccia='vestito',gamba_h=19)
  s.poly([(cx-6,TOP+12),(cx+6,TOP+12),(cx+5,TOP+32),(cx-5,TOP+32)],'grembiule')
  testa(s,cy=HY+1)
  s.ell(cx,HY-1,6.8,5.5,'fazzoletto'); s.ell(cx,HY+2,5.3,4,'pelle')
  s.rect(cx-7,HY-1,cx-4,HY+8,'fazzoletto'); s.rect(cx+5,HY-1,cx+8,HY+8,'fazzoletto')
  s.poly([(cx-4,HY+7),(cx+5,HY+7),(cx,HY+11)],'fazzoletto')
  faccia(s,ey=HY+1,rughe=True,sopracc=(150,140,136),pelle=SK['anziana'])
  s.rect(cx+10,TOP+15,cx+12,57,'bastone'); s.rect(cx+8,TOP+15,cx+12,TOP+16,'bastone')
  return s,{'pelle':SK['anziana'],'scialle':(40,36,42),'vestito':(24,22,28),'grembiule':(66,62,74),'scarpe':(22,18,20),'fazzoletto':(30,26,32),'bastone':(90,60,38),'barba':(0,0,0)}

@personaggio
def massaru():
  s=S(); cx=HX
  corpo(s,w=9,giacca='camicia',gambe='pant',scarpe='stivali')
  s.poly([(cx-8,TOP+1),(cx-3,TOP+1),(cx-3,TOP+17),(cx-7,TOP+17)],'gilet'); s.poly([(cx+3,TOP+1),(cx+8,TOP+1),(cx+8,TOP+17),(cx+3,TOP+17)],'gilet')
  s.rect(cx-7,TOP+15,cx+9,TOP+17,'corda')
  testa(s)
  s.ell(cx,5.5,11,2.2,'paglia'); s.ell(cx,3.5,5.8,3,'paglia'); s.rect(cx-5,4,cx+6,5,'nastro')
  faccia(s,barba=True,pelle=SK['scura'])
  s.rect(cx-14,6,cx-12,56,'manico'); s.rect(cx-16,5,cx-10,7,'ferro'); s.rect(cx-16,3,cx-15,5,'ferro'); s.rect(cx-11,3,cx-10,5,'ferro')
  return s,{'pelle':SK['scura'],'camicia':(194,182,156),'gilet':(78,58,42),'corda':(150,124,80),'pant':(58,62,50),'stivali':(44,30,24),'paglia':(196,166,96),'nastro':(110,40,38),'barba':(52,40,34),'manico':(104,74,46),'ferro':(118,118,128)}

@personaggio
def forestieru():
  s=S(); cx=HX
  corpo(s,h=22,giacca='cappotto',gambe='pant',scarpe='scarpe',gamba_h=12)
  s.poly([(cx-2,TOP),(cx+3,TOP),(cx,TOP+5)],'camicia')
  for y in range(TOP+5,TOP+22,4): s.px(cx+1,y,(60,44,30))
  testa(s); s.ell(cx,7,5.8,3,'capelli')
  s.rect(cx-8,6,cx+9,8,'cappello'); s.ell(cx,4,5.4,2.8,'cappello'); s.rect(cx-5,5,cx+6,6,'nastro')
  faccia(s,pelle=SK['chiara'])
  s.rect(cx+9,TOP+16,cx+16,TOP+24,'valigia'); s.rect(cx+11,TOP+14,cx+14,TOP+16,'cuoio'); s.rect(cx+9,TOP+19,cx+16,TOP+20,'cuoio')
  return s,{'pelle':SK['chiara'],'cappotto':(118,96,66),'camicia':(208,204,196),'pant':(56,54,58),'scarpe':(40,30,26),'capelli':(112,70,40),'cappello':(60,58,56),'nastro':(28,26,30),'valigia':(96,58,38),'cuoio':(64,38,26),'barba':(0,0,0)}

@personaggio
def zi_ntoni():
  s=S(); cx=HX
  corpo(s,giacca='cardigan',gambe='pant',scarpe='scarpe')
  for y in range(TOP+2,TOP+16,3): s.px(cx,y,(190,176,136))
  testa(s); s.rect(cx-6,8,cx-4,13,'capelli'); s.rect(cx+5,8,cx+7,13,'capelli')
  coppola(s)
  faccia(s,baffi=(196,196,196),rughe=True,sopracc=(196,196,196),pelle=SK['anziana'])
  s.rect(cx-12,TOP+15,cx-10,57,'bastone'); s.rect(cx-12,TOP+15,cx-8,TOP+16,'bastone')
  return s,{'pelle':SK['anziana'],'cardigan':(98,80,60),'pant':(50,50,56),'scarpe':(28,22,22),'coppola':(58,56,54),'capelli':(196,196,196),'bastone':(90,60,38),'barba':(0,0,0)}

@personaggio
def rosina():
  s=S(); cx=HX
  corpo(s,h=15,giacca='vestito',gonna='vestito',scarpe='scarpe',gamba_h=19)
  s.poly([(cx-5,TOP+5),(cx+6,TOP+5),(cx+6,TOP+32),(cx-5,TOP+32)],'grembiule')
  testa(s); s.ell(cx,7,6,3.6,'capelli'); s.ell(cx+1,3,3,2.4,'capelli'); s.rect(cx-6,7,cx-4,12,'capelli'); s.rect(cx+5,7,cx+7,12,'capelli')
  faccia(s,bocca=(130,52,58),pelle=SK['olivastra'])
  s.px(cx-6,13,(200,170,70)); s.px(cx+6,13,(200,170,70))
  return s,{'pelle':SK['olivastra'],'vestito':(46,62,92),'grembiule':(206,200,186),'scarpe':(30,24,24),'capelli':(34,24,22),'barba':(0,0,0)}

@personaggio
def pescatore():
  s=S(); cx=HX
  corpo(s,w=9,giacca='maglia',gambe='pant',scarpe='scarpe')
  for y in range(TOP+3,TOP+17,3): s.rect(cx-8,y,cx+9,y+1,'righe')
  testa(s); s.ell(cx,6,5.8,3,'berretto'); s.rect(cx-6,6,cx+6,8,'berretto')
  faccia(s,barba=True,pelle=SK['scura'])
  s.poly([(cx+9,TOP+12),(cx+16,TOP+12),(cx+15,TOP+28),(cx+10,TOP+28)],'rete')
  for y in range(TOP+13,TOP+28,2):
    for x in range(cx+10,cx+16,2): s.px(x,y,(110,100,80))
  return s,{'pelle':SK['scura'],'maglia':(206,202,192),'righe':(34,52,90),'pant':(48,56,80),'scarpe':(30,24,24),'berretto':(30,44,70),'barba':(46,36,32),'rete':(168,150,110)}

@personaggio
def ragioniere():
  s=S(); cx=HX
  corpo(s,giacca='abito',gambe='abito',scarpe='scarpe')
  s.poly([(cx-2,TOP),(cx+3,TOP),(cx,TOP+6)],'camicia'); s.rect(cx-2,TOP,cx+3,TOP+1,'papillon')
  testa(s); s.ell(cx,6.5,5.6,2.8,'capelli'); s.rect(cx-6,6,cx-4,10,'capelli'); s.rect(cx+5,6,cx+7,10,'capelli')
  faccia(s,occhiali=True,baffi=(34,28,26),pelle=SK['chiara'])
  s.rect(cx-14,TOP+10,cx-8,TOP+21,'registro'); s.rect(cx-14,TOP+10,cx-13,TOP+21,'dorso')
  return s,{'pelle':SK['chiara'],'abito':(46,48,58),'camicia':(212,208,200),'papillon':(90,24,30),'scarpe':(20,18,20),'capelli':(46,44,42),'registro':(110,30,30),'dorso':(70,24,24),'barba':(0,0,0)}

@personaggio
def campanaro():
  s=S(); cx=HX
  corpo(s,w=10,h=30,giacca='saio',gambe='saio',scarpe='sandali',gamba_h=6)
  s.rect(cx-8,TOP+12,cx+9,TOP+14,'cordone'); s.rect(cx+3,TOP+14,cx+5,TOP+24,'cordone')
  testa(s)
  s.ell(cx,HY-1,7,6.5,'cappuccio'); s.ell(cx,HY+1,5,5,'pelle')
  s.rect(cx-7,HY-1,cx-4,TOP+3,'cappuccio'); s.rect(cx+5,HY-1,cx+8,TOP+3,'cappuccio')
  faccia(s,barba=True,sopracc=(30,22,22),pelle=SK['olivastra'])
  s.poly([(cx-15,TOP+10),(cx-11,TOP+10),(cx-9,TOP+19),(cx-17,TOP+19)],'bronzo'); s.ell(cx-13,TOP+10,2,1.6,'bronzo'); s.px(cx-13,TOP+20,(70,54,30))
  return s,{'pelle':SK['olivastra'],'saio':(74,52,40),'cordone':(180,164,124),'sandali':(96,64,40),'cappuccio':(64,44,34),'barba':(36,28,24),'bronzo':(168,124,58)}

def foglio(nomi,scala,percorso,cols=None,sfondo=(40,52,84)):
  cols=cols or len(nomi)
  rows=(len(nomi)+cols-1)//cols
  pad=4
  out=Image.new('RGBA',((SW+pad)*cols*scala,(SH+pad)*rows*scala),sfondo+(255,))
  for i,n in enumerate(nomi):
    s,m=PERS[n](); im=s.render(m).resize((SW*scala,SH*scala),Image.NEAREST)
    out.alpha_composite(im,((i%cols)*(SW+pad)*scala+pad*scala//2,(i//cols)*(SH+pad)*scala+pad*scala//2))
  out.save(percorso)

if __name__=='__main__':
  od=sys.argv[1] if len(sys.argv)>1 else '/tmp/prev/sprite'
  os.makedirs(od,exist_ok=True)
  for n in PERS:
    s,m=PERS[n](); s.render(m).save(f'{od}/{n}.png')
  foglio(list(PERS),5,'/tmp/prev/sprite_foglio.png',cols=5)
