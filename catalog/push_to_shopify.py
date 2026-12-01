"""Push the Drunken Glass catalog (catalog.json + images) to Shopify. Idempotent (looks up by handle).

Usage: python -I push_to_shopify.py <catalog_dir> <env_file> [--only HANDLE] [--archive-old]
"""
import base64, html, json, re, sys, time
from pathlib import Path
from urllib import request, error

CAT = Path(sys.argv[1]); ENV = Path(sys.argv[2]); ARGS = sys.argv[3:]
ONLY = ARGS[ARGS.index("--only") + 1] if "--only" in ARGS else None
env = dict(l.split("=", 1) for l in ENV.read_text().splitlines() if "=" in l and not l.startswith("#"))
BASE = f"https://{env['SHOPIFY_STORE_DOMAIN'].strip()}/admin/api/2024-10"
TOKEN = env["SHOPIFY_ADMIN_API_ACCESS_TOKEN"].strip()
data = json.loads((CAT / "catalog.json").read_text(encoding="utf-8"))
LOG = CAT / "shopify_push_log.json"
log = json.loads(LOG.read_text()) if LOG.exists() else {"products": {}, "collections": {}}


def api(method, path, body=None, tries=6):
    for i in range(tries):
        req = request.Request(BASE + path, method=method,
                              data=json.dumps(body).encode() if body is not None else None,
                              headers={"X-Shopify-Access-Token": TOKEN, "Content-Type": "application/json"})
        try:
            with request.urlopen(req, timeout=120) as r:
                time.sleep(0.55)
                txt = r.read().decode()
                return json.loads(txt) if txt else {}
        except error.HTTPError as e:
            msg = e.read().decode()[:500]
            if e.code in (429, 500, 502, 503, 504) and i < tries - 1:
                time.sleep(2 + 2 * i); continue
            raise RuntimeError(f"{method} {path} -> {e.code} {msg}")


SMALL = {"a", "an", "in", "of", "and", "the", "or", "for", "to"}


def title_case(s):
    w = s.split()
    return " ".join(x if x == "&" else (x if (i and x in SMALL) else x[:1].upper() + x[1:]) for i, x in enumerate(w))


def coll_title(c):
    return title_case(c).replace("'S", "'s")


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("&", " ").replace("'", "")).strip("-")


def gql(query, variables):
    r = api("POST", "/graphql.json", {"query": query, "variables": variables})
    errs = r.get("errors") or [e for v in (r.get("data") or {}).values() for e in (v or {}).get("userErrors", [])]
    if errs:
        raise RuntimeError(errs)
    return r


def set_count(s):
    m = re.search(r"\d+", s or "")
    return int(m.group()) if m else 1


def spec_metafields(p):
    cap = f'{p["capacity_oz"]} fl oz ({p["capacity_ml"]} ml)'
    out = [("capacity", cap), ("model_number", p["model"]), ("material", "Borosilicate glass"),
           ("care", f'{p["dishwasher"]} · {p["microwave"]}'), ("google_product_category", p["google_category"]),
           ("set_sizes", ", ".join(p["sets"]))]
    if p.get("height_in"):
        out.append(("height", f'{p["height_in"]:g} in ({p["height_mm"]} mm)'))
    if p.get("width_mm"):
        out.append(("width", f'{p["width_in"]:g} in ({p["width_mm"]:g} mm) at widest'))
    if p.get("weight_g"):
        out.append(("weight_per_glass", f'{p["weight_oz"]:g} oz ({p["weight_g"]:g} g)'))
    return out


def clean_desc(t):
    t = re.sub(r",?\s*about \[height\] in tall x \[width\] in wide", "", t or "")
    assert "[" not in t, t
    return "".join(f"<p>{html.escape(p.strip()).replace(chr(10), '<br>')}</p>" for p in t.split("\n\n") if p.strip())


# Existing theme collections the storefront sections read from
THEME_MAP = {
    "Glass": ["tumblers"], "Mug": ["mugs"], "Stem": ["cocktail-glasses", "wine-glasses"],
    "Goblet": ["cocktail-glasses", "wine-glasses"], "Carafe": [],
}
EXTRA = {"Tinted Double Glass": ["double-glass"], "Double Glass Tumbler": ["double-glass"],
         "Tea & Coffee": ["espresso-tea"]}


