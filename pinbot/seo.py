"""Template based SEO text (free, koi API credit nahi). Har baar variation."""
import random, re

CUR = {"IN": "₹", "US": "$"}

TITLE_PAT = [
    "{kw} | {name}",
    "{name} – Trending {kw} Idea",
    "Best {kw} for Women: {name}",
    "{kw}: {name} You'll Love",
    "{name} | Top {kw} {year}",
]
BENEFIT = {
    "fashion": ["stylish everyday outfit idea", "easy to style for any occasion", "comfortable and trendy"],
    "beauty": ["glowing skin routine essential", "beauty must have", "perfect for your daily routine"],
    "jewellery": ["elegant gift idea for her", "adds a statement to any outfit", "lightweight and stylish"],
    "bags": ["spacious and stylish everyday bag", "perfect for work, college and travel", "trendy bag for women"],
    "footwear": ["comfortable and chic footwear", "pairs with every outfit", "walk in style"],
    "homedecor": ["cozy home decor inspiration", "makes your room look aesthetic", "easy living room and bedroom upgrade"],
}
CTA = ["Tap to shop now", "Save this pin for later", "Click to see the price and details", "Shop the look today"]
YEAR = "2026"


def short(name, n=48):
    name = re.sub(r"\s+", " ", name).strip()
    return name if len(name) <= n else name[: n - 1].rsplit(" ", 1)[0] + "…"


def build(product, keyword, market, disclosure=True):
    cat = product["category"]
    kw = keyword.title()
    name = short(product["title"])
    title = random.choice(TITLE_PAT).format(kw=kw, name=name, year=YEAR)[:100]
    price = ""
    if product.get("price"):
        price = f" Starting at {CUR.get(market, '')}{product['price']}."
    benefit = random.choice(BENEFIT.get(cat, ["trending pick"]))
    tags = ["#" + t for t in dict.fromkeys(
        [re.sub(r"[^a-z0-9]", "", keyword.lower()), re.sub(r"[^a-z0-9]", "", cat), "womensfashion" if cat in ("fashion", "bags", "footwear", "jewellery") else "trending", "shoppingideas"]) if t]
    desc = (f"{kw} – {product['title']}. {benefit.capitalize()}.{price} "
            f"Looking for the best {keyword} {YEAR}? Discover trending {cat} picks for women. "
            f"{random.choice(CTA)}! ")
    if disclosure:
        desc += "(Affiliate link) "
    desc += " ".join(tags[:4])
    alt = f"{product['title']} - {keyword} for women"[:500]
    return {"title": title, "description": desc[:800], "alt_text": alt, "hashtags": tags[:4]}


def video_caption(product, keyword, market):
    cur = CUR.get(market, "")
    top = f"TRENDING {keyword.upper()}"[:34]
    bottom = f"Under {cur}{product['price']}" if product.get("price") else "Shop now"
    return top, bottom
