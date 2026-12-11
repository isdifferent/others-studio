"""YouTube RSS에서 새 영상을 읽어 data.json에 더한다 (API 키 필요 없음).
기존 항목은 지우지 않고, 새 쇼츠·본편만 앞에 붙인다. 게스트 한마디·사진은 data.json에서 직접 고친다."""
import json, re, sys, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path

FEEDS = {
    "talk_ep": "https://www.youtube.com/feeds/videos.xml?playlist_id=PLOoG-sWxO1Gc",
    "talk_short": "https://www.youtube.com/feeds/videos.xml?playlist_id=PLIlqwvUrpIzA",
    "mix": "https://www.youtube.com/feeds/videos.xml?channel_id=UCFxGOEGvmcwmqoBukHeNJaw",
}
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data.json"


def feed(url):
    req = urllib.request.Request(url, headers={"User-Agent": "others-archive/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        root = ET.fromstring(r.read())
    out = []
    for e in root.findall("a:entry", NS):
        out.append({
            "id": e.find("yt:videoId", NS).text,
            "title": e.find("a:title", NS).text or "",
            "link": e.find("a:link", NS).get("href", ""),
            "published": (e.find("a:published", NS).text or "")[:10],
        })
    return out


def guest_for(title, guests, series):
    t = title.lower()
    for g in guests:
        if g["series"] == series and any(m.lower() in t for m in g.get("match", [])):
            return g
    return None


def name_from(title):
    m = re.search(r"OTHERS\s?(?:talk|mix)\s*:\s*(.+)$", title, re.I)
    return (m.group(1) if m else title).strip()


def main():
    d = json.loads(DATA.read_text())
    G, S = d["guests"], d["shorts"]
    known = {s["id"] for s in S} | {g.get("ep") for g in G} | {g.get("teaser") for g in G}
    added = []

    def add_episode(v, series):
        nm = name_from(v["title"])
        g = guest_for(nm, G, series)
        if g and not g.get("ep"):
            g["ep"] = v["id"]; g.setdefault("date", v["published"]); added.append(v["title"]); return
        if g:
            return
        en, ko = nm, ""
        m = re.match(r"(.+?)\s*\((.+)\)$", nm)
        if m:
            en, ko = m.group(1).strip(), m.group(2).strip()
        key = re.sub(r"[^a-z0-9]", "", en.lower()) or v["id"]
        g = {"key": key, "series": series, "en": en, "ko": ko, "ep": v["id"], "date": v["published"], "match": [x for x in (en, ko) if x]}
        first = next((i for i, x in enumerate(G) if x["series"] == series), len(G))
        G.insert(first, g); added.append(v["title"])

    def add_short(v, series):
        title = v["title"].split(" - OTHERS")[0].strip()
        g = guest_for(v["title"], G, series)
        S_series = [i for i, s in enumerate(S) if s["series"] == series]
        pos = S_series[0] if S_series else len(S)
        S.insert(pos, {"id": v["id"], "title": title, "guest": g["key"] if g else "", "series": series})
        added.append(v["title"])

    for v in reversed(feed(FEEDS["talk_ep"])):
        if v["id"] not in known: add_episode(v, "talk"); known.add(v["id"])
    for v in reversed(feed(FEEDS["talk_short"])):
        if v["id"] not in known: add_short(v, "talk"); known.add(v["id"])
    for v in reversed(feed(FEEDS["mix"])):
        if v["id"] in known: continue
        known.add(v["id"])
        if "/shorts/" in v["link"]: add_short(v, "mix")
        elif re.search(r"OTHERSmix\s*:", v["title"], re.I): add_episode(v, "mix")
        # 티저·기타 영상은 건너뜀

    if added:
        import datetime
        d["updated"] = datetime.date.today().isoformat()
        DATA.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    print("added:", len(added)); [print(" -", a) for a in added]


if __name__ == "__main__":
    sys.exit(main())
