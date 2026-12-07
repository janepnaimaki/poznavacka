#!/usr/bin/env python3
"""Vygeneruje data.js pro stránku poznávačky."""
import importlib.util
import json
import os

HERE = os.path.dirname(__file__)
ROOT = os.path.join(HERE, "..")

spec = importlib.util.spec_from_file_location("fetch", os.path.join(HERE, "fetch_images.py"))
fetch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fetch)

ALIASES = {
    "čtyřhranka smrtelná": ["čtyřhranka", "čtyřhranka fleckerova"],
    "houba říční": ["vodní houba říční"],
    "korál červený": ["korál"],
    "kořenoústka": ["kořenoústka plicnatá"],
    "medúzka sladkovodní": ["medúzka"],
    "měchýřovka portugalská": ["měchýřovka", "portugalská loď"],
    "mozkovník": ["mozkovník obecný"],
    "nezmar": ["nezmar hnědý", "nezmar zelený"],
    "pásovnice Venušina": ["pásovnice", "venušin pás"],
    "pérovník svítivý": ["pérovník"],
    "sasanka cizopasná": ["sasanka"],
    "talířovka ušatá": ["talířovka"],
    "krevnička močová": ["krevnička"],
    "motolice kopinatá": ["motolice"],
    "žábrohlíst dvojitý": ["žábrohlíst"],
    "afroditka": ["afroditka plstnatá"],
    "hltanovka": ["hltanovka bahenní"],
    "chobotnatka rybí": ["chobotnatka"],
    "nereidka": ["nereidka pestrá"],
    "nitěnka": ["nitěnka obecná"],
    "pijavka lékařská": ["pijavka"],
    "žížala obecná": ["žížala"],
    "argonaut": ["argonaut mořský"],
    "bahenka živorodá": ["bahenka"],
    "hlemýžď zahradní": ["hlemýžď"],
    "hřebenatka": ["hřebenatka svatojakubská", "mušle sv. jakuba", "mušle svatého jakuba"],
    "chroustnatka": ["chroustnatka mořská"],
    "jantarka": ["jantarka obecná"],
    "loděnka hlubinná": ["loděnka"],
    "oblovka": ["oblovka obrovská", "achatina", "oblovka žravá"],
    "okružák ploský": ["okružák"],
    "ostranka": ["ostranka jaderská"],
    "páskovka": ["páskovka keřová"],
    "perlorodka říční": ["perlorodka"],
    "perlotvorka mořská": ["perlotvorka"],
    "plovatka bahenní": ["plovatka"],
    "plzák": ["plzák lesní", "plzák španělský"],
    "přílipka": ["přílipka obecná"],
    "slávka": ["slávka jedlá"],
    "slimák": ["slimák popelavý"],
    "srdcovka": ["srdcovka jedlá"],
    "šášeň": ["šášeň obecná"],
    "škeble rybniční": ["škeble"],
    "ústřice": ["ústřice jedlá"],
    "ušeň": ["ušeň mořská"],
    "zavinutec": ["zavinutec tygrovaný"],
    "zej obrovský": ["zej"],
    "měchovec lidský": ["měchovec"],
    "roup dětský": ["roup"],
    "svalovec stočený": ["svalovec"],
    "škrkavka dětská": ["škrkavka"],
    "vlasovec mízní": ["vlasovec"],
    "drápkovec": ["drápkovec žíhaný"],
    "vířníci": ["vířník"],
    "želvušky": ["želvuška", "medvíďátko"],
}

LATIN_LABEL = {
    "vířníci": "Rotifera",
    "želvušky": "Tardigrada",
    "drápkovec": "Onychophora",
    "chobotnice": "Octopus vulgaris",
    "oliheň": "Loligo vulgaris",
    "sépie": "Sepia officinalis",
    "krakatice": "Architeuthis dux",
    "pérovník svítivý": "Pennatula phosphorea",
    "sasanka cizopasná": "Calliactis parasitica",
}

EXTS = (".jpg", ".png", ".gif", ".webp")

items = []
missing = []
for name, group, latin in fetch.ITEMS:
    base = os.path.join(ROOT, "images", fetch.slug(name))
    path = next((base + e for e in EXTS if os.path.exists(base + e)), None)
    if not path:
        missing.append(name)
        continue
    items.append({
        "name": name,
        "group": group,
        "latin": LATIN_LABEL.get(name, latin),
        "img": "images/" + os.path.basename(path),
        "aliases": ALIASES.get(name, []),
    })

out = "/* Automaticky generováno: scripts/build_data.py */\nwindow.ORGANISMS = " + \
      json.dumps(items, ensure_ascii=False, indent=1) + ";\n"
with open(os.path.join(ROOT, "data.js"), "w", encoding="utf-8") as f:
    f.write(out)

print("Zapsáno %d druhů do data.js" % len(items))
if missing:
    print("CHYBI obrázek pro:", ", ".join(missing))
