# Redline telemetry overlays, 1080x1920 RGBA
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, sys
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
W,H=1080,1920
RED=(225,6,0,255); WHITE=(255,255,255,255); BLACK=(0,0,0,255); GREY=(150,150,150,255)
F='/usr/share/fonts/opentype/inter/'
def f(name,size): return ImageFont.truetype(F+name,size)
BI=lambda s:f('InterDisplay-BlackItalic.otf',s)
BDI=lambda s:f('InterDisplay-BoldItalic.otf',s)
MI=lambda s:f('InterDisplay-MediumItalic.otf',s)
def canvas(): return Image.new('RGBA',(W,H),(0,0,0,0))
def para(d,x,y,w,h,fill,slant=None):
    s=h*0.35 if slant is None else slant
    d.polygon([(x+s,y),(x+w+s,y),(x+w,y+h),(x,y+h)],fill=fill)
def tw(d,t,fo): b=d.textbbox((0,0),t,font=fo); return b[2]-b[0], b[3]-b[1], b[1]

# 1 start lights: five housings, n lit
def lights(n):
    im=Image.new('RGBA',(W,H),BLACK); d=ImageDraw.Draw(im)
    gx=150; gw=156; y0=760
    for i in range(5):
        x=gx+i*(gw+0)
        d.rounded_rectangle([x+8,y0,x+gw-8,y0+400],radius=28,fill=(22,22,22,255))
        for j in range(2):
            cy=y0+110+j*180; cx=x+gw//2
            on = i<n
            col = RED if on else (45,10,10,255)
            if on:
                g=Image.new('RGBA',(W,H),(0,0,0,0)); gd=ImageDraw.Draw(g)
                gd.ellipse([cx-80,cy-80,cx+80,cy+80],fill=(225,6,0,140)); g=g.filter(ImageFilter.GaussianBlur(30)); im.alpha_composite(g); d=ImageDraw.Draw(im)
            d.ellipse([cx-55,cy-55,cx+55,cy+55],fill=col)
    return im
for n in range(6): lights(n).save(f'{OUT}/lights_{n}.png')
# lights out frame = all dark
lights(0).save(f'{OUT}/lights_out.png')

# 2 LIGHTS OUT slam
im=canvas(); d=ImageDraw.Draw(im)
para(d,60,820,960,300,RED,slant=90)
fo=BI(170); t='LIGHTS'; w,h,o=tw(d,t,fo); d.text(((W-w)//2+20,800-o+ -150),t,font=fo,fill=WHITE)
fo2=BI(230); t='OUT'; w,h,o=tw(d,t,fo2); d.text(((W-w)//2+40,820+(300-h)//2-o),t,font=fo2,fill=WHITE)
im.save(f'{OUT}/lights_out_slam.png')

# 3 telemetry bar (top), lap text drawn later by drawtext; this is the frame
im=canvas(); d=ImageDraw.Draw(im)
para(d,40,150,1000,96,(0,0,0,215),slant=30)
para(d,40,150,190,96,RED,slant=30)
d.text((70,170),'RTK',font=BI(52),fill=WHITE)
d.text((262,176),'BALEH → KAPIT',font=BDI(44),fill=WHITE)
d.text((690,182),'LAP',font=MI(34),fill=GREY)
im.save(f'{OUT}/bar.png')

# 4 sector tags
for s in (1,2,3):
    im=canvas(); d=ImageDraw.Draw(im)
    para(d,40,1460,190,170,RED,slant=50); d.text((78,1470),f'S{s}',font=BI(120),fill=WHITE)
    para(d,230,1490,640,110,(0,0,0,215),slant=32)
    lab='SECTOR '+str(s) if s<3 else 'FINAL SECTOR'
    d.text((270,1500),lab,font=BI(78),fill=WHITE)
    im.save(f'{OUT}/sector_{s}.png')

# 5 timing cards (on black)
def card(sec,split,name):
    im=Image.new('RGBA',(W,H),BLACK); d=ImageDraw.Draw(im)
    d.text((120,700),f'SECTOR {sec}',font=BDI(70),fill=GREY)
    para(d,100,800,880,230,RED,slant=60)
    fo=BI(190); w,h,o=tw(d,split,fo); d.text((150,800+(230-h)//2-o),split,font=fo,fill=WHITE)
    d.text((120,1080),'SPLIT · MM:SS' if ':' in split and split.count(':')==1 else 'TOTAL · H:MM:SS',font=MI(44),fill=GREY)
    im.save(f'{OUT}/{name}.png')
card(1,'17:42','card_s1'); card(2,'29:22','card_s2')

# 6 title
def title(name,bg):
    im=Image.new('RGBA',(W,H),BLACK if bg else (0,0,0,0)); d=ImageDraw.Draw(im)
    if not bg:
        g=Image.new('RGBA',(W,H),(0,0,0,0)); gd=ImageDraw.Draw(g); gd.rectangle([0,700,W,1250],fill=(0,0,0,120)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(60))); d=ImageDraw.Draw(im)
    d.text((90,720),'ROAD TO',font=BI(150),fill=WHITE)
    d.text((70,860),'KAPIT',font=BI(330),fill=WHITE)
    para(d,90,1215,900,26,RED,slant=20)
    if bg: d.text((96,1275),'BALEH → KAPIT  ·  17.12.2026',font=BDI(52),fill=GREY)
    im.save(f'{OUT}/{name}.png')
title('title_over',False); title('end_card',True)

# 7 finish
im=canvas(); d=ImageDraw.Draw(im)
g=Image.new('RGBA',(W,H),(0,0,0,0)); gd=ImageDraw.Draw(g); gd.rectangle([0,650,W,1350],fill=(0,0,0,150)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(50))); d=ImageDraw.Draw(im)
d.text((80,700),'KAPIT',font=BI(320),fill=WHITE)
para(d,90,1080,880,190,RED,slant=55)
d.text((130,1100),'FINISH',font=BI(70),fill=WHITE)
d.text((130,1170),'1:49:24',font=BI(80),fill=WHITE)
d.text((520,1150),'TOTAL',font=MI(40),fill=WHITE)
im.save(f'{OUT}/finish.png')

# 8 final sector on black
im=Image.new('RGBA',(W,H),BLACK); d=ImageDraw.Draw(im)
para(d,100,860,880,200,RED,slant=55); fo=BI(120); t='FINAL SECTOR'; w,h,o=tw(d,t,fo); d.text(((W-w)//2+20,860+(200-h)//2-o),t,font=fo,fill=WHITE)
im.save(f'{OUT}/final_sector.png')
