# עדכון שבועי של האתר מנתוני רשת הריילס בפרופיל (בלי API של אינסטגרם ובלי שינוי בחשבון).
# קלט: קובץ JSON שהמשימה השבועית יוצרת מקריאת הפרופיל בכרום:
#   {"followers": 2604, "grid": {"DhKjmS-odVi": "1,556", "DerAY11OaNE": "414K", ...}}
# מה הוא עושה:
#   1. צפיות: המספר רק עולה (v_meta = מקסימום, views = v_meta + v_tt).
#   2. ריל שלא קיים באתר (ולא ברשימת skip): מוריד עם yt-dlp, מקודד כמו בצינור (לרוחב = פסים שחורים), ומוסיף כרטיס.
#   3. עוקבים, סך צפיות, מספר ריילס, build_seo, ושמירה + העלאה לגיטהאב.
# שימוש: python tools/weekly_update.py grid.json [--dry]
import json, os, re, subprocess, sys, tempfile
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from sync_instagram import title_of, category_of  # noqa: E402

DATA = os.path.join(ROOT, "data", "reels.json")
MEDIA = os.path.join(ROOT, "media")
FILL = "scale=540:960:force_original_aspect_ratio=increase,crop=540:960,fps=30"
BOX = "scale=540:960:force_original_aspect_ratio=decrease,pad=540:960:(ow-iw)/2:(oh-ih)/2:black,setsar=1,fps=30"


def num(v):
    v = str(v).replace(",", "").replace("\u200f", "").strip()
    if v.upper().endswith("K"):
        return int(float(v[:-1]) * 1000)
    if v.upper().endswith("M"):
        return int(float(v[:-1]) * 1_000_000)
    return int(float(v))


def code_of(url):
    m = re.search(r"/(?:reel|p)/([A-Za-z0-9_-]+)", url or "")
    return m.group(1) if m else None


def run(cmd):
    subprocess.run(cmd, check=True)


def add_reel(code, views):
    url = f"https://www.instagram.com/reel/{code}/"
    key = "r" + re.sub(r"[^a-z0-9]", "", code.lower())[:10]
    with tempfile.TemporaryDirectory() as tmp:
        raw = os.path.join(tmp, "src.mp4")
        meta = subprocess.run(["yt-dlp", "-q", "--no-warnings", "-f", "bv*+ba/b", "--merge-output-format", "mp4",
                               "-o", raw, "--print", "after_move:%(upload_date)s\t%(description)j", "--no-simulate", url],
                              check=True, capture_output=True, text=True, encoding="utf-8").stdout.strip().splitlines()[-1]
        up, desc = meta.split("\t", 1)
        caption = json.loads(desc) if desc and desc != "NA" else ""
        day = f"{up[:4]}-{up[4:6]}-{up[6:8]}" if re.fullmatch(r"\d{8}", up) else date.today().isoformat()
        wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                             "-of", "csv=p=0", raw], check=True, capture_output=True, text=True).stdout.strip().split(",")
        vf = BOX if int(wh[0]) > int(wh[1]) else FILL
        full = os.path.join(MEDIA, f"{key}.full.mp4")
        run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-vf", vf, "-c:v", "libx264", "-preset", "slow", "-crf", "27",
             "-maxrate", "1400k", "-bufsize", "2800k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", full])
    run(["ffmpeg", "-v", "error", "-y", "-i", full, "-t", "8", "-an", "-vf", "scale=-2:720:flags=lanczos", "-c:v", "libx264",
         "-preset", "slow", "-b:v", "1200k", "-maxrate", "1600k", "-bufsize", "2400k", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
         os.path.join(MEDIA, f"{key}.mp4")])
    run(["ffmpeg", "-v", "error", "-y", "-ss", "1.2", "-i", full, "-frames:v", "1", "-vf", "scale=405:720", "-q:v", "72",
         os.path.join(MEDIA, f"{key}.webp")])
    cat = category_of(caption)
    title = title_of(caption)
    return {"id": key, "cat": cat, "cats": [cat], "date": day, "title": title, "short": title, "pitch": title,
            "title_en": title, "short_en": title, "pitch_en": title,
            "ig": url, "video": f"media/{key}.mp4", "full": f"media/{key}.full.mp4", "poster": f"media/{key}.webp",
            "views": views, "v_meta": views, "auto": True}


def main():
    src, dry = sys.argv[1], "--dry" in sys.argv
    inp = json.load(open(src, encoding="utf-8"))
    grid = {c: num(v) for c, v in inp.get("grid", {}).items()}
    d = json.load(open(DATA, encoding="utf-8"))
    reels, skip = d["reels"], set(d.get("skip", []))
    known = {code_of(r.get("ig")): r for r in reels}

    up = []
    for c, v in grid.items():
        r = known.get(c)
        if r and v > r.get("v_meta", r.get("views", 0)):
            r["v_meta"] = v
            nv = v + r.get("v_tt", 0)
            if nv > r.get("views", 0):
                up.append(f"{r['id']} {r.get('views')}→{nv}")
                r["views"] = nv

    added = []
    for c, v in grid.items():
        if c in known or c in skip:
            continue
        if dry:
            added.append(f"{c} (דילוג בבדיקה)")
            continue
        r = add_reel(c, v)
        reels.append(r)
        added.append(f"{r['id']} · {r['title']} · {r['cat']}")
    reels.sort(key=lambda r: r.get("date", ""), reverse=True)

    st = d.setdefault("stats", {})
    if inp.get("followers"):
        st["followers"] = max(st.get("followers", 0), int(inp["followers"]))
    tot = sum(r.get("views", 0) for r in reels)
    if tot > st.get("views", 0):
        st["views"] = tot
    st["reels"] = max(st.get("reels", 0), len(grid), len(reels))
    d["updated"] = date.today().isoformat()

    print(f"עוקבים {st.get('followers')} · סך צפיות {st.get('views')} · צפיות עלו ב-{len(up)} ריילס · חדשים {len(added)}")
    for a in added:
        print("  חדש:", a)
    if dry:
        print("בדיקה בלבד, לא נשמר")
        return
    json.dump(d, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    run([sys.executable, os.path.join(ROOT, "tools", "build_seo.py")])
    os.chdir(ROOT)
    run(["git", "add", "data", "media", "index.html", "sitemap.xml", "robots.txt", "llms.txt"])
    if subprocess.run(["git", "diff", "--cached", "--quiet"]).returncode:
        run(["git", "commit", "-q", "-m", f"עדכון שבועי: צפיות, עוקבים{', ' + str(len(added)) + ' ריילס חדשים' if added else ''}"])
        run(["git", "push", "-q", "origin", "main"])
        print("הועלה לאתר")
    else:
        print("אין שינוי")


if __name__ == "__main__":
    main()
