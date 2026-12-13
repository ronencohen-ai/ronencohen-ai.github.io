# בונה את השכבה שמנועי חיפוש ו-AI קוראים, בלי לשנות שום דבר שרואים באתר:
#   1. JSON-LD בתוך index.html (בין הסימונים SEO-JSONLD), עם כרטיס יוצר ורשימת כל העבודות מ-data/reels.json
#   2. sitemap.xml
#   3. robots.txt (מתיר הכל ומצביע על ה-sitemap)
#   4. llms.txt (סיכום טקסט פשוט למנועי AI)
# שימוש: python tools/build_seo.py   (מהשורש של הריפו). אפשר להריץ שוב בכל פעם, התוצאה זהה.
import json, os, re, html, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://ronencohen-ai.github.io/"
IG = "https://www.instagram.com/ronencohen.ai/"

d = json.load(open(os.path.join(ROOT, "data", "reels.json"), encoding="utf-8"))
reels = d["reels"]
wa = "https://wa.me/" + d.get("whatsapp", "")
today = d.get("updated") or datetime.date.today().isoformat()


def desc(r):
    parts = [r.get("pitch", ""), r.get("goal", "")]
    return " ".join(p.strip() for p in parts if p and p.strip())


videos = []
for i, r in enumerate(reels, 1):
    v = {"@type": "VideoObject", "name": r["title"], "description": desc(r) or r["title"],
         "thumbnailUrl": SITE + r["poster"] if r.get("poster") else None,
         "contentUrl": SITE + (r.get("full") or r.get("video", "")),
         "url": r.get("ig") or SITE, "inLanguage": "he",
         "uploadDate": r.get("sort_date") or r.get("date"),
         "creator": {"@id": SITE + "#ronen"}}
    if r.get("views"):
        v["interactionStatistic"] = {"@type": "InteractionCounter",
                                     "interactionType": "https://schema.org/WatchAction",
                                     "userInteractionCount": int(r["views"])}
    videos.append({"@type": "ListItem", "position": i, "item": {k: x for k, x in v.items() if x}})

graph = {"@context": "https://schema.org", "@graph": [
    {"@type": "Person", "@id": SITE + "#ronen", "name": "רונן כהן", "alternateName": ["Ronen Cohen", "RonenCohen.Ai"],
     "jobTitle": "יוצר סרטוני AI ופרסומות AI", "url": SITE, "image": SITE + "img/ronen.webp",
     "sameAs": [IG], "knowsLanguage": ["he", "en"]},
    {"@type": "ProfessionalService", "@id": SITE + "#service", "name": "RonenCohen.Ai · סרטוני AI ריאליסטיים",
     "url": SITE, "image": SITE + "img/og.jpg", "founder": {"@id": SITE + "#ronen"},
     "description": "יוצר סרטוני AI ופרסומות AI לעסקים ולמותגים בישראל, שנראים כמו צילום אמיתי. "
                    "רעיון ותסריט מקוריים, הפקה מלאה ב-AI, סאונד, עריכה וכיתוב, וסבבי תיקונים. "
                    "פרסומות לעסקים, סרטוני השקה ופתיחת עסק, רילס ויראליים, קליפים, סרטוני תדמית, "
                    "אופנה וקוסמטיקה, גבות ויופי, מסעדות ומאפיות, נדל\"ן, סרטוני חברה ו-Save The Date.",
     "areaServed": {"@type": "Country", "name": "Israel"}, "availableLanguage": ["he", "en"],
     "serviceType": ["פרסומות AI", "סרטוני AI לעסקים", "סרטון השקה לעסק", "רילס ויראלי", "סרטוני תדמית"],
     "contactPoint": {"@type": "ContactPoint", "contactType": "customer service", "url": wa,
                      "availableLanguage": ["he", "en"]},
     "sameAs": [IG]},
    {"@type": "ItemList", "@id": SITE + "#works", "name": "תיק עבודות · סרטוני AI של רונן כהן",
     "numberOfItems": len(videos), "itemListElement": videos},
]}

block = ('<!-- SEO-JSONLD:START (נבנה אוטומטית ע"י tools/build_seo.py, לא לערוך ידנית) -->\n'
         '<script type="application/ld+json">' + json.dumps(graph, ensure_ascii=False).replace("</", "<\\/") +
         '</script>\n<!-- SEO-JSONLD:END -->\n')
p = os.path.join(ROOT, "index.html")
s = open(p, encoding="utf-8").read()
if "<!-- SEO-JSONLD:START" in s:
    s = re.sub(r"<!-- SEO-JSONLD:START.*?<!-- SEO-JSONLD:END -->\n", lambda m: block, s, flags=re.S)
else:
    s = s.replace("</head>", block + "</head>", 1)
open(p, "w", encoding="utf-8", newline="").write(s)

pages = ["", "accessibility.html", "privacy.html", "terms.html"]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for pg in pages:
    sm.append(f"  <url><loc>{SITE}{pg}</loc><lastmod>{today}</lastmod>{'<priority>1.0</priority>' if not pg else ''}</url>")
sm.append("</urlset>")
open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n").write("\n".join(sm) + "\n")

open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8", newline="\n").write(
    "User-agent: *\nAllow: /\n\nSitemap: " + SITE + "sitemap.xml\n")

L = ["# רונן כהן · RonenCohen.Ai", "",
     "> יוצר סרטוני AI ופרסומות AI לעסקים ולמותגים בישראל, שנראים כמו צילום אמיתי. "
     "מהרעיון והתסריט, דרך ההפקה, ועד סאונד, עריכה ותיקונים.", "",
     f"- אתר: {SITE}", f"- אינסטגרם: {IG}", f"- וואטסאפ: {wa}", "",
     "## תיק עבודות", ""]
for r in reels:
    v = f" · {int(r['views']):,} צפיות" if r.get("views") else ""
    L.append(f"- [{r['title']}]({r.get('ig') or SITE}): {desc(r)}{v}")
open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
print(f"OK: {len(videos)} עבודות ב-JSON-LD, sitemap {len(pages)} דפים, robots, llms.txt")
