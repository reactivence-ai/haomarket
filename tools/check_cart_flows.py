import http.cookiejar
import json
import re
import sqlite3
import sys
import urllib.parse
import urllib.request
from pathlib import Path

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8095"
db = sqlite3.connect(Path(__file__).resolve().parent.parent / "haomarket.db")
db.row_factory = sqlite3.Row
products = db.execute("SELECT id,slug,name FROM catalog_products WHERE active=1 ORDER BY id").fetchall()
failures = []
for product in products:
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    path = f"/mahsulot/{product['slug']}-{product['id']}"
    try:
        page = opener.open(BASE + path, timeout=5).read().decode("utf-8")
        csrf = re.search(r'name="_token" value="([^"]+)"', page)
        action = re.search(r'<form action="([^"]+)"[^>]*data-cart-add-form', page)
        picker = re.search(r'<select name="variant_id".*?</select>', page, re.S)
        variant = re.search(r'<option value="(\d+)"(?![^>]*disabled)', picker.group(0)) if picker else None
        if not csrf or not action or not variant:
            raise RuntimeError("cart form or CSRF missing")
        fields = {"_token": csrf.group(1), "quantity": "1"}
        if variant:
            fields["variant_id"] = variant.group(1)
        request = urllib.request.Request(BASE + action.group(1), urllib.parse.urlencode(fields).encode(), headers={"Accept":"application/json"})
        payload = json.loads(opener.open(request, timeout=5).read().decode("utf-8"))
        if payload.get("cart_count") != 1:
            raise RuntimeError(f"unexpected response {payload}")
    except Exception as exc:
        failures.append((product["id"], product["name"], str(exc)))

print(f"Tested: {len(products)}; Passed: {len(products)-len(failures)}; Failed: {len(failures)}")
for failure in failures:
    print("FAIL", *failure, sep=" | ")
raise SystemExit(1 if failures else 0)
