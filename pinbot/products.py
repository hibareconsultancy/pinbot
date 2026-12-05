import csv, random, re

def load(path="products.csv"):
    with open(path, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r.get("id")]
    # dummy/example products kabhi post na ho
    return [r for r in rows if r.get("link", "").startswith("http") and "example.com" not in r["link"]]

def tokens(s):
    return set(re.findall(r"[a-z0-9]+", s.lower()))

def choose(products, market, posted_ids, keyword):
    pool = [p for p in products if p["market"] == market and p["id"] not in posted_ids]
    if not pool:
        return None
    kw = tokens(keyword)
    scored = [(len(kw & tokens(p["title"] + " " + p["category"])), random.random(), p) for p in pool]
    scored.sort(key=lambda x: (-x[0], x[1]))
    return scored[0][2]
