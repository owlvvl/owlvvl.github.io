#!/usr/bin/env python3
"""AM8 auto sync: EasyOrders Public API -> am8/am8.js (+ auto try-on layers).

Runs in GitHub Actions (hourly). The API key comes ONLY from the
EASYORDERS_API_KEY environment variable (GitHub Secret). It is never
printed, logged, or written to any file.

Rules:
- Existing curated products (matched by slug): price/name/sizes updated,
  curated images/gallery/try-on untouched.
- New product: appended to the rail + its category with store images.
  Try-on layer generated from the LAST gallery image (protocol photo:
  single piece, front, plain light background, margin around it, or
  transparent PNG). Quality gate rejects collages / edge-touching /
  bad coverage -> product still shows, just without try-on until fixed.
- Products removed from the store are NOT auto-deleted (safety); they are
  listed in the run log for a human decision.
- Unknown category slug: product is skipped and logged (never breaks site).
"""
import json, os, re, sys, tempfile, urllib.request

API = "https://api.easy-orders.net/api/v1/external-apps/products"
ROOT = os.environ.get("AM8_DIR", "am8")          # folder containing am8.js
JS = os.path.join(ROOT, "am8.js")
TRYON_DIR = os.path.join(ROOT, "assets", "tryon")

CAT_TYPE = {  # category slug -> try-on slot type
    "JACKET": "jacket", "HOODIE": "top", "Shirts": "top", "HOME": "top",
    "PANTS": "bottom", "SWEAT----PANTS": "bottom", "shoes": "shoes", "SUIT": "suit",
}
Z = {"shoes": 1, "bottom": 2, "top": 3, "suit": 3, "jacket": 4}


