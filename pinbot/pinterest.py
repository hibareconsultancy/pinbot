import os, time, base64
import requests

BASE = os.environ.get("PINTEREST_API_BASE", "https://api.pinterest.com/v5")


class Pinterest:
    def __init__(self, token):
        self.h = {"Authorization": f"Bearer {token}"}
        self._boards = None

    def _req(self, method, path, **kw):
        r = requests.request(method, BASE + path, headers={**self.h, **kw.pop("headers", {})}, timeout=60, **kw)
        if r.status_code >= 400:
            raise RuntimeError(f"Pinterest {method} {path} -> {r.status_code}: {r.text[:300]}")
        return r.json() if r.text else {}

    def board_id(self, name):
        if self._boards is None:
            self._boards, bm = {}, None
            while True:
                d = self._req("GET", "/boards", params={"page_size": 100, **({"bookmark": bm} if bm else {})})
                for b in d.get("items", []):
                    self._boards[b["name"]] = b["id"]
                bm = d.get("bookmark")
                if not bm:
                    break
        if name not in self._boards:
            b = self._req("POST", "/boards", json={"name": name, "privacy": "PUBLIC"})
            self._boards[name] = b["id"]
        return self._boards[name]

    def pin_image(self, board_id, meta, link, image_path):
        with open(image_path, "rb") as f:
            data = base64.b64encode(f.read()).decode()
        body = {"board_id": board_id, "title": meta["title"], "description": meta["description"],
                "alt_text": meta["alt_text"], "link": link,
                "media_source": {"source_type": "image_base64", "content_type": "image/jpeg", "data": data}}
        return self._req("POST", "/pins", json=body)

    def upload_video(self, path):
        m = self._req("POST", "/media", json={"media_type": "video"})
        up = requests.post(m["upload_url"], data=m["upload_parameters"],
                           files={"file": open(path, "rb")}, timeout=300)
        if up.status_code >= 400:
            raise RuntimeError(f"video upload failed {up.status_code}: {up.text[:200]}")
        for _ in range(60):
            s = self._req("GET", f"/media/{m['media_id']}")
            if s.get("status") == "succeeded":
                return m["media_id"]
            if s.get("status") == "failed":
                raise RuntimeError("video processing failed")
            time.sleep(5)
        raise RuntimeError("video processing timeout")

    def pin_video(self, board_id, meta, link, video_path, cover_path):
        media_id = self.upload_video(video_path)
        with open(cover_path, "rb") as f:
            cover = base64.b64encode(f.read()).decode()
        body = {"board_id": board_id, "title": meta["title"], "description": meta["description"],
                "alt_text": meta["alt_text"], "link": link,
                "media_source": {"source_type": "video_id", "media_id": media_id,
                                "cover_image_content_type": "image/jpeg", "cover_image_data": cover}}
        return self._req("POST", "/pins", json=body)
