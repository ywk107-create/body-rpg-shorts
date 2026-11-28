from PIL import Image, ImageDraw
import random

W, H, S = 180, 320, 6
G = {
'A':[" ### ","#   #","#   #","#####","#   #","#   #","#   #"],
'B':["#### ","#   #","#   #","#### ","#   #","#   #","#### "],
'C':[" ### ","#   #","#    ","#    ","#    ","#   #"," ### "],
'D':["#### ","#   #","#   #","#   #","#   #","#   #","#### "],
'E':["#####","#    ","#    ","#### ","#    ","#    ","#####"],
'F':["#####","#    ","#    ","#### ","#    ","#    ","#    "],
'G':[" ### ","#   #","#    ","# ###","#   #","#   #"," ####"],
'H':["#   #","#   #","#   #","#####","#   #","#   #","#   #"],
'I':["#####","  #  ","  #  ","  #  ","  #  ","  #  ","#####"],
'J':["  ###","   # ","   # ","   # ","#  # ","#  # "," ##  "],
'K':["#   #","#  # ","# #  ","##   ","# #  ","#  # ","#   #"],
'L':["#    ","#    ","#    ","#    ","#    ","#    ","#####"],
'M':["#   #","## ##","# # #","# # #","#   #","#   #","#   #"],
'N':["#   #","##  #","# # #","#  ##","#   #","#   #","#   #"],
'O':[" ### ","#   #","#   #","#   #","#   #","#   #"," ### "],
'P':["#### ","#   #","#   #","#### ","#    ","#    ","#    "],
'Q':[" ### ","#   #","#   #","#   #","# # #","#  # "," ## #"],
'R':["#### ","#   #","#   #","#### ","# #  ","#  # ","#   #"],
'S':[" ####","#    ","#    "," ### ","    #","    #","#### "],
'T':["#####","  #  ","  #  ","  #  ","  #  ","  #  ","  #  "],
'U':["#   #","#   #","#   #","#   #","#   #","#   #"," ### "],
'V':["#   #","#   #","#   #","#   #","#   #"," # # ","  #  "],
'W':["#   #","#   #","#   #","# # #","# # #","## ##","#   #"],
'X':["#   #","#   #"," # # ","  #  "," # # ","#   #","#   #"],
'Y':["#   #","#   #"," # # ","  #  ","  #  ","  #  ","  #  "],
'Z':["#####","    #","   # ","  #  "," #   ","#    ","#####"],
'0':[" ### ","#   #","#  ##","# # #","##  #","#   #"," ### "],
'1':["  #  "," ##  ","  #  ","  #  ","  #  ","  #  "," ### "],
'2':[" ### ","#   #","    #","   # ","  #  "," #   ","#####"],
'3':["#### ","    #","    #"," ### ","    #","    #","#### "],
'4':["   # ","  ## "," # # ","#  # ","#####","   # ","   # "],
'5':["#####","#    ","#### ","    #","    #","#   #"," ### "],
'6':[" ### ","#    ","#    ","#### ","#   #","#   #"," ### "],
'7':["#####","    #","   # ","  #  ","  #  ","  #  ","  #  "],
'8':[" ### ","#   #","#   #"," ### ","#   #","#   #"," ### "],
'9':[" ### ","#   #","#   #"," ####","    #","    #"," ### "],
'+':["     ","  #  ","  #  ","#####","  #  ","  #  ","     "],
'-':["     ","     ","     ","#####","     ","     ","     "],
'%':["##  #","## # ","   # ","  #  "," #   "," # ##","#  ##"],
'.':["     ","     ","     ","     ","     ","     ","  #  "],
':':["     ","  #  ","     ","     ","     ","  #  ","     "],
'/':["    #","    #","   # ","  #  "," #   ","#    ","#    "],
'!':["  #  ","  #  ","  #  ","  #  ","  #  ","     ","  #  "],
'>':["#    "," #   ","  #  ","   # ","  #  "," #   ","#    "],
'[':[" ### "," #   "," #   "," #   "," #   "," #   "," ### "],
']':[" ### ","   # ","   # ","   # ","   # ","   # "," ### "],
'?':[" ### ","#   #","    #","   # ","  #  ","     ","  #  "],
'(':["   # ","  #  "," #   "," #   "," #   ","  #  ","   # "],
')':[" #   ","  #  ","   # ","   # ","   # ","  #  "," #   "],
',':["     ","     ","     ","     ","     ","  #  "," #   "],
"'":["  #  ","  #  ","     ","     ","     ","     ","     "],
' ':["     "]*7,
}

