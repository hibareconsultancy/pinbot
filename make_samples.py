"""Test ke liye dummy product photos + products.csv banata hai."""
import csv, random
from PIL import Image, ImageDraw
cats = {"fashion": "Floral Maxi Dress", "beauty": "Vitamin C Face Serum", "jewellery": "Gold Plated Earrings",
        "bags": "Leather Tote Handbag", "footwear": "Block Heel Sandals", "homedecor": "Scented Soy Candle Set"}
rows = []
n = 0
for market in ("IN", "US"):
    for cat, name in cats.items():
        n += 1
        paths = []
        for k in range(3):
            im = Image.new("RGB", (900, 1100), tuple(random.randint(80, 230) for _ in range(3)))
            ImageDraw.Draw(im).ellipse([150, 250, 750, 850], fill=tuple(random.randint(0, 255) for _ in range(3)))
            p = f"samples/p{n}_{k}.jpg"; im.save(p); paths.append(p)
        rows.append([f"P{n:03d}", f"{name} for Women", cat, market, f"https://example.com/p{n}",
                     "799" if market == "IN" else "24", "|".join(paths)])
with open("products.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["id", "title", "category", "market", "link", "price", "images"]); w.writerows(rows)
