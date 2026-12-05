import argparse, json, os, random, sys, time, datetime as dt
import yaml
from . import trends, products as prod, seo, media
from .pinterest import Pinterest

STATE = "state.json"


def now():
    return dt.datetime.now(dt.timezone.utc)


def load_state():
    return json.load(open(STATE)) if os.path.exists(STATE) else {}


def save_state(s):
    json.dump(s, open(STATE, "w"), indent=1)


def due(acc, st, cfg):
    a = st.setdefault("acc", {}).setdefault(acc["name"], {"posted": [], "last": None, "day": "", "count": 0})
    today = now().strftime("%Y-%m-%d")
    if a["day"] != today:
        a["day"], a["count"] = today, 0
    if a["count"] >= cfg["max_pins_per_day"]:
        return None
    if a["last"]:
        gap = (now() - dt.datetime.fromisoformat(a["last"])).total_seconds() / 60
        if gap < cfg["interval_minutes"] - 2:   # 2 min tolerance (GitHub cron delay)
            return None
    return a


def make_post(acc, a, cfg, st, items, force_kind=None):
    cat = random.choice(list(cfg["categories"]))
    kw = trends.pick(st, cat, cfg, acc["market"])
    cands = [p for p in items if p["category"] == cat] or items
    p = prod.choose(cands, acc["market"], set(a["posted"]), kw)
    if not p:
        a["posted"] = []    # sab products ho gaye -> list reset
        p = prod.choose(cands, acc["market"], set(), kw)
    if not p:
        print(f"[{acc['name']}] no products for market {acc['market']}"); return None
    meta = seo.build(p, kw, acc["market"], cfg["disclosure"])
    top, bottom = seo.video_caption(p, kw, acc["market"])
    imgs = [media.fetch(s.strip(), "cache") for s in p["images"].split("|") if s.strip()][:5]
    kind = force_kind or ("video" if random.random() < cfg["video_ratio"] else "image")
    os.makedirs("out", exist_ok=True)
    base = f"out/{acc['name']}_{p['id']}"
    if kind == "video":
        slides = [media.slide(im, top, bottom, f"{base}_s{i}.jpg") for i, im in enumerate(imgs)]
        if len(slides) < 3:
            slides = (slides * 3)[:3]
        media.make_video(slides, base + ".mp4")
        return dict(kind="video", product=p, kw=kw, cat=cat, meta=meta, video=base + ".mp4", cover=slides[0])
    pic = media.pin_image(imgs[0], top, bottom, base + ".jpg")
    return dict(kind="image", product=p, kw=kw, cat=cat, meta=meta, image=pic)


def publish(acc, post, cfg):
    api = Pinterest(os.environ[acc["token_env"]])
    board = api.board_id(cfg["categories"][post["cat"]]["board"])
    link = post["product"]["link"]
    if post["kind"] == "video":
        return api.pin_video(board, post["meta"], link, post["video"], post["cover"])
    return api.pin_image(board, post["meta"], link, post["image"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="Pinterest pe post nahi, sirf out/ me banata hai")
    ap.add_argument("--force", action="store_true", help="interval ignore karo")
    ap.add_argument("--kind", choices=["image", "video"])
    ap.add_argument("--only", help="sirf is account name ke liye")
    args = ap.parse_args()
    cfg = yaml.safe_load(open("config.yaml"))
    items = prod.load()
    st = load_state()
    first = True
    for acc in cfg["accounts"]:
        if args.only and acc["name"] != args.only:
            continue
        a = due(acc, st, cfg)
        if a is None and not args.force:
            continue
        a = a or st["acc"][acc["name"]]
        if not args.dry_run and not os.environ.get(acc["token_env"]):
            print(f"[{acc['name']}] token missing ({acc['token_env']}), skip"); continue
        if not first and not args.dry_run:
            time.sleep(random.randint(20, 60))   # accounts ek saath post na ho
        first = False
        try:
            post = make_post(acc, a, cfg, st, items, args.kind)
            if not post:
                continue
            print(f"[{acc['name']}] {post['kind']} | {post['kw']} | {post['meta']['title']}")
            if args.dry_run:
                print(json.dumps(post["meta"], ensure_ascii=False, indent=1))
                continue
            res = publish(acc, post, cfg)
            a["posted"].append(post["product"]["id"])
            a["last"], a["count"] = now().isoformat(), a["count"] + 1
            print(f"[{acc['name']}] posted pin {res.get('id')}")
        except Exception as e:
            print(f"[{acc['name']}] ERROR: {e}", file=sys.stderr)
        finally:
            save_state(st)
    save_state(st)


if __name__ == "__main__":
    main()