def fetch_products(key):
    items, page = [], 1
    while page <= 20:
        url = f"{API}?join=Variations.Props,Variants.VariationProps&page={page}&limit=100"
        req = urllib.request.Request(url, headers={"Api-Key": key, "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = json.load(r)
        batch = data if isinstance(data, list) else (data.get("data") or data.get("products") or [])
        if isinstance(batch, dict):
            batch = batch.get("data") or []
        if not batch:
            break
        items += batch
        if len(batch) < 100:
            break
        page += 1
    return items


def sizes_of(p):
    out = []
    for v in (p.get("variants") or p.get("Variants") or []):
        for prop in (v.get("variation_props") or v.get("VariationProps") or v.get("props") or []):
            val = prop.get("value") or prop.get("name")
            if val and str(val) not in out:
                out.append(str(val))
    for var in (p.get("variations") or p.get("Variations") or []):
        for prop in (var.get("props") or var.get("Props") or []):
            val = prop.get("value") or prop.get("name")
            if val and str(val) not in out and len(str(val)) <= 6:
                out.append(str(val))
    return out or None


def images_of(p):
    imgs = []
    for im in (p.get("images") or []):
        u = im if isinstance(im, str) else (im.get("url") or im.get("src") or im.get("path"))
        if u:
            imgs.append(u)
    thumb = p.get("thumb") or p.get("thumbnail") or p.get("image")
    if thumb and thumb not in imgs:
        imgs.insert(0, thumb)
    return [u if u.startswith("http") else "https://" + u.lstrip("/") for u in imgs]


def cat_slug_of(p, known):
    for c in (p.get("categories") or []):
        s = c if isinstance(c, str) else (c.get("slug") or c.get("name"))
        if s in known:
            return s
    return None


def make_tryon(last_img_url, typ, slug):
    """Download protocol photo, quality-gate it, build layer. Returns rel path or None."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from auto_layer import make_layer, quality_gate
    safe = re.sub(r"[^A-Za-z0-9_-]+", "-", slug).strip("-") or "product"
    out_rel = f"assets/tryon/auto-{safe}.webp"
    out_abs = os.path.join(ROOT, out_rel)
    if os.path.exists(out_abs):
        return out_rel
    try:
        with tempfile.NamedTemporaryFile(suffix=".img", delete=False) as f:
            req = urllib.request.Request(last_img_url, headers={"User-Agent": "AM8-sync"})
            with urllib.request.urlopen(req, timeout=60) as r:
                f.write(r.read())
            tmp = f.name
        ok, info = quality_gate(tmp)
        if not ok:
            print(f"  try-on skipped for {slug}: quality gate {info} "
                  f"(last gallery image must be single piece, plain light bg, margin)")
            return None
        layer, _ = make_layer(tmp, typ)
        os.makedirs(TRYON_DIR, exist_ok=True)
        layer.save(out_abs, quality=88)
        print(f"  try-on layer built: {out_rel} gate={info}")
        return out_rel
    except Exception as e:
        print(f"  try-on skipped for {slug}: {type(e).__name__}: {e}")
        return None


def main():
    fixture = os.environ.get("AM8_FIXTURE")
    if fixture:
        remote = json.load(open(fixture))
        if isinstance(remote, dict):
            remote = remote.get("data") or []
    else:
        key = os.environ.get("EASYORDERS_API_KEY", "").strip()
        if not key:
            print("EASYORDERS_API_KEY secret is missing - nothing synced."); return 0
        remote = fetch_products(key)
    print(f"store products fetched: {len(remote)}")

    src = open(JS, encoding="utf-8").read()
    m = re.search(r"const PRODUCTS = (\[.*?\]);", src, re.S)
    c = re.search(r"const CATS = (\[.*?\]);", src, re.S)
    products = json.loads(m.group(1)); cats = json.loads(c.group(1))
    known_cats = {x["slug"]: x["label"] for x in cats}
    by_slug = {p["slug"]: p for p in products}
    changed, added, skipped = [], [], []

    for rp in remote:
        slug = rp.get("slug")
        if not slug:
            continue
        price = rp.get("sale_price") or rp.get("price")
        try:
            price = int(round(float(price)))
        except (TypeError, ValueError):
            skipped.append((slug, "no price")); continue
        sizes = sizes_of(rp)
        if slug in by_slug:
            p = by_slug[slug]
            if p["price"] != price:
                p["price"] = price; changed.append(slug)
            if sizes and p.get("sizes") != sizes:
                p["sizes"] = sizes; changed.append(slug + " sizes")
            continue
        cat = cat_slug_of(rp, known_cats)
        imgs = images_of(rp)
        if not cat:
            skipped.append((slug, "unknown category")); continue
        if not imgs:
            skipped.append((slug, "no images")); continue
        p = {"name": rp.get("name") or slug, "price": price, "slug": slug,
             "img": imgs[0], "cat": cat, "w": 720, "h": 864,
             "catname": known_cats[cat], "i": len(products), "cut": False,
             "sizes": sizes, "gallery": imgs}
        products.append(p); by_slug[slug] = p; added.append(slug)
        typ = CAT_TYPE.get(cat)
        if typ:
            layer = make_tryon(imgs[-1], typ, slug)
            if layer:
                entry = (f"  {p['i']}: {{ file: abs('{layer}'), type: '{typ}', z: {Z[typ]} }},\n")
                src = src.replace("const TRYON = {\n", "const TRYON = {\n" + entry, 1)

    store_slugs = {rp.get("slug") for rp in remote}
    missing = [p["slug"] for p in products if p["slug"] not in store_slugs]
    if missing:
        print("in site but not in store (kept, human decision):", ", ".join(missing))
    for s, why in skipped:
        print(f"skipped {s}: {why}")
    print(f"added: {added or '-'} | updated: {changed or '-'}")
    if not added and not changed:
        print("no changes - am8.js untouched"); return 0
    src = src[:m.start(1)] + json.dumps(products, ensure_ascii=False) + src[m.end(1):]
    open(JS, "w", encoding="utf-8").write(src)
    print(f"am8.js updated: {len(products)} products")
    return 0


if __name__ == "__main__":
    sys.exit(main())
