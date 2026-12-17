import subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
CL='/mnt/project-files/personal-trailer/own_review/clips/'
G='/mnt/project-files/personal-trailer/v2_footage_only/graphics/'
OUT='/mnt/project-files/personal-trailer/v2_footage_only/storyboard_v3.png'
T='/tmp/sb/f'; os.makedirs(T,exist_ok=True)
F='/usr/share/fonts/opentype/inter/'
def frame(clip,t):
    p=f'{T}/{clip}_{t}.png'
    if not os.path.exists(p):
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(t),'-i',CL+clip+'.mp4','-frames:v','1','-vf','scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920',p],check=True)
    return Image.open(p).convert('RGBA')
def lap(im,txt):
    d=ImageDraw.Draw(im); d.text((770,170),txt,font=ImageFont.truetype(F+'InterDisplay-BlackItalic.otf',56),fill='white')
def ov(im,name): im.alpha_composite(Image.open(G+name+'.png'))
def blur(im,box):
    r=im.crop(box).filter(ImageFilter.GaussianBlur(18)); im.paste(r,box[:2])
panels=[]
def P(time,cap,im): panels.append((time,cap,im))
im=Image.open(G+'lights_3.png').convert('RGBA'); P('0:00–0:01.8','Five red start lights come on, one by one',im)
im=frame('083951',1.2); ov(im,'lights_out_slam'); P('0:01.8','LIGHTS OUT on the first hit. Foot hits the pedal',im)
im=frame('083931',1.5); ov(im,'bar'); lap(im,'0:00:22'); P('0:03.3','Driver, slow motion. Lap clock starts',im)
im=frame('083909',1.8); blur(im,(150,1300,420,1500)); ov(im,'bar'); lap(im,'0:00:00'); ov(im,'sector_1'); P('0:05.8','SECTOR 1 slams in. Log truck overtake (plate blurred)',im)
im=frame('085219',0.6); ov(im,'bar'); lap(im,'0:13:10'); P('0:09.8–0:24','Road, roadside, guardrail. Cuts speed up on every beat',im)
im=Image.open(G+'card_s1.png').convert('RGBA'); P('0:24.4','Music drops out. Sector 1 split time on black',im)
im=frame('085651_1',1.5); ov(im,'title_over'); P('0:25.8 DROP','Bridge in slow motion. Title ROAD TO KAPIT',im)
im=frame('091614_1',0.5); ov(im,'bar'); lap(im,'0:37:05'); ov(im,'sector_2'); P('0:29.8–0:41.6','SECTOR 2: river, cars, shops, village',im)
im=frame('092613_1',3.5); ov(im,'bar'); lap(im,'0:47:04'); P('0:41.6–0:49.8','Breather: town in slow motion, then split 29:22',im)
im=frame('101100',1.0); blur(im,(470,1330,680,1450)); ov(im,'bar'); lap(im,'1:21:51'); ov(im,'sector_3'); P('0:49.8','FINAL SECTOR: fuel stop, lorry on the bend',im)
im=Image.open(G+'final_sector.png').convert('RGBA'); P('0:56.0','Music drops out again. Clock races',im)
im=frame('101100',3.9); ov(im,'finish'); P('0:57.8–1:05.8','Fastest cuts of the whole ride, then KAPIT, FINISH 1:49:24',im)
im=Image.open(G+'end_card.png').convert('RGBA'); P('1:05.8–1:10','End card while the music fades',im)
PW,PH=360,640; CAP=110; cols=3; rows=(len(panels)+cols-1)//cols
sheet=Image.new('RGB',(cols*PW+(cols+1)*20, rows*(PH+CAP+20)+140),(12,12,12)); d=ImageDraw.Draw(sheet)
d.text((20,30),'ROAD TO KAPIT · v3 storyboard · own footage only',font=ImageFont.truetype(F+'InterDisplay-BlackItalic.otf',34),fill='white')
d.text((20,82),'No voiceover. Redline telemetry graphics. Plates blurred. 70 s, 9:16.',font=ImageFont.truetype(F+'InterDisplay-Medium.otf',26),fill=(170,170,170))
for i,(t,c,im) in enumerate(panels):
    x=20+(i%cols)*(PW+20); y=140+(i//cols)*(PH+CAP+20)
    sheet.paste(im.convert('RGB').resize((PW,PH)),(x,y))
    d.text((x,y+PH+8),t,font=ImageFont.truetype(F+'InterDisplay-Bold.otf',26),fill=(225,6,0))
    import textwrap
    d.multiline_text((x,y+PH+42),textwrap.fill(c,30),font=ImageFont.truetype(F+'InterDisplay-Medium.otf',22),fill='white')
sheet.save(OUT); print(sheet.size)