INK=(24,20,37); CREAM=(250,240,220); UIBG=(40,33,62); UIB=(250,240,220)
HPG=(108,201,92); HPY=(240,196,64); HPR=(224,72,72); GOLD=(255,214,90)
SKIN=(240,190,150); SKIN_D=(214,152,118); HAIR=(70,45,38); SHIRT=(232,112,80); SHIRT_D=(196,84,62)
VIR=(126,196,74); VIR_D=(70,130,50); VIR_S=(196,236,120)
MAC=(186,156,232); MAC_D=(130,100,190); NEU=(244,228,240); NEU_N=(150,90,170)
TC=(96,170,236); TC_D=(50,110,190)

def text(d,x,y,s,c,k=1,sh=None):
    for ch in s.upper():
        g=G.get(ch,G[' '])
        for r,row in enumerate(g):
            for cc,v in enumerate(row):
                if v=='#':
                    if sh: d.rectangle([x+cc*k+k,y+r*k+k,x+cc*k+2*k-1,y+r*k+2*k-1],fill=sh)
                    d.rectangle([x+cc*k,y+r*k,x+cc*k+k-1,y+r*k+k-1],fill=c)
        x+=6*k
def tw(s,k=1): return len(s)*6*k-k

def box(d,x,y,w,h,bg=UIBG,bd=UIB):
    d.rectangle([x+1,y,x+w-2,y+h-1],fill=bd); d.rectangle([x,y+1,x+w-1,y+h-2],fill=bd)
    d.rectangle([x+1,y+1,x+w-2,y+h-2],fill=bg)
    for px,py in [(x+2,y+2),(x+w-3,y+2),(x+2,y+h-3),(x+w-3,y+h-3)]: d.point((px,py),fill=bd)

def hud(d,hp,status):
    box(d,4,4,118,40)
    text(d,9,8,"P1",GOLD); text(d,24,8,"BODY",CREAM)
    text(d,9,19,"HP",CREAM)
    col=HPG if hp>60 else HPY if hp>30 else HPR
    for i in range(10):
        f=col if i<round(hp/10) else (70,60,95)
        d.rectangle([24+i*7,20,24+i*7+5,25],fill=f)
    text(d,96,19,str(hp),CREAM)
    x=9
    for icon,label in status:
        d.rectangle([x,31,x+8,39],fill=(70,60,95))
        icon(d,x+1,32); text(d,x+11,32,label,CREAM); x+=11+tw(label)+6

def ic_virus(d,x,y):
    d.rectangle([x+2,y+1,x+4,y+5],fill=VIR); d.rectangle([x+1,y+2,x+5,y+4],fill=VIR)
    for p in [(x+3,y),(x,y+3),(x+6,y+3),(x+3,y+6)]: d.point(p,fill=VIR_S)
def ic_fire(d,x,y):
    d.rectangle([x+2,y+3,x+5,y+6],fill=(240,110,50)); d.rectangle([x+3,y+1,x+4,y+3],fill=(240,110,50))
    d.rectangle([x+3,y+4,x+4,y+6],fill=GOLD); d.point((x+1,y+4),fill=(240,110,50))
def ic_shield(d,x,y):
    d.rectangle([x+1,y+1,x+5,y+4],fill=TC); d.rectangle([x+2,y+5,x+4,y+5],fill=TC); d.point((x+3,y+6),fill=TC)
    d.point((x+3,y+3),fill=CREAM)

def timeb(d,label):
    w=tw(label)+20; box(d,4,48,w,14,CREAM,INK)
    d.ellipse([8,51,15,58],fill=INK); d.ellipse([9,52,14,57],fill=CREAM)
    d.line([11,53,11,55],fill=INK); d.point((12,55),fill=INK)
    text(d,19,52,label,INK)
    d.polygon([(10,61),(15,61),(10,65)],fill=INK)

