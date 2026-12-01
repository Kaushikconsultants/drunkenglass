"""Build the Drunken Glass website product catalog from the launch sheet + website images.

Usage: python -I build_catalog.py <launch_sheet.xlsx> <images_root> <out_dir>
"""
import json, re, shutil, sys
from collections import OrderedDict, defaultdict
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

SHEET, IMG_ROOT, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
wb = openpyxl.load_workbook(SHEET, data_only=True)


def rows(name):
    ws = wb[name]
    it = ws.iter_rows(values_only=True)
    hdr = [str(h).strip() if h is not None else "" for h in next(it)]
    for r in it:
        if any(c is not None for c in r):
            yield dict(zip(hdr, r))


def slug(s):
    s = s.lower().replace("&", " ").replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


# ---------- product master ----------
products = OrderedDict()
for r in rows("Specs"):
    if not r.get("Product") or not r.get("Model"):
        continue
    def num(x):
        try:
            return float(re.sub(r"[^0-9.]", "", str(x)))
        except ValueError:
            return None
    # v2 sheet: factory columns "Height (INCH)", top/base/medium "daya" mm, "WEIGHT- GM".
    # The sheet's own in/oz formula columns are misaligned, so compute sizes here.
    h_in = num(r.get("Height (INCH)"))
    dias = [d for d in (num(r.get("top daya mm")), num(r.get("base daya mm")), num(r.get("medium daya mm"))) if d]
    wt = num(r.get("WEIGHT- GM"))
    products[r["Product"]] = {
        "name": r["Product"], "model": r["Model"],
        "capacity_ml": r["Capacity (ml)"], "capacity_oz": r["Capacity (US fl oz)"],
        "height_in": h_in, "height_mm": round(h_in * 25.4) if h_in else None,
        "top_mm": num(r.get("top daya mm")), "base_mm": num(r.get("base daya mm")), "mid_mm": num(r.get("medium daya mm")),
        "width_mm": max(dias) if dias else None, "width_in": round(max(dias) / 25.4, 1) if dias else None,
        "weight_g": wt, "weight_oz": round(wt / 28.3495, 1) if wt else None,
        "dishwasher": r["Dishwasher"], "microwave": r["Microwave"],
        "variants": [], "web": {}, "keywords": {}, "flags": [],
    }

for r in rows("Categories"):
    p = products.get(r.get("Product"))
    if p:
        p["type"] = r["Type"]
        p["google_category"] = r["Website + Google Shopping category"]
        p["collections"] = [c.strip() for c in (r["Website collections"] or "").split(",") if c.strip()]

for r in rows("SKUs"):
    p = products.get(r.get("Product"))
    if not p or not r.get("Set"):
        continue
    v = {"set": r["Set"], "color": r["Color"], "sku": r["SKU"], "gtin": r.get("GTIN / UPC"),
         "price": r["Price Website (USD)"], "amazon": r["Price Amazon (USD)"],
         "etsy": r["Price Etsy (USD)"], "ebay": r["Price eBay (USD)"]}
    p["variants"].append(v)

for r in rows("Listings"):
    p = products.get(r.get("Product"))
    if p and r.get("Platform") == "Website":
        txt = r["Content (copy this)"]
        if isinstance(txt, str) and p.get("height_in") and p.get("width_in"):
            size = f'about {p["height_in"]:g} in tall x {p["width_in"]:g} in wide'
            txt = re.sub(r"about \S+ in tall x \S+ in wide", size, txt)
        p["web"][r["Field"]] = txt

for r in rows("Keywords"):
    p = products.get(r.get("Product"))
    if p and r.get("Where it goes"):
        p["keywords"][r["Where it goes"]] = r["Keywords"]

slot_names = {}
for r in rows("Prompts"):
    if r.get("Platform") == "Website" and r.get("Product") == "Bubble Stack":
        slot_names[int(r["Slot"])] = r["Image"]

