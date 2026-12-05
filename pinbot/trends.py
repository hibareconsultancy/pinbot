"""Google Trends se trending keyword nikalta hai (free). Fail ho to seed keywords."""
import random, time

GEO = {"IN": "IN", "US": "US"}


def rising_keywords(seeds, market):
    try:
        from pytrends.request import TrendReq
        py = TrendReq(hl="en-US", tz=330, timeout=(5, 15))
        out = []
        for seed in seeds[:3]:
            py.build_payload([seed], timeframe="now 7-d", geo=GEO.get(market, ""))
            rq = py.related_queries().get(seed, {})
            for kind in ("rising", "top"):
                df = rq.get(kind)
                if df is not None and len(df):
                    out += [str(q).lower() for q in df["query"].head(8)]
            time.sleep(1.5)
        return list(dict.fromkeys(out))
    except Exception as e:  # network/429 etc.
        print(f"[trends] fallback to seeds ({e.__class__.__name__})")
        return []


def get_keywords(state, category, cfg, market):
    key = f"{market}:{category}"
    cache = state.setdefault("trends", {})
    hit = cache.get(key)
    ttl = cfg.get("trend_cache_hours", 6) * 3600
    if hit and time.time() - hit["t"] < ttl and hit["kw"]:
        return hit["kw"]
    seeds = cfg["categories"][category]["seeds"]
    kw = rising_keywords(seeds, market) or list(seeds)
    cache[key] = {"t": time.time(), "kw": kw}
    return kw


def pick(state, category, cfg, market):
    return random.choice(get_keywords(state, category, cfg, market)[:10])
