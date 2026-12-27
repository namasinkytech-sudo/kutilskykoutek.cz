#!/usr/bin/env python3
"""
Kutilský koutek – generátor statického webu.

Načte content/site.json a content/products/*.json, vytvoří zmenšeniny fotek
a vygeneruje kompletní web do složky _site/.

Použití:
    python build.py                  # sestaví web do _site/
    python build.py --serve          # sestaví a spustí náhled na http://localhost:8000
    python build.py --redirects      # navíc vytvoří přesměrování pro namasinky.tech
    python build.py --next-id n      # vypíše další volný kód výrobku (n-010, tt-009, h0-007…)
"""

import argparse
import functools
import http.server
import json
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.parse import quote

from jinja2 import Environment, FileSystemLoader, select_autoescape
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
OUT = ROOT / "_site"
DOMAIN = "kutilskykoutek.cz"
BASE_URL = f"https://{DOMAIN}"

# Kategorie a štítky – musí odpovídat volbám v admin/config.yml.
# Kategorie = druh výrobku (filtr „jedna z“). Štítek (FEATURE_TAGS) = vlastnost,
# kterou může mít výrobek z jakékoli kategorie (samostatný přepínač ve filtru).
TAGS = {
    "buildings":      ("Budovy", "🏠"),
    "vegetation":     ("Vegetace a terén", "🌳"),
    "vehicles":       ("Vozidla", "🚗"),
    "props":          ("Doplňky a rekvizity", "📦"),
    "infrastructure": ("Kolejová infrastruktura", "🏗️"),
    "tematicke":      ("Tematické", "🎨"),
    "uzitkove":       ("Užitkové", "🧰"),
    "lighting":       ("S osvětlením", "💡"),
}
FEATURE_TAGS = {"lighting"}

# Kód výrobku = název souboru = adresa stránky. Nikdy se nemění ani nepoužije znovu.
ID_RE = re.compile(r"^[a-z0-9]+-\d{3}$")

# Velikosti generovaných fotek: (šířka, výška, režim)
SIZES = {
    "sq":    (480, 480, "crop"),    # kruhy na rozcestnících
    "card":  (640, 480, "crop"),    # karta výrobku 4:3
    "thumb": (360, 270, "crop"),    # náhledy v galerii
    "large": (1600, 1600, "fit"),   # plná velikost (lightbox)
}

warnings = []
errors = []


def warn(msg):
    warnings.append(msg)
    print(f"  ! {msg}")


def error(msg):
    """Chyba v datech: web se nesestaví (starý web na serveru zůstane beze změny)."""
    errors.append(msg)
    print(f"  ✗ {msg}")


# ── Fotky ─────────────────────────────────────────────

def make_images(src_path):
    """Vytvoří všechny velikosti fotky, vrátí dict {velikost: url} nebo None."""
    src = ROOT / src_path.lstrip("/")
    if not src.exists():
        warn(f"Fotka neexistuje: {src_path}")
        return None
    stem = src.stem
    urls = {}
    img = None
    for key, (w, h, mode) in SIZES.items():
        dst = OUT / "img" / f"{stem}-{key}.jpg"
        urls[key] = f"/img/{dst.name}"
        if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime:
            continue
        if img is None:
            img = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        if mode == "crop":
            out = ImageOps.fit(img, (w, h), Image.LANCZOS)
        else:
            out = img.copy()
            out.thumbnail((w, h), Image.LANCZOS)
        dst.parent.mkdir(parents=True, exist_ok=True)
        out.save(dst, "JPEG", quality=82, progressive=True, optimize=True)
    return urls


# ── Pomocné funkce ────────────────────────────────────

def format_price(value, unit=""):
    value = (value or "").strip()
    if not value:
        return ""
    text = value if "Kč" in value else f"{value} Kč"
    unit = (unit or "").strip().lstrip("/").strip()
    return f"{text} / {unit}" if unit else text


def parse_price(value, code=""):
    """Číselná cena (Kč) pro řazení výpisu; prázdná cena = None (Cena na dotaz)."""
    value = (value or "").strip()
    if not value:
        return None
    m = re.search(r"\d+(?:[.,]\d+)?", value.replace(" ", "").replace("\u00a0", ""))
    if not m:
        warn(f"{code}: cenu „{value}“ nelze přečíst jako číslo, výrobek se v řazení podle ceny řadí na konec")
        return None
    num = float(m.group(0).replace(",", "."))
    return int(num) if num == int(num) else num


def paragraphs(text):
    return [p.strip() for p in (text or "").split("\n\n") if p.strip()]


def mailto(email, subject, body):
    return f"mailto:{email}?subject={quote(subject)}&body={quote(body)}"


# ── Načtení dat ───────────────────────────────────────