# ---------- image folders ----------
FOLDER_FOR = {  # sheet product -> zip folder
    "Wildlife in a Cup": "wildlife in a mug", "Rainbow Heart": "heart vibration",
    "Tricolor Tumbler": "trocolor tumbler", "Ribbed Stem Coupe": "ribbed stem",
    "Loop Tinted Ring Mug": "loop tinted mug",
}
folders = {f.name.strip().lower(): f for f in IMG_ROOT.iterdir() if f.is_dir()}

SLOT_RULES = [  # (slot, regex) evaluated in this order
    (5, r"clink|toast"),
    (7, r"hands?_lifting|hand_holding|gift_box|gift_set"),
    (4, r"triptych|drink_swap|three_drinks|three_glasses_with|with_drinks|debating|with_beverages|of_fall_drinks|various_d"),
    (3, r"match|mix|split"),
    (2, r"chart|infographic|pick_your_pack|pyramid|in_sets|packs|hexagon|six_"),
    (6, r"tablescape|party|snacks|laid_out|on_table|spread"),
    (1, r".*"),
]


HERO = r"product|hero_banner|still_life|on_display|display_set|glasses_display|set_photogr|glasses_set_|_set_c|hanging"
NOT_HERO = r"clink|toast|hands?_|triptych|infographic|chart|match|mix|party|tablescape|hexagon|six_|swap"


def classify(name):
    n = name.lower()
    if n.startswith("screenshot"):
        return 8
    if re.search(HERO, n) and not re.search(NOT_HERO, n):
        return 1
    for slot, rx in SLOT_RULES:
        if re.search(rx, n):
            return slot


TYPE_LABEL = {"H": "Hero", "P": "Pick your pack", "M": "Mix or match", "T": "Drink swap triptych",
              "C": "The cheers", "S": "Hosting tablescape", "G": "Gift set of 2", "X": "Set of 6 colors",
              "R": "Real photo", "D": "Detail photo", "L": "Lifestyle photo"}
# Order checked by eye on contact sheets (2026-12-01). Number = auto position, letter = image type.
MANUAL = {
    "Bubble Stack": "3H 2P 1M 4T 5C 6S 7G", "Pebble Rain": "2H 1P 3M 4T 5C 6S 7G",
    "Loop Mug": "1H 2P 6M 4T 5C 3S 7G", "Pond Pals": "1H 7P 6M 4T 5C 2S 3G",
    "Sundown Goblet": "3H 2P 1M 4T 5C 6S 7G", "Cherry Winter": "1H 2P 4T 5C 6S 7G 3X",
    "Winter Heart": "1H 2P 4T 5C 6S 7G 3X", "Spike Tunnel": "1H 2P 3M 4T 5C 6S 7G",
    "Happy Faces": "3H 6P 1M 4T 5C 2S 7G", "Spring Flower": "4H 2P 3M 1T 5C 6S 7G",
    "Wildlife in a Cup": "2H 1P 3M 4T 5C 6S 7G", "Love Handles": "3H 1P 2M 4T 5C 6S 7G",
    "Exclusively Yours": "6H 2P 3M 4T 5C 1S 7G", "Letter Mug": "4H 2P 3M 1T 5C 6S 7G 8R 9R",
    "Valentine Forever": "3H 4P 1T 5C 6S 7G 2X", "Fall Vibes": "1H 2P 3M 4T 5C 6S 7G",
    "Loop Ring Mug": "3H 1P 2M 4T 5C 6S 7G", "Goblet Glass": "1H 3P 4T 5C 6S 7G 2X",
    "Tinted Mug": "6H 1P 3M 4T 5C 2S 7G", "Sunlight Waves": "3H 1P 4T 5C 6S 7G 2X 8R 9R",
    "Tricolor Tumbler": "6H 1P 4T 5C 3S 7G 2X 8R", "Tinted Double Glass": "4H 1P 2M 3T 5C 6S 7G 8R",
    "Champagne Flute": "1H 2P 3M 4T 5C 6S 7G 8R", "Narrow Up": "2H 3P 1M 4T 5C 6S 7G 8R",
    "Fluted Glass Bottle": "1H 6P 3M 2T 5C 4S 7G 8R", "Pop Fun": "1H 2P 3M 4T 5C 6S 7G 8R",
    "Chilli": "1H 2P 3M 4T 5C 6S 7G 8R", "Red Bows": "1H 3P 4T 5C 6S 7G 2X 8R",
    "Rainbow Heart": "1H 8R 3L 4L 5C 6L 7G 2D", "Tea & Coffee": "4H 2P 3T 5C 1S 6G 7R",
    "Double Glass Tumbler": "1H 3P 4T 5C 6S 7G 2X 8R", "Ribbed Stem Coupe": "1H 2P 3M 4T 5C 6S 7G 8R",
    "Loop Tinted Ring Mug": "1H 3P 2M 4T 5C 6S 7G 8R", "Mango Stories": "1H 3P 4T 5C 6S 7G 2X",
    "Color Fun": "1H 3P 4M 2T 5C 6S 7G",
}
IMAGE_NOTES = {"Tricolor Tumbler": "hero graphic has wrong sticker text 'sunlight waves'",
               "Rainbow Heart": "no branded graphics (plain photos only)"}
