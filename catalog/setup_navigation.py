"""Create the theme's pages and Shopify navigation menus (idempotent).

Usage: python -I setup_navigation.py <env_file>
"""
import json, sys
from urllib import request

env = dict(l.split("=", 1) for l in open(sys.argv[1]).read().splitlines() if "=" in l and not l.startswith("#"))
URL = f"https://{env['SHOPIFY_STORE_DOMAIN'].strip()}/admin/api/2024-10/graphql.json"
TOKEN = env["SHOPIFY_ADMIN_API_ACCESS_TOKEN"].strip()


def gql(q, v=None):
    req = request.Request(URL, data=json.dumps({"query": q, "variables": v or {}}).encode(),
                          headers={"X-Shopify-Access-Token": TOKEN, "Content-Type": "application/json"})
    r = json.loads(request.urlopen(req, timeout=60).read())
    errs = r.get("errors") or [e for x in (r.get("data") or {}).values() if isinstance(x, dict) for e in x.get("userErrors", [])]
    if errs:
        raise RuntimeError(json.dumps(errs))
    return r["data"]


# ---------- pages ----------
PAGES = [("Build a Set", "build-a-set", "build-a-set"), ("Gifting", "gifting", "gifting"),
         ("Our Story", "our-story", "about"), ("Which Glass Are You?", "quiz", "quiz"),
         ("Track Order", "track-order", "track")]
existing = {p["handle"]: p["id"] for p in gql("{pages(first:100){nodes{id handle}}}")["pages"]["nodes"]}
for title, handle, tpl in PAGES:
    if handle not in existing:
        d = gql("mutation($p:PageCreateInput!){pageCreate(page:$p){page{id handle} userErrors{field message}}}",
                {"p": {"title": title, "handle": handle, "templateSuffix": tpl, "isPublished": True, "body": ""}})
        existing[handle] = d["pageCreate"]["page"]["id"]
        print("+ page", handle)
    else:
        print("= page", handle)

# ---------- resources ----------
cols = {}
cursor = None
while True:
    d = gql("query($c:String){collections(first:100,after:$c){nodes{id handle} pageInfo{hasNextPage endCursor}}}", {"c": cursor})
    cols.update({c["handle"]: c["id"] for c in d["collections"]["nodes"]})
    if not d["collections"]["pageInfo"]["hasNextPage"]:
        break
    cursor = d["collections"]["pageInfo"]["endCursor"]
policies = {p["type"]: p["id"] for p in gql("{shop{shopPolicies{id type}}}")["shop"]["shopPolicies"]}


def C(title, handle, items=None):
    return {"title": title, "type": "COLLECTION", "resourceId": cols[handle], "items": items or []}


def P(title, handle, items=None):
    return {"title": title, "type": "PAGE", "resourceId": existing[handle], "items": items or []}


MENUS = {
    "main-menu": ("Main menu", [
        C("Shop All", "all"),
        {"title": "Collections", "type": "COLLECTIONS", "url": "/collections", "items": [
            C("Glasses", "glasses"), C("Mugs", "mugs"), C("Stemware", "stemware"),
            C("Goblets", "goblets"), C("Double Wall", "double-glass"), C("Carafes", "carafes")]},
        P("Build a Set", "build-a-set"), P("Gifting", "gifting"), P("Our Story", "our-story"),
    ]),
    "shop-by-vibe": ("Shop by vibe", [
        C("Bestsellers", "bestsellers"), C("Gifts", "gifts"), C("Valentine's", "valentines"),
        C("Coffee Bar", "coffee-bar"), C("Hosting", "hosting"), C("Cute & Quirky", "cute-quirky"),
        C("Espresso & Cortado", "espresso-cortado"), C("Holiday", "holiday")]),
    "search-quick-links": ("Search quick links", [
        C("Glasses", "glasses"), C("Mugs", "mugs"), C("Stemware", "stemware"), P("Build a Set", "build-a-set")]),
    "footer": ("Footer menu", [
        C("Shop", "all", [C("All Glasses", "all"), C("Glasses", "glasses"), C("Mugs", "mugs"),
                          C("Stemware", "stemware"), C("Goblets", "goblets"), C("Carafes", "carafes"),
                          P("Build a Set", "build-a-set")]),
        {"title": "Shop by Vibe", "type": "COLLECTIONS", "url": "/collections", "items": [
            C("Bestsellers", "bestsellers"), C("Gifts", "gifts"), C("Valentine's", "valentines"),
            C("Coffee Bar", "coffee-bar"), C("Hosting", "hosting"), C("Cute & Quirky", "cute-quirky")]},
        P("About", "our-story", [P("Our Story", "our-story"), P("Which Glass Are You?", "quiz"), P("Gifting", "gifting")]),
        P("Help", "contact", [P("Track Order", "track-order"), P("Contact Us", "contact"),
                              {"title": "Search", "type": "SEARCH", "url": "/search", "items": []}]),
        {"title": "Legal", "type": "SHOP_POLICY", "resourceId": policies["PRIVACY_POLICY"], "items": [
            {"title": t.replace("_", " ").title(), "type": "SHOP_POLICY", "resourceId": pid, "items": []}
            for t, pid in policies.items()]},
    ]),
}

menus = {m["handle"]: m["id"] for m in gql("{menus(first:50){nodes{id handle}}}")["menus"]["nodes"]}
for handle, (title, items) in MENUS.items():
    if handle in menus:
        gql("mutation($id:ID!,$t:String!,$h:String!,$i:[MenuItemUpdateInput!]!){menuUpdate(id:$id,title:$t,handle:$h,items:$i){menu{id} userErrors{field message}}}",
            {"id": menus[handle], "t": title, "h": handle, "i": items})
        print("~ menu", handle)
    else:
        gql("mutation($t:String!,$h:String!,$i:[MenuItemCreateInput!]!){menuCreate(title:$t,handle:$h,items:$i){menu{id} userErrors{field message}}}",
            {"t": title, "h": handle, "i": items})
        print("+ menu", handle)
print("done")