def product_payload(p):
    real_colors = [c for c in p["colors"] if "[" not in str(c)]
    variants = []
    for v in p["variants"]:
        if "[" in str(v["color"]):
            if real_colors:
                continue
            variants.append({"option1": v["set"], "sku": v["sku"].replace("-[COL]", ""), "price": str(v["price"])})
        else:
            variants.append({"option1": v["set"], "option2": v["color"], "sku": v["sku"], "price": str(v["price"])})
    for v in variants:
        v.update(inventory_management=None, inventory_policy="continue", requires_shipping=True, taxable=True)
        if p.get("weight_g"):  # glass weight x pieces (box weight not measured yet)
            n = set_count(v["option1"]) * (2 if p["type"] == "Carafe" else 1)
            v.update(grams=int(p["weight_g"] * n), weight=round(p["weight_g"] * n / 1000, 3), weight_unit="kg")
    options = [{"name": "Set"}] + ([{"name": "Color"}] if real_colors else [])
    w = p["web"]
    cap = f'{p["capacity_oz"]} fl oz ({p["capacity_ml"]} ml)'
    tags = sorted(set(p["collections"] + [p["type"].lower(), "drunken glass", "borosilicate"]
                      + ([] if real_colors else ["colors-tbc"])))
    return {
        "title": title_case(w["Product name (H1)"]), "handle": p["handle"], "body_html": clean_desc(w["Product description"]),
        "vendor": "Drunken Glass", "product_type": {"Stem": "Stemware", "Goblet": "Goblets", "Glass": "Glasses",
                                                    "Mug": "Mugs", "Carafe": "Carafes"}[p["type"]],
        "tags": ", ".join(tags), "status": "active", "published": True, "published_scope": "web",
        "options": options, "variants": variants,
        "metafields_global_title_tag": w["SEO title"], "metafields_global_description_tag": w["Meta description"],
    }


def ensure_collection(handle, title):
    if handle in log["collections"]:
        return log["collections"][handle]
    found = api("GET", f"/custom_collections.json?handle={handle}")["custom_collections"]
    if found:
        cid = found[0]["id"]
    else:
        cid = api("POST", "/custom_collections.json", {"custom_collection": {
            "title": title, "handle": handle, "published": True, "sort_order": "manual"}})["custom_collection"]["id"]
        print("  + collection", handle)
    log["collections"][handle] = cid
    return cid


def save():
    LOG.write_text(json.dumps(log, indent=1))


# ---------- collections ----------
for c in data["collections"]:
    ensure_collection(slug(c), coll_title(c))
for h in ["all", "frontpage", "tumblers", "mugs", "cocktail-glasses", "wine-glasses", "double-glass", "espresso-tea"]:
    ensure_collection(h, h)
save()

# ---------- products ----------
keep_handles = set()
for p in data["products"]:
    keep_handles.add(p["handle"])
    if ONLY and p["handle"] != ONLY:
        continue
    payload = product_payload(p)
    found = api("GET", f"/products.json?handle={p['handle']}&fields=id,images,variants")["products"]
    if found:
        pid = found[0]["id"]
        upd = {k: v for k, v in payload.items() if k not in ("variants", "options", "metafields")}
        upd["id"] = pid
        api("PUT", f"/products/{pid}.json", {"product": upd})
        n_img = len(found[0]["images"])
        print("~", p["name"], pid)
    else:
        prod = api("POST", "/products.json", {"product": payload})["product"]
        pid, n_img = prod["id"], 0
        print("+", p["name"], pid, len(prod["variants"]), "variants")
    log["products"][p["handle"]] = pid
    save()
    # spec metafields (upsert)
    gql("mutation($m:[MetafieldsSetInput!]!){metafieldsSet(metafields:$m){userErrors{field message}}}",
        {"m": [{"ownerId": f"gid://shopify/Product/{pid}", "namespace": "custom", "key": k,
                "type": "single_line_text_field", "value": str(v)} for k, v in spec_metafields(p)]})
    # variant sync by SKU (price, weight)
    if found:
        want = {v["sku"]: v for v in payload["variants"]}
        for v in found[0]["variants"]:
            w = want.get(v["sku"])
            if w and (abs(float(v["price"]) - float(w["price"])) > 0.001 or v.get("grams") != w.get("grams")):
                api("PUT", f"/variants/{v['id']}.json", {"variant": {"id": v["id"], "price": w["price"],
                    **{k: w[k] for k in ("grams", "weight", "weight_unit") if k in w}}})
    # images (append missing, in catalog order)
    alt_main = p["web"].get("Main image alt text") or p["name"]
    for im in p["images"][n_img:]:
        f = CAT / im["file"]
        alt = alt_main if im["pos"] == 1 else f'{p["name"]} by Drunken Glass, {im["slot"].lower()}'
        api("POST", f"/products/{pid}/images.json", {"image": {
            "attachment": base64.b64encode(f.read_bytes()).decode(), "filename": f.name,
            "alt": alt[:500], "position": im["pos"]}})
    if len(p["images"]) > n_img:
        print("   images", len(p["images"]) - n_img)
    # collections
    targets = [slug(c) for c in p["collections"]] + ["all", "frontpage"] + THEME_MAP[p["type"]] + EXTRA.get(p["name"], [])
    have = {c["collection_id"] for c in api("GET", f"/collects.json?product_id={pid}&limit=250")["collects"]}
    for h in dict.fromkeys(targets):
        cid = log["collections"][h]
        if cid not in have:
            api("POST", "/collects.json", {"collect": {"product_id": pid, "collection_id": cid}})

if "--archive-old" in ARGS:
    allp = api("GET", "/products.json?limit=250&fields=id,handle,status")["products"]
    for q in allp:
        if q["handle"] not in keep_handles and q["status"] != "archived":
            api("PUT", f"/products/{q['id']}.json", {"product": {"id": q["id"], "status": "archived"}})
            print("archived", q["handle"])
print("done")