img_rows, used_folders = [], set()
for p in products.values():
    key = FOLDER_FOR.get(p["name"], p["name"]).lower()
    folder = folders.get(key)
    p["handle"] = p["web"].get("URL handle") or slug(p["name"])
    p["images"] = []
    if not folder:
        p["flags"].append("NO IMAGE FOLDER")
        continue
    used_folders.add(key)
    webdir = next((d for d in folder.iterdir() if d.is_dir() and d.name.lower().startswith("web")), None)
    files = sorted(f for f in webdir.rglob("*") if f.is_file() and not f.name.startswith("."))
    buckets = defaultdict(list)
    for f in files:
        buckets[classify(f.name)].append(f)
    ordered, leftovers = [], []
    for s in range(1, 8):  # one per slot, extras go to leftovers
        if buckets[s]:
            ordered.append((s, buckets[s][0])); leftovers += buckets[s][1:]
    # fill empty slots with leftovers so every image is used
    for s in range(1, 8):
        if leftovers and s not in [o[0] for o in ordered]:
            ordered.append((s, leftovers.pop(0)))
    ordered.sort(key=lambda t: t[0])
    ordered += [(9, f) for f in leftovers] + [(8, f) for f in buckets[8]]
    if p["name"] in MANUAL:  # visually verified order: "<auto pos><type>" ...
        auto = ordered
        ordered = [(t, auto[int(code[:-1]) - 1][1]) for code in MANUAL[p["name"]].split() for t in [code[-1]]]
        assert len(ordered) == len(auto) and len({f for _, f in ordered}) == len(auto), p["name"]
    dest = OUT / "images" / p["handle"]
    dest.mkdir(parents=True, exist_ok=True)
    for pos, (s, f) in enumerate(ordered, 1):
        label = TYPE_LABEL[s] if isinstance(s, str) else slot_names.get(s, "Real photo (screenshot)" if s == 8 else "Extra")
        new = f"{pos:02d}-{slug(label)}{f.suffix.lower()}"
        shutil.copy2(f, dest / new)
        p["images"].append({"pos": pos, "slot": label, "src": f.name, "file": f"images/{p['handle']}/{new}"})
        img_rows.append([p["name"], p["handle"], pos, label, f.name, f"images/{p['handle']}/{new}"])
    if len(files) < 7:
        p["flags"].append(f"only {len(files)} website images")
    if p["name"] in IMAGE_NOTES:
        p["flags"].append(IMAGE_NOTES[p["name"]])

# ---------- data checks ----------
models = defaultdict(list)
for p in products.values():
    models[p["model"]].append(p["name"])
    p["colors"] = list(OrderedDict.fromkeys(v["color"] for v in p["variants"]))
    p["sets"] = list(OrderedDict.fromkeys(v["set"] for v in p["variants"]))
    if any("[" in str(v["color"]) for v in p["variants"]):
        p["flags"].append("colors not named yet ([color] placeholder)")
    if not p.get("height_in") or not p.get("width_mm"):
        p["flags"].append("size/weight missing")
    if not any(v["gtin"] for v in p["variants"]):
        p["flags"].append("no GTIN/UPC")