def load():
    site = json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))
    sections = {s["id"]: s for s in site["sections"]}
    scales = {s["id"]: s for s in site["scales"]}

    products = []
    for f in sorted((CONTENT / "products").glob("*.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        p["id"] = f.stem

        # Kód výrobku (platí i pro nezveřejněné výrobky)
        if not ID_RE.match(f.stem):
            error(f"{f.name}: název souboru musí mít tvar 'n-010' (předpona-třímístné číslo); "
                  "výrobek v administraci vyplňte pole Kód výrobku")
        if p.get("code") and p["code"] != f.stem:
            error(f"{f.name}: pole code '{p['code']}' se liší od názvu souboru – kód se nesmí měnit")
        if not p.get("code"):
            warn(f"{f.name}: chybí pole code")
        if p.get("legacy_code") and not ID_RE.match(p["legacy_code"]):
            error(f"{f.name}: legacy_code '{p['legacy_code']}' nemá tvar 'tt-005'")
        if p.get("section") == "zeleznice" and p.get("scale") and f.stem.rsplit("-", 1)[0] != p["scale"]:
            error(f"{f.name}: předpona kódu musí odpovídat měřítku '{p['scale']}'")

        if not p.get("published", True):
            HIDDEN_PRODUCTS.append(p)
            continue
        if p.get("section") not in sections:
            warn(f"{f.name}: neznámá sekce '{p.get('section')}' – výrobek přeskočen")
            continue
        if p["section"] == "zeleznice" and p.get("scale") not in scales:
            warn(f"{f.name}: železnice bez platného měřítka – výrobek přeskočen")
            continue
        if p["section"] != "zeleznice":
            p["scale"] = ""
        for t in p.get("tags", []):
            if t not in TAGS:
                warn(f"{f.name}: neznámá kategorie '{t}' – ignoruje se")
        p["tags"] = [t for t in p.get("tags", []) if t in TAGS]
        if not (p.get("summary") or "").strip():
            warn(f"{f.name}: chybí krátký popis (karta výrobku)")

        # Cena nahoře a cena v jediné variantě se musí shodovat
        items = [it for g in p.get("variants") or [] for it in g.get("items") or []]
        if p.get("price") and len(items) == 1 and (items[0].get("price") or "") != p["price"]:
            warn(f"{f.name}: cena '{p['price']}' se liší od ceny varianty '{items[0].get('price')}'")

        p.setdefault("order", 999)
        products.append(p)

    seen = {}
    for p in products:
        if p["order"] != 999 and p["order"] in seen:
            warn(f"{p['id']}: pořadí {p['order']} má i {seen[p['order']]}")
        seen.setdefault(p["order"], p["id"])

    products.sort(key=lambda p: (p.get("order") or 999, p["title"]))
    return site, sections, scales, products


def next_id(prefix):
    """Další volný kód pro předponu (n, tt, h0…).

    U měřítek železnice je číslo jedním výrobkem ve všech měřítkách, proto se bere
    nejvyšší číslo ze všech měřítek + 1.
    Jiné předpony (např. lit) se čísluje samostatně. Počítá i s výrobky, které už byly
    smazány (z historie gitu, je-li k dispozici), aby se číslo nikdy nepoužilo znovu."""
    try:
        scale_ids = {s["id"] for s in json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))["scales"]}
    except (OSError, ValueError, KeyError):
        scale_ids = set()
    prefixes = scale_ids if prefix in scale_ids else {prefix}
    stems = {f.stem for f in (CONTENT / "products").glob("*.json")}
    try:
        out = subprocess.run(
            ["git", "log", "--all", "--name-only", "--format=", "--", "content/products"],
            cwd=ROOT, capture_output=True, text=True, timeout=30, check=True).stdout
        stems |= {Path(line).stem for line in out.splitlines() if line.startswith("content/products/")}
    except (OSError, subprocess.SubprocessError):
        pass
    nums = [int(s.rsplit("-", 1)[1]) for s in stems
            if ID_RE.match(s) and s.rsplit("-", 1)[0] in prefixes]
    return f"{prefix}-{max(nums, default=0) + 1:03d}"


def product_url(p):
    if p["section"] == "zeleznice":
        return f"/zeleznice/{p['scale']}/{p['id']}/"
    return f"/{p['section']}/{p['id']}/"


# ── Sestavení ─────────────────────────────────────────

