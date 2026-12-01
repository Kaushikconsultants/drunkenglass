"""Upload theme files to the live theme via Asset API. Usage: python -I upload_assets.py <env> <theme_id> <file>..."""
import json, sys
from urllib import request, error
env = dict(l.split("=", 1) for l in open(sys.argv[1]).read().splitlines() if "=" in l and not l.startswith("#"))
base = f"https://{env['SHOPIFY_STORE_DOMAIN'].strip()}/admin/api/2024-10/themes/{sys.argv[2]}/assets.json"
for f in sys.argv[3:]:
    body = json.dumps({"asset": {"key": f.replace("\\", "/"), "value": open(f, encoding="utf-8").read()}}).encode()
    req = request.Request(base, data=body, method="PUT", headers={"X-Shopify-Access-Token": env["SHOPIFY_ADMIN_API_ACCESS_TOKEN"].strip(), "Content-Type": "application/json"})
    try:
        request.urlopen(req); print("OK ", f)
    except error.HTTPError as e:
        print("ERR", f, e.code, e.read().decode()[:400])
