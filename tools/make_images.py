# -*- coding: utf-8 -*-
"""תמונת שיתוף 1200x630 ואייקונים בשפה של האתר (Fredoka, שחור, צהוב שמש). עברית מצוירת מילה-מילה מימין לשמאל."""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F=os.path.join(ROOT,"..","קרוסלה","fonts")
BG=(8,8,11); INK=(245,246,250); SUN=(61,185,255); SOFT=(164,169,186); WA=(31,175,90)
heb=lambda w: w if all(ord(c)<128 for c in w) else w[::-1]
def line(d,font,words,right,y,gap):
    x=right
    for w,c in words:
        t=heb(w); x-=d.textlength(t,font=font); d.text((x,y),t,font=font,fill=c); x-=gap
def rounded(im,r):
    m=Image.new("L",im.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,*im.size),r,fill=255); im.putalpha(m); return im
og=Image.new("RGB",(1200,630),BG)
# שתי פרסומות (25.12.2026): פריים מתוך הסרטון המלא, לא הפוסטר
import subprocess, io
def frame(t,sec):
    b=subprocess.run(["ffmpeg","-v","error","-ss",str(sec),"-i",os.path.join(ROOT,"media",t+".full.mp4"),"-frames:v","1","-f","image2pipe","-vcodec","png","-"],capture_output=True,check=True).stdout
    return Image.open(io.BytesIO(b)).convert("RGB")
for i,(t,sec,y) in enumerate([("velvet",8.5,48),("patricks",1.2,152)]):
    im=rounded(frame(t,sec).resize((240,427),Image.LANCZOS),24)
    og.paste(im,(40+i*258,y),im)
d=ImageDraw.Draw(og)
big=ImageFont.truetype(os.path.join(F,"Fredoka-Bold.ttf"),104)
line(d,big,[("סרטוני",INK),("AI",INK)],1150,120,26)
line(d,big,[("קולנועיים",SUN)],1150,250,26)
line(d,big,[("לעסקים.",SUN)],1150,380,26)
small=ImageFont.truetype(os.path.join(F,"Fredoka-SemiBold.ttf"),30)
foot="ronencohenai.com  ·  "+"רונן כהן"[::-1]
d.text((1150-d.textlength(foot,font=small),565),foot,font=small,fill=SOFT)
# שם קובץ חדש כדי שוואטסאפ לא יציג תצוגה שמורה ישנה
og.save(os.path.join(ROOT,"img","og-2.jpg"),quality=88)
for size,name in [(32,"favicon-32.png"),(180,"apple-touch-icon.png"),(512,"icon-512.png")]:
    im=Image.new("RGB",(size,size),BG); d=ImageDraw.Draw(im)
    f=ImageFont.truetype(os.path.join(F,"Fredoka-Bold.ttf"),int(size*.62))
    t=heb("ר"); bb=d.textbbox((0,0),t,font=f)
    d.text(((size-(bb[2]-bb[0]))/2-bb[0],(size-(bb[3]-bb[1]))/2-bb[1]),t,font=f,fill=SUN)
    im.save(os.path.join(ROOT,"img",name))
print("ok")
