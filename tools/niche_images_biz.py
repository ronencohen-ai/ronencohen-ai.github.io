# -*- coding: utf-8 -*-
# 27.12.2026 (רונן): "תמיד הכותרת חייבת להיות לעסקים". השורה השלישית בתמונות התחומים
# ("לאוכל." וכו') מוחלפת ב"לעסקים.", כמו בתמונה הראשית. נשמר בשם חדש כדי שוואטסאפ לא יציג תצוגה שמורה.
import os
from PIL import Image, ImageDraw, ImageFont
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC=os.path.join(ROOT,"..","תצוגה-לפי-תחום")
F=os.path.join(ROOT,"..","קרוסלה","fonts")
SUN=(61,185,255)
big=ImageFont.truetype(os.path.join(F,"Fredoka-Bold.ttf"),104)
for n in ["beauty","food","fashion","stay","home"]:
    im=Image.open(os.path.join(SRC,f"og-{n}.jpg")).convert("RGB")
    bg=im.getpixel((1190,10))
    d=ImageDraw.Draw(im)
    d.rectangle((560,375,1200,540),fill=bg)
    t="לעסקים."[::-1]
    d.text((1150-d.textlength(t,font=big),380),t,font=big,fill=SUN)
    im.save(os.path.join(SRC,f"og-{n}-biz.jpg"),quality=88)
    print(n,bg)
