"""Textless cover: an elf on a shelf inside a sandbox, buckets beside it. Pillow, drawn at 2x."""
import hashlib, sys, random
from PIL import Image, ImageDraw, ImageFilter

NAVY=(16,24,40); SNOW=(220,230,245); WOOD=(150,96,52); WOOD_D=(110,68,36)
RED=(205,52,52); SKIN=(240,200,165); GREEN=(84,200,120); BLUE=(86,150,230); ORANGE=(240,150,60)

def draw(W, H):
    S=2; w,h=W*S,H*S
    im=Image.new("RGB",(w,h),NAVY); d=ImageDraw.Draw(im,"RGBA")
    rnd=random.Random(7)
    for _ in range(int(w*h/9000)):
        x,y,r=rnd.randrange(w),rnd.randrange(h),rnd.choice([2,3,4,5])
        d.ellipse([x-r,y-r,x+r,y+r],fill=SNOW+(rnd.randrange(60,170),))
    cx,cy=int(w*0.34),int(h*0.55); u=h/578/1.0*S/2  # unit scales with height
    U=lambda v:int(v*h/578)
    # sandbox glass box
    bx0,by0,bx1,by1=cx-U(210),cy-U(190),cx+U(210),cy+U(150)
    glow=Image.new("RGBA",(w,h),(0,0,0,0)); g=ImageDraw.Draw(glow)
    g.rounded_rectangle([bx0,by0,bx1,by1],radius=U(24),outline=GREEN+(255,),width=U(10))
    im.paste(Image.alpha_composite(Image.new("RGBA",(w,h),(0,0,0,0)),glow.filter(ImageFilter.GaussianBlur(U(14)))),(0,0),glow.filter(ImageFilter.GaussianBlur(U(14))))
    d=ImageDraw.Draw(im,"RGBA")
    d.rounded_rectangle([bx0,by0,bx1,by1],radius=U(24),fill=GREEN+(28,),outline=GREEN+(230,),width=U(5))
    # shelf
    d.rectangle([cx-U(170),cy+U(40),cx+U(170),cy+U(62)],fill=WOOD)
    d.polygon([(cx-U(120),cy+U(62)),(cx-U(95),cy+U(62)),(cx-U(120),cy+U(110))],fill=WOOD_D)
    d.polygon([(cx+U(120),cy+U(62)),(cx+U(95),cy+U(62)),(cx+U(120),cy+U(110))],fill=WOOD_D)
    # elf: legs dangling, body, head, hat, binoculars
    ex,ey=cx-U(20),cy+U(40)
    for dx in(-U(18),U(14)):
        d.rectangle([ex+dx-U(7),ey,ex+dx+U(7),ey+U(60)],fill=RED)
        d.ellipse([ex+dx-U(12),ey+U(52),ex+dx+U(14),ey+U(70)],fill=(40,40,40))
    d.rounded_rectangle([ex-U(38),ey-U(80),ex+U(38),ey+U(4)],radius=U(16),fill=RED)
    d.rectangle([ex-U(38),ey-U(30),ex+U(38),ey-U(20)],fill=(250,250,250))
    d.ellipse([ex-U(32),ey-U(140),ex+U(32),ey-U(76)],fill=SKIN)
    d.polygon([(ex-U(36),ey-U(118)),(ex+U(36),ey-U(118)),(ex+U(70),ey-U(185))],fill=RED)
    d.rectangle([ex-U(38),ey-U(124),ex+U(38),ey-U(112)],fill=(250,250,250))
    d.ellipse([ex+U(62),ey-U(196),ex+U(82),ey-U(176)],fill=(250,250,250))
    # binoculars
    for oy in(-U(4),U(18)):
        d.rounded_rectangle([ex+U(18),ey-U(118)+oy,ex+U(64),ey-U(100)+oy],radius=U(6),fill=(45,50,60))
    # padlock on box edge
    lx,ly=bx1,cy-U(20)
    d.arc([lx-U(22),ly-U(46),lx+U(22),ly-U(4)],180,360,fill=SNOW,width=U(7))
    d.rounded_rectangle([lx-U(30),ly-U(22),lx+U(30),ly+U(30)],radius=U(8),fill=ORANGE)
    d.ellipse([lx-U(6),ly-U(2),lx+U(6),ly+U(10)],fill=NAVY)
    # buckets on the right
    for i,(col,mark) in enumerate([(BLUE,"ok"),(BLUE,"ok"),(ORANGE,"x")]):
        x=int(w*0.66)+i*U(150); y=cy+U(10)
        d.rectangle([x-U(48),y-U(70),x+U(48),y+U(70)],fill=col)
        d.ellipse([x-U(48),y-U(88),x+U(48),y-U(52)],fill=tuple(min(255,c+40) for c in col))
        d.ellipse([x-U(48),y+U(52),x+U(48),y+U(88)],fill=col)
        if mark=="ok":
            d.line([(x-U(20),y),(x-U(4),y+U(18)),(x+U(24),y-U(20))],fill=NAVY,width=U(10))
        else:
            d.line([(x-U(20),y-U(20)),(x+U(20),y+U(20))],fill=NAVY,width=U(10))
            d.line([(x-U(20),y+U(20)),(x+U(20),y-U(20))],fill=NAVY,width=U(10))
    return im.resize((W,H),Image.LANCZOS)

for W,H,name in[(1376,578,"devto-cover"),(1200,675,"builder-cover")]:
    im=draw(W,H); tmp=f"{name}.jpg"; im.save(tmp,quality=90)
    hsh=hashlib.sha256(open(tmp,"rb").read()).hexdigest()[:8]
    import os; os.rename(tmp,f"{name}.{hsh}.jpg"); print(f"{name}.{hsh}.jpg")
