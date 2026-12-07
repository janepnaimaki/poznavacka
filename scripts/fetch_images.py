#!/usr/bin/env python3
"""Stáhne obrázky k organismům ze seznamu (Wikimedia / Wikipedie).

Používá dávkové dotazy (pageimages) kvůli rate-limitu a fallback na Commons.
Opakované spuštění přeskočí již stažené soubory.
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

OUT = os.path.join(os.path.dirname(__file__), "..", "images")
os.makedirs(OUT, exist_ok=True)
UA = "PoznavackaStudyPage/1.0 (school study project)"

ITEMS = [
    ("čtyřhranka smrtelná", "NON-BILATERALIA", "Chironex fleckeri"),
    ("houba mycí", "NON-BILATERALIA", "Spongia officinalis"),
    ("houba pletená", "NON-BILATERALIA", "Hippospongia communis"),
    ("houba pohárová", "NON-BILATERALIA", "Sycon ciliatum"),
    ("houba říční", "NON-BILATERALIA", "Spongilla lacustris"),
    ("korál červený", "NON-BILATERALIA", "Corallium rubrum"),
    ("kořenoústka", "NON-BILATERALIA", "Rhizostoma pulmo"),
    ("medúzka sladkovodní", "NON-BILATERALIA", "Craspedacusta sowerbii"),
    ("měchýřovka portugalská", "NON-BILATERALIA", "Physalia physalis"),
    ("mozkovník", "NON-BILATERALIA", "Diploria labyrinthiformis"),
    ("nezmar", "NON-BILATERALIA", "Hydra vulgaris"),
    ("pásovnice Venušina", "NON-BILATERALIA", "Cestum veneris"),
    ("pérovník svítivý", "NON-BILATERALIA", "Pennatula phosphorea"),
    ("sasanka cizopasná", "NON-BILATERALIA", "Calliactis parasitica"),
    ("talířovka ušatá", "NON-BILATERALIA", "Aurelia aurita"),
    ("krevnička močová", "PLOŠTĚNCI", "Schistosoma haematobium"),
    ("motolice kopinatá", "PLOŠTĚNCI", "Dicrocoelium dendriticum"),
    ("ploštěnka mléčná", "PLOŠTĚNCI", "Dendrocoelum lacteum"),
    ("ploštěnka potoční", "PLOŠTĚNCI", "Dugesia gonocephala"),
    ("tasemnice bezbranná", "PLOŠTĚNCI", "Taenia saginata"),
    ("tasemnice dlouhočlenná", "PLOŠTĚNCI", "Taenia solium"),
    ("žábrohlíst dvojitý", "PLOŠTĚNCI", "Diplozoon paradoxum"),
    ("afroditka", "KROUŽKOVCI", "Aphrodita aculeata"),
    ("hltanovka", "KROUŽKOVCI", "Erpobdella octoculata"),
    ("chobotnatka rybí", "KROUŽKOVCI", "Piscicola geometra"),
    ("nereidka", "KROUŽKOVCI", "Nereis diversicolor"),
    ("nitěnka", "KROUŽKOVCI", "Tubifex tubifex"),
    ("pijavka lékařská", "KROUŽKOVCI", "Hirudo medicinalis"),
    ("žížala obecná", "KROUŽKOVCI", "Lumbricus terrestris"),
    ("argonaut", "MĚKKÝŠI", "Argonauta argo"),
    ("bahenka živorodá", "MĚKKÝŠI", "Viviparus contectus"),
    ("hlemýžď zahradní", "MĚKKÝŠI", "Cornu aspersum"),
    ("hřebenatka", "MĚKKÝŠI", "Pecten maximus"),
    ("chobotnice", "MĚKKÝŠI", "Octopus vulgaris"),
    ("chroustnatka", "MĚKKÝŠI", "Teredo navalis"),
    ("jantarka", "MĚKKÝŠI", "Succinea putris"),
    ("krakatice", "MĚKKÝŠI", "Architeuthis dux"),
    ("loděnka hlubinná", "MĚKKÝŠI", "Nautilus pompilius"),
    ("oblovka", "MĚKKÝŠI", "Lissachatina fulica"),
    ("okružák ploský", "MĚKKÝŠI", "Planorbarius corneus"),
    ("oliheň", "MĚKKÝŠI", "Loligo vulgaris"),
    ("ostranka", "MĚKKÝŠI", "Pinna nobilis"),
    ("páskovka", "MĚKKÝŠI", "Cepaea nemoralis"),
    ("perlorodka říční", "MĚKKÝŠI", "Margaritifera margaritifera"),
    ("perlotvorka mořská", "MĚKKÝŠI", "Pinctada margaritifera"),
    ("plovatka bahenní", "MĚKKÝŠI", "Lymnaea stagnalis"),
    ("plzák", "MĚKKÝŠI", "Arion rufus"),
    ("přílipka", "MĚKKÝŠI", "Patella vulgata"),
    ("sépie", "MĚKKÝŠI", "Sepia officinalis"),
    ("slávka", "MĚKKÝŠI", "Mytilus edulis"),
    ("slimák", "MĚKKÝŠI", "Limax maximus"),
    ("srdcovka", "MĚKKÝŠI", "Cerastoderma edule"),
    ("šášeň", "MĚKKÝŠI", "Solen marginatus"),
    ("škeble rybniční", "MĚKKÝŠI", "Anodonta cygnea"),
    ("ústřice", "MĚKKÝŠI", "Ostrea edulis"),
    ("ušeň", "MĚKKÝŠI", "Haliotis tuberculata"),
    ("zavinutec", "MĚKKÝŠI", "Cypraea tigris"),
    ("zej obrovský", "MĚKKÝŠI", "Tridacna gigas"),
    ("zéva", "MĚKKÝŠI", "Chlamys varia"),
    ("měchovec lidský", "HLÍSTICE", "Ancylostoma duodenale"),
    ("roup dětský", "HLÍSTICE", "Enterobius vermicularis"),
    ("svalovec stočený", "HLÍSTICE", "Trichinella spiralis"),
    ("škrkavka dětská", "HLÍSTICE", "Ascaris lumbricoides"),
    ("vlasovec mízní", "HLÍSTICE", "Wuchereria bancrofti"),
    ("drápkovec", "OSTATNÍ", "Onychophora"),
    ("vířníci", "OSTATNÍ", "Rotifera"),
    ("želvušky", "OSTATNÍ", "Tardigrada"),
]


def slug(name):
    table = str.maketrans("áčďéěíňóřšťúůýž", "acdeeinorstuuyz")
    s = name.translate(table).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def fetch_json(url, tries=8):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            wait = int(e.headers.get("Retry-After") or 0) or min(30, 3 * (i + 1))
            print("  %s -> wait %ss" % (e.code, wait), file=sys.stderr)
            time.sleep(wait + 1)
        except Exception as e:
            print("  err %s" % e, file=sys.stderr)
            time.sleep(2 * (i + 1))
    return None


def batch_pageimages(host, titles):
    """Vrátí dict {dotaz: (url, titulek)} pro dávku titulů."""
    out = {}
    for i in range(0, len(titles), 20):
        chunk = titles[i:i + 20]
        params = {
            "action": "query", "prop": "pageimages", "piprop": "thumbnail",
            "pithumbsize": "900", "redirects": "1", "format": "json",
            "titles": "|".join(chunk),
        }
        d = fetch_json("https://%s/w/api.php?%s" % (host, urllib.parse.urlencode(params)))
        if not d:
            continue
        norm = {}
        for n in d.get("query", {}).get("normalized", []):
            norm[n["from"]] = n["to"]
        redir = {}
        for r in d.get("query", {}).get("redirects", []):
            redir[r["from"]] = r["to"]
        by_title = {}
        for p in d.get("query", {}).get("pages", {}).values():
            th = p.get("thumbnail")
            if th and th.get("source"):
                by_title[p.get("title")] = (th["source"], p.get("title"))
        for t in chunk:
            key = redir.get(norm.get(t, t), norm.get(t, t))
            if key in by_title:
                out[t] = by_title[key]
        time.sleep(2.5)
    return out


def commons_search(term):
    params = {
        "action": "query", "generator": "search",
        "gsrsearch": "filetype:bitmap " + term, "gsrnamespace": "6",
        "gsrlimit": "3", "prop": "imageinfo", "iiprop": "url",
        "iiurlwidth": "900", "format": "json",
    }
    d = fetch_json("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params))
    time.sleep(2.5)
    if not d:
        return None
    for p in d.get("query", {}).get("pages", {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        if ii.get("thumburl"):
            return ii["thumburl"], p.get("title")
    return None


MAGIC = {
    b"\xff\xd8\xff": ".jpg",
    b"\x89PNG": ".png",
    b"GIF8": ".gif",
    b"RIFF": ".webp",
}


def to_thumb(url):
    """Převede URL originálu na thumbnail (originály vrací 429)."""
    url = url.split("?")[0]
    if "/thumb/" in url:
        return url
    m = re.match(r"(https://upload\.wikimedia\.org/wikipedia/[^/]+)/([0-9a-f])/([0-9a-f]{2})/([^/]+)$", url)
    if not m:
        return url
    base, a, b, name = m.groups()
    return "%s/thumb/%s/%s/%s/960px-%s" % (base, a, b, name, name)


def download(url, basename):
    """Stáhne obrázek přes curl (urllib dostává 429), ověří formát."""
    import subprocess
    candidates = [to_thumb(url), url]
    for attempt in range(6):
        for cand in candidates:
            tmp = basename + ".part"
            p = subprocess.run([
                "curl", "-sSL", "-m", "90", "-A", UA, "-o", tmp, "-w", "%{http_code}", cand,
            ], capture_output=True, text=True)
            code = (p.stdout or "").strip()
            ext = None
            if code == "200" and os.path.exists(tmp) and os.path.getsize(tmp) > 3000:
                with open(tmp, "rb") as fh:
                    head = fh.read(4)
                for magic, e in MAGIC.items():
                    if head.startswith(magic):
                        ext = e
                        break
            if ext:
                for old in (".jpg", ".png", ".gif", ".webp"):
                    if old != ext and os.path.exists(basename + old):
                        os.remove(basename + old)
                os.replace(tmp, basename + ext)
                time.sleep(2)
                return basename + ext
            if os.path.exists(tmp):
                os.remove(tmp)
            print("  dl %s %s" % (code, cand[-45:]), file=sys.stderr)
            time.sleep(6)
        time.sleep(10 * (attempt + 1))
    return None


def main():
    report_path = os.path.join(os.path.dirname(__file__), "..", "images.json")
    report = {}
    if os.path.exists(report_path):
        report = json.load(open(report_path))

    def has_image(name):
        base = os.path.join(OUT, slug(name))
        return any(os.path.exists(base + e) for e in (".jpg", ".png", ".gif", ".webp"))

    todo = [it for it in ITEMS if not has_image(it[0])]
    print("Ke stažení: %d" % len(todo), file=sys.stderr)

    cs_names = [it[0][0].upper() + it[0][1:] for it in todo]
    cs_map = batch_pageimages("cs.wikipedia.org", cs_names) if cs_names else {}
    latin = [it[2] for it in todo]
    en_map = batch_pageimages("en.wikipedia.org", latin) if latin else {}

    for name, group, lat in todo:
        base = os.path.join(OUT, slug(name))
        found = cs_map.get(name[0].upper() + name[1:]) or cs_map.get(name)
        if not found and lat in en_map:
            found = en_map[lat]
        if not found:
            print("commons hledam:", name, file=sys.stderr)
            found = commons_search(name) or commons_search(lat)
        if not found:
            report[name] = {"ok": False, "group": group, "latin": lat}
            print("CHYBI", name, file=sys.stderr)
            continue
        path = download(found[0], base)
        if path:
            report[name] = {"ok": True, "file": os.path.basename(path),
                           "src": found[1], "bytes": os.path.getsize(path)}
            print("OK", name, os.path.getsize(path), file=sys.stderr)
        else:
            report[name] = {"ok": False, "group": group, "latin": lat, "err": "download"}
        json.dump(report, open(report_path, "w"), ensure_ascii=False, indent=1)

    json.dump(report, open(report_path, "w"), ensure_ascii=False, indent=1)
    missing = [k for k, v in report.items() if not v.get("ok")]
    print("HOTOVO. chybi: %d -> %s" % (len(missing), ", ".join(missing)), file=sys.stderr)


if __name__ == "__main__":
    main()
