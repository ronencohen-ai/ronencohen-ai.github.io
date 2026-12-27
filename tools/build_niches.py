# קישור לכל תחום (25.12.2026, רונן): /beauty וכו'. דף קטן עם תמונת תצוגה משלו,
# שמעביר מיד ל-/?t=<תחום>, והאתר פותח את הגלגל על הפרסומות של התחום.
# הסדר עצמו של הפרסומות לכל תחום נמצא ב-index.html (NICHE).
import os, shutil
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC=os.path.join(ROOT,"..","תצוגה-לפי-תחום")
NICHES=[("beauty","ליופי"),("food","לאוכל"),("fashion","לאופנה"),("stay","לאירוח"),("home","לבית ולרכב")]
DESC="2.1 מיליון צפיות, שידור ברשת 13, ופרסומות למותגים."
for n,word in NICHES:
    shutil.copyfile(os.path.join(SRC,f"og-{n}-biz.jpg"),os.path.join(ROOT,"img",f"og-{n}-biz.jpg"))
    # 27.12 (רונן): הכותרת תמיד "לעסקים", בכל התחומים. word נשאר רק לתיעוד.
    t="רונן כהן · סרטוני AI קולנועיים לעסקים"
    img=f"https://ronencohenai.com/img/og-{n}-biz.jpg"
    html=f"""<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="https://ronencohenai.com/">
<meta name="description" content="{DESC}">
<meta property="og:type" content="website">
<meta property="og:locale" content="he_IL">
<meta property="og:site_name" content="רונן כהן · סרטוני AI">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{DESC}">
<meta property="og:url" content="https://ronencohenai.com/{n}/">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{img}">
<script>location.replace("/?t={n}"+location.hash)</script>
</head>
<body style="background:#0b0b0c;color:#fff;font-family:sans-serif;text-align:center;padding:40px">
<a href="/?t={n}" style="color:#fff">ronencohenai.com</a>
</body>
</html>
"""
    os.makedirs(os.path.join(ROOT,n),exist_ok=True)
    with open(os.path.join(ROOT,n,"index.html"),"w",encoding="utf-8",newline="\r\n") as f: f.write(html)
    print(n,"ok")