for m, names in models.items():
    if len(names) > 1:
        for n in names:
            products[n]["flags"].append(f"model {m} shared with {', '.join(x for x in names if x != n)}")
unmatched = sorted(set(folders) - used_folders)

# collections
coll = OrderedDict()
for p in products.values():
    for c in p.get("collections", []):
        coll.setdefault(c, []).append(p["name"])

# ---------- write xlsx ----------
H = Font(bold=True, color="FFFFFF"); FILL = PatternFill("solid", fgColor="2765FA")
WRAP = Alignment(wrap_text=True, vertical="top")
out = openpyxl.Workbook()


def sheet(title, header, data, widths):
    ws = out.create_sheet(title)
    ws.append(header)
    for c in ws[1]:
        c.font, c.fill = H, FILL
    for r in data:
        ws.append(r)
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = WRAP
    ws.freeze_panes = "B2"
    return ws


def price(p, s):
    vs = [v["price"] for v in p["variants"] if v["set"] == s]
    return vs[0] if vs else None


sheet("Products",
      ["#", "Product", "Website name (H1)", "URL handle", "Model", "Type", "Capacity", "Collections",
       "Set of 2 $", "Set of 4 $", "Set of 6 $", "Colors", "Variants", "Images", "Hero image",
       "SEO title", "Meta description", "Primary keyword", "Google category", "Flags / to fix"],
      [[i, p["name"], p["web"].get("Product name (H1)"), p["handle"], p["model"], p.get("type"),
        f'{p["capacity_oz"]} fl oz ({p["capacity_ml"]} ml)', ", ".join(p.get("collections", [])),
        price(p, "Set of 2"), price(p, "Set of 4"), price(p, "Set of 6"), ", ".join(map(str, p["colors"])),
        len(p["variants"]), len(p["images"]), p["images"][0]["file"] if p["images"] else "",
        p["web"].get("SEO title"), p["web"].get("Meta description"), p["keywords"].get("Primary keyword"),
        p.get("google_category"), "; ".join(p["flags"])] for i, p in enumerate(products.values(), 1)],
      [4, 20, 22, 26, 10, 8, 18, 34, 9, 9, 9, 30, 8, 7, 40, 36, 50, 24, 40, 50])
del out["Sheet"]
sheet("Variants", ["Product", "Handle", "Set", "Color", "SKU", "Website $", "Amazon $", "Etsy $", "eBay $", "GTIN"],
      [[p["name"], p["handle"], v["set"], v["color"], v["sku"], v["price"], v["amazon"], v["etsy"], v["ebay"], v["gtin"]]
       for p in products.values() for v in p["variants"]], [20, 24, 10, 24, 18, 10, 10, 10, 10, 14])
sheet("Collections", ["Collection", "Handle", "# Products", "Products"],
      [[c.title().replace("'S", "'s").replace("& ", "& "), slug(c), len(ps), ", ".join(ps)] for c, ps in coll.items()],
      [24, 22, 10, 100])
sheet("Images", ["Product", "Handle", "Position", "Slot", "Original file (zip)", "Catalog file"], img_rows,
      [20, 24, 8, 22, 55, 55])
sheet("Descriptions", ["Product", "Website description", "Main image alt text", "Secondary keywords"],
      [[p["name"], p["web"].get("Product description"), p["web"].get("Main image alt text"),
        p["keywords"].get("Secondary keywords")] for p in products.values()], [20, 90, 50, 60])
out.save(OUT / "DRUNKEN_GLASS_WEBSITE_CATALOG.xlsx")

json.dump({"products": list(products.values()), "collections": coll, "unmatched_folders": unmatched},
          open(OUT / "catalog.json", "w", encoding="utf-8"), indent=1, default=str, ensure_ascii=False)
print("products", len(products), "variants", sum(len(p["variants"]) for p in products.values()),
      "images", len(img_rows), "collections", len(coll), "unmatched", unmatched)