def build(make_redirects=False):
    print("Sestavuji web…")
    site, sections, scales, products = load()
    if errors:
        print(f"\nChyb v datech: {len(errors)} – web se nesestaví. Opravte je a spusťte znovu.")
        return 1

    # Zachovat vygenerované fotky (cache), zbytek smazat
    if OUT.exists():
        for item in OUT.iterdir():
            if item.name != "img":
                shutil.rmtree(item) if item.is_dir() else item.unlink()
    OUT.mkdir(exist_ok=True)

    # Fotky a odvozené údaje výrobků
    used_images = set()
    for p in products:
        p["url"] = product_url(p)
        p["images"] = []
        for ph in p.get("photos") or []:
            urls = make_images(ph)
            if urls:
                p["images"].append(urls)
                used_images.update(Path(u).name for u in urls.values())
        p["cover"] = p["images"][0] if p["images"] else None
        p["price_text"] = format_price(p.get("price"))
        p["price_num"] = parse_price(p.get("price"), p["id"])
        note = (p.get("price_note") or "").strip().lstrip("/").strip()
        p["price_note_text"] = (f"/ {note}" if note and " " not in note else note) if p["price_text"] else ""
        p["paragraphs"] = paragraphs(p.get("description"))
        for g in p.get("variants") or []:
            for it in g.get("items") or []:
                it["price_text"] = format_price(it.get("price"), it.get("unit"))
        sc = scales.get(p["scale"])
        label = f"{p['title']} – {sc['title']}" if sc else p["title"]
        p["scale_obj"] = sc
        p["mailto"] = mailto(
            site["email"], f"Poptávka: {label}",
            f"Dobrý den,\n\nmám zájem o: {label}\nVarianta:\nPočet kusů:\n\nDěkuji.\n")

    # Obrázky kruhů (vlastní obrázek ze site.json, jinak první fotka v sekci)
    def circle_image(custom, items):
        if custom:
            urls = make_images(custom)
            if urls:
                used_images.update(Path(u).name for u in urls.values())
                return urls["sq"]
        for it in items:
            if it["cover"]:
                return it["cover"]["sq"]
        return None

    visible_sections = []
    for s in site["sections"]:
        items = [p for p in products if p["section"] == s["id"]]
        s["count"] = len(items)
        s["url"] = f"/{s['id']}/"
        s["img"] = circle_image(s.get("image"), items)
        s["soon"] = not items
        if s.get("visible", True) and (items or s.get("show_empty")):
            visible_sections.append(s)

    visible_scales = []
    for sc in site["scales"]:
        items = [p for p in products if p["scale"] == sc["id"]]
        sc["count"] = len(items)
        sc["url"] = f"/zeleznice/{sc['id']}/"
        sc["img"] = circle_image(sc.get("image"), items)
        if items:
            visible_scales.append(sc)

    env = Environment(loader=FileSystemLoader(ROOT / "templates"),
                      autoescape=select_autoescape(["html"]),
                      trim_blocks=True, lstrip_blocks=True)
    common = dict(site=site, nav_sections=[s for s in visible_sections if not s["soon"]], tags=TAGS,
                  base_url=BASE_URL, year=date.today().year)
    pages = []

    def render(tpl, path, **ctx):
        dst = OUT / path.lstrip("/") / "index.html" if path.endswith("/") else OUT / path.lstrip("/")
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(env.get_template(tpl).render(**common, path=path, **ctx), encoding="utf-8")
        if path.endswith("/"):
            pages.append(path)

    def used_tags(items):
        """Kategorie (druh výrobku), které se v daném výpisu opravdu vyskytují."""
        return [t for t in TAGS if t not in FEATURE_TAGS and any(t in p["tags"] for p in items)]

    def used_features(items):
        """Štítky (např. S osvětlením), které má aspoň jeden výrobek ve výpisu."""
        return [t for t in TAGS if t in FEATURE_TAGS and any(t in p["tags"] for p in items)]

    # Úvod
    render("circles.html", "/", circles=visible_sections, hero=True,
           title=site["title"], eyebrow=site["tagline"], heading=site["title"])

    # Sekce
    for s in visible_sections:
        if s["soon"]:
            continue
        items = [p for p in products if p["section"] == s["id"]]
        if s["id"] == "zeleznice":
            render("circles.html", s["url"], circles=visible_scales, hero=False,
                   title=s["title"], eyebrow="Vyberte měřítko", heading=s["title"],
                   crumbs=[("Úvod", "/")])
            for sc in visible_scales:
                sitems = [p for p in items if p["scale"] == sc["id"]]
                render("listing.html", sc["url"], products=sitems, filters=used_tags(sitems),
                       features=used_features(sitems),
                       title=f"{sc['title']} – {sc['ratio']} | {s['title']}",
                       eyebrow=f"Měřítko {sc['ratio']}", heading=sc["title"],
                       crumbs=[("Úvod", "/"), (s["title"], s["url"])])
        else:
            render("listing.html", s["url"], products=items, filters=used_tags(items),
                   features=used_features(items),
                   title=s["title"], eyebrow=s.get("description", ""), heading=s["title"],
                   crumbs=[("Úvod", "/")])

    # Detaily výrobků
    for p in products:
        s = sections[p["section"]]
        if s not in visible_sections:
            continue
        crumbs = [("Úvod", "/"), (s["title"], s["url"])]
        if p["scale_obj"]:
            crumbs.append((p["scale_obj"]["title"], p["scale_obj"]["url"]))
        render("product.html", p["url"], p=p, title=p["title"], crumbs=crumbs)

    # Ostatní stránky
    render("about.html", "/o-nas/", title="O nás", crumbs=[("Úvod", "/")])
    render("404.html", "/404.html", title="Stránka nenalezena")

    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{BASE_URL}{u}</loc><lastmod>{date.today()}</lastmod></url>\n" for u in pages)
        + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nDisallow: /admin/\n\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")
    (OUT / "CNAME").write_text(DOMAIN + "\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    shutil.copytree(ROOT / "static", OUT / "static")
    shutil.copytree(ROOT / "admin", OUT / "admin")

    # Smazat fotky, které už nejsou použité
    for f in (OUT / "img").glob("*.jpg"):
        if f.name not in used_images:
            f.unlink()

    if make_redirects:
        build_redirects(env, products)

    print(f"Hotovo: {len(products)} výrobků, {len(pages)} stránek → {OUT}")
    if warnings:
        print(f"Upozornění: {len(warnings)}")
    return 0


# Skryté výrobky (published: false). Nemají vlastní stránku, ale jejich staré adresy ze starého webu
# se přesměrují aspoň na výpis měřítka.
HIDDEN_PRODUCTS = []

# Nejvyšší číslo výrobku, které mělo stránku na starém webu namasinky.tech (podle měřítka).
OLD_SITE_MAX = {"n": 9, "tt": 8, "h0": 6}


def build_redirects(env, products):
    """Stránky pro starý web namasinky.tech, které přesměrují na nový web."""
    out = ROOT / "redirect-namasinky"
    if out.exists():
        shutil.rmtree(out)
    mapping = {
        "index.html": "/zeleznice/",
        "h0.html": "/zeleznice/h0/",
        "tt.html": "/zeleznice/tt/",
        "n.html": "/zeleznice/n/",
        "various.html": "/zeleznice/",
        "o-nas.html": "/o-nas/",
        "404.html": "/zeleznice/",
    }
    # Starý web znal jen výrobky do nejvyššího čísla v měřítku (OLD_SITE_MAX) se starými kódy. Po přečíslování (legacy_code) vede
    # stará adresa na výrobek, který ten kód dnes nese pod novým.
    legacy_codes = {p["legacy_code"] for p in products if p.get("legacy_code")}
    for p in products:
        prefix, number = p["id"].rsplit("-", 1)
        if not p.get("legacy_code") and p["id"] in legacy_codes:
            continue  # kód uvolněný přečíslováním, dnes nový výrobek (na starém webu nebyl)
        old_code = p.get("legacy_code") or (p["id"] if int(number) <= OLD_SITE_MAX.get(prefix, 0) else "")
        if not old_code or old_code.split("-")[0] not in OLD_SITE_MAX:
            continue
        key = f"products/{old_code}/index.html"
        if key in mapping:
            error(f"přesměrování: starý kód {old_code} má víc výrobků ({p['id']})")
        mapping[key] = p["url"]
    # Skrytý výrobek: stará adresa vede na výpis měřítka, ne do prázdna.
    for p in HIDDEN_PRODUCTS:
        code = p.get("code", "")
        old_code = p.get("legacy_code") or code
        prefix, _, number = old_code.rpartition("-")
        if not (number.isdigit() and prefix in OLD_SITE_MAX and int(number) <= OLD_SITE_MAX[prefix]):
            continue
        if not p.get("legacy_code") and code in legacy_codes:
            continue
        key = f"products/{old_code}/index.html"
        if key in mapping:
            error(f"přesměrování: starý kód {old_code} má víc výrobků ({code})")
        mapping[key] = f"/zeleznice/{prefix}/"
    tpl = env.get_template("redirect.html")
    for old, new in mapping.items():
        dst = out / old
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(tpl.render(target=BASE_URL + new), encoding="utf-8")
    (out / "CNAME").write_text("namasinky.tech\n", encoding="utf-8")
    (out / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
    print(f"Přesměrování: {len(mapping)} stránek → {out}")


def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
    print("Náhled: http://localhost:8000  (ukončení Ctrl+C)")
    http.server.ThreadingHTTPServer(("", 8000), handler).serve_forever()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--serve", action="store_true", help="po sestavení spustit náhled")
    ap.add_argument("--redirects", action="store_true", help="vytvořit přesměrování pro namasinky.tech")
    ap.add_argument("--next-id", metavar="PŘEDPONA", help="vypsat další volný kód výrobku (n, tt, h0…)")
    args = ap.parse_args()
    if args.next_id:
        print(next_id(args.next_id))
        sys.exit(0)
    code = build(args.redirects)
    if args.serve:
        serve()
    sys.exit(code)