def logbox(d,l1,l2):
    box(d,4,206,150,32)
    text(d,9,211,l1,CREAM); text(d,9,223,l2,GOLD)
    d.polygon([(146,231),(150,231),(148,234)],fill=CREAM)

def tiles(d,y0=0,y1=H):
    for ty in range(y0,y1,12):
        for tx in range(0,W,12):
            c=(214,204,236) if (tx//12+ty//12)%2 else (204,193,230)
            d.rectangle([tx,ty,tx+11,ty+11],fill=c)
            d.point((tx+2,ty+2),fill=(226,218,244))

def virus(d,x,y,r=5,eyes=True,hp=None):
    for dx,dy in [(0,-r-2),(0,r+2),(-r-2,0),(r+2,0),(-r,-r),(r,-r),(-r,r),(r,r)]:
        d.rectangle([x+dx-1,y+dy-1,x+dx,y+dy],fill=VIR_S)
    d.ellipse([x-r,y-r,x+r,y+r],fill=VIR_D); d.ellipse([x-r+1,y-r,x+r-1,y+r-2],fill=VIR)
    if eyes:
        d.rectangle([x-3,y-1,x-2,y],fill=INK); d.rectangle([x+1,y-1,x+2,y],fill=INK)
        d.line([x-3,y-3,x-2,y-2],fill=INK); d.line([x+2,y-3,x+1,y-2],fill=INK)
    if hp is not None: minibar(d,x-6,y-r-6,hp,HPR)

def minibar(d,x,y,v,c):
    d.rectangle([x,y,x+12,y+2],fill=INK); d.rectangle([x+1,y+1,x+1+int(10*v),y+1],fill=c)

def tissue(d,y_mucus=118,infected=False):
    for y in range(0,y_mucus):
        c=(52,44,86) if (y//6)%2 else (48,40,80)
        d.line([0,y,W,y],fill=c)
    random.seed(3)
    for _ in range(25):
        d.point((random.randint(0,W),random.randint(0,y_mucus)),fill=(90,80,130))
    d.rectangle([0,y_mucus,W,y_mucus+12],fill=(214,222,150))
    for x in range(0,W,5): d.point((x+(x//5)%3,y_mucus+4+(x//7)%5),fill=(236,240,190))
    yc=y_mucus+13
    for x in range(0,W,18):
        for k in range(1,17,3): d.line([x+k,yc,x+k+(1 if (k//3)%2 else -1),yc+5],fill=(226,160,150))
    yc+=6
    for i,x in enumerate(range(0,W,18)):
        inf = infected and i in (4,6)
        body=(176,200,140) if inf else (246,196,176)
        d.rectangle([x,yc,x+17,yc+34],fill=(200,124,112)); d.rectangle([x+1,yc+1,x+16,yc+33],fill=body)
        d.ellipse([x+5,yc+20,x+12,yc+28],fill=(150,72,96))
        if inf:
            for vx,vy in [(x+6,yc+8),(x+12,yc+12),(x+9,yc+4)]: virus(d,vx,vy,2,False)
    yb=yc+35
    d.rectangle([0,yb,W,yb+1],fill=(170,90,100))
    d.rectangle([0,yb+2,W,H],fill=(236,160,160))
    for y in range(yb+8,H,10):
        for x in range(-10,W,26): d.arc([x,y,x+26,y+8],200,340,fill=(246,186,180))
    cy=yb+40
    d.rectangle([0,cy,W,cy+16],fill=(150,30,50)); d.rectangle([0,cy+2,W,cy+14],fill=(196,48,62))
    for x in range(4,W,14): d.ellipse([x,cy+5,x+7,cy+10],fill=(230,80,80))
    return yc, yb, cy

def macro(d,x,y,hp=0.9):
    d.ellipse([x-13,y-10,x+13,y+11],fill=MAC_D); d.ellipse([x-12,y-11,x+12,y+9],fill=MAC)
    d.ellipse([x+9,y-4,x+18,y+2],fill=MAC); d.ellipse([x-18,y,x-9,y+6],fill=MAC)
    d.rectangle([x-5,y-3,x-4,y-1],fill=INK); d.rectangle([x+3,y-3,x+4,y-1],fill=INK)
    d.ellipse([x-4,y+3,x+4,y+7],fill=MAC_D); virus(d,x,y+5,2,False)
    minibar(d,x-6,y-17,hp,TC)

def neut(d,x,y,hp=0.7):
    d.ellipse([x-7,y-7,x+7,y+7],fill=(200,180,210)); d.ellipse([x-6,y-7,x+6,y+5],fill=NEU)
    for nx,ny in [(-3,0),(0,-2),(3,1)]: d.ellipse([x+nx-2,y+ny-1,x+nx+1,y+ny+2],fill=NEU_N)
    minibar(d,x-6,y-13,hp,TC)

def tcell(d,x,y,hp=1.0):
    for a in range(0,8):
        import math
        dx=round(math.cos(a*math.pi/4)*9); dy=round(math.sin(a*math.pi/4)*9)
        d.rectangle([x+dx-1,y+dy-1,x+dx,y+dy],fill=TC_D)
    d.ellipse([x-7,y-7,x+7,y+7],fill=TC_D); d.ellipse([x-6,y-7,x+6,y+5],fill=TC)
    d.rectangle([x-3,y-2,x-2,y-1],fill=INK); d.rectangle([x+2,y-2,x+3,y-1],fill=INK)
    d.line([x-4,y-4,x-2,y-3],fill=INK); d.line([x+4,y-4,x+2,y-3],fill=INK)
    minibar(d,x-6,y-15,hp,TC)

def spark(d,x,y):
    for dx,dy in [(0,-4),(0,4),(-4,0),(4,0),(-3,-3),(3,3),(3,-3),(-3,3)]: d.point((x+dx,y+dy),fill=GOLD)
    d.rectangle([x-1,y-1,x+1,y+1],fill=CREAM)

def player(d,cx,cy,sick=True):
    d.rectangle([cx-42,cy+52,cx+42,cy+130],fill=SHIRT_D); d.rectangle([cx-40,cy+54,cx+40,cy+130],fill=SHIRT)
    d.rectangle([cx-12,cy+52,cx+12,cy+60],fill=SKIN_D); text(d,cx-5,cy+80,"1",CREAM,2)
    d.rectangle([cx-10,cy+40,cx+10,cy+54],fill=SKIN_D)
    d.ellipse([cx-32,cy-34,cx+32,cy+46],fill=SKIN_D); d.ellipse([cx-32,cy-34,cx+28,cy+44],fill=SKIN)
    d.ellipse([cx-34,cy-40,cx+34,cy+4],fill=HAIR); d.rectangle([cx-34,cy-8,cx+34,cy+4],fill=SKIN)
    d.rectangle([cx-34,cy-10,cx-26,cy+12],fill=HAIR); d.rectangle([cx+26,cy-10,cx+34,cy+12],fill=HAIR)
    d.rectangle([cx-26,cy-12,cx+26,cy-4],fill=HAIR)
    if sick:
        d.line([cx-18,cy+8,cx-12,cy+11],fill=INK); d.line([cx-18,cy+14,cx-12,cy+11],fill=INK)
        d.line([cx+18,cy+8,cx+12,cy+11],fill=INK); d.line([cx+18,cy+14,cx+12,cy+11],fill=INK)
        d.ellipse([cx-5,cy+14,cx+5,cy+24],fill=(226,96,96))
        d.ellipse([cx-6,cy+28,cx+6,cy+36],fill=(120,40,50))
        d.rectangle([cx-26,cy+18,cx-20,cy+21],fill=(236,140,130)); d.rectangle([cx+20,cy+18,cx+26,cy+21],fill=(236,140,130))
    else:
        d.rectangle([cx-16,cy+8,cx-12,cy+13],fill=INK); d.rectangle([cx+12,cy+8,cx+16,cy+13],fill=INK)
        d.point((cx-15,cy+9),fill=CREAM); d.point((cx+13,cy+9),fill=CREAM)
        d.ellipse([cx-4,cy+16,cx+4,cy+23],fill=SKIN_D)
        d.arc([cx-9,cy+22,cx+9,cy+34],20,160,fill=INK,width=2)
        d.rectangle([cx-24,cy+20,cx-19,cy+22],fill=(240,160,150)); d.rectangle([cx+19,cy+20,cx+24,cy+22],fill=(240,160,150))

