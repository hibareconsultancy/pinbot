"""Product photos -> pin image (2:3) aur animated vertical video (ffmpeg)."""
import os, random, subprocess, hashlib, glob
import requests
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

FONT = next((p for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                         "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"] if os.path.exists(p)), None)
W, H = 1080, 1920


def fetch(src, dest_dir):
    os.makedirs(dest_dir, exist_ok=True)
    if os.path.exists(src):
        return src
    path = os.path.join(dest_dir, hashlib.md5(src.encode()).hexdigest() + ".jpg")
    if not os.path.exists(path):
        r = requests.get(src, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        with open(path, "wb") as f:
            f.write(r.content)
    return path


def _font(size):
    return ImageFont.truetype(FONT, size) if FONT else ImageFont.load_default()


def _wrap(draw, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + [cur] if cur else lines


def slide(img_path, top, bottom, out, size=(W, H)):
    """Blur background + centered product + text bars."""
    sw, sh = size
    im = Image.open(img_path).convert("RGB")
    bg = ImageOps.fit(im, size).filter(ImageFilter.GaussianBlur(35))
    bg = Image.blend(bg, Image.new("RGB", size, (20, 20, 20)), 0.35)
    fg = ImageOps.contain(im, (int(sw * 0.9), int(sh * 0.62)))
    bg.paste(fg, ((sw - fg.width) // 2, (sh - fg.height) // 2))
    d = ImageDraw.Draw(bg)
    f1, f2 = _font(sw // 14), _font(sw // 11)
    y = int(sh * 0.05)
    for line in _wrap(d, top, f1, sw * 0.88):
        w = d.textlength(line, font=f1)
        d.text(((sw - w) / 2 + 2, y + 2), line, font=f1, fill=(0, 0, 0))
        d.text(((sw - w) / 2, y), line, font=f1, fill=(255, 255, 255))
        y += int(f1.size * 1.25)
    w = d.textlength(bottom, font=f2)
    bx, by = (sw - w) / 2, int(sh * 0.87)
    d.rounded_rectangle([bx - 30, by - 18, bx + w + 30, by + f2.size + 18], 28, fill=(230, 0, 35))
    d.text((bx, by), bottom, font=f2, fill=(255, 255, 255))
    bg.save(out, quality=92)
    return out


def pin_image(img_path, top, bottom, out):
    return slide(img_path, top, bottom, out, size=(1000, 1500))


def make_video(slides, out, secs=2.6, music_dir="music"):
    """slides: list of image paths (1080x1920). Zoompan + crossfade-less concat."""
    fps = 30
    n = int(secs * fps)
    inputs, filters, labels = [], [], []
    for i, s in enumerate(slides):
        inputs += ["-i", s]
        z = ("min(zoom+0.0009,1.18)" if i % 2 == 0 else "if(eq(on,1),1.18,max(zoom-0.0009,1.0))")
        filters.append(f"[{i}:v]scale=1296:2304,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                       f":d={n}:s={W}x{H}:fps={fps},format=yuv420p[v{i}]")
        labels.append(f"[v{i}]")
    filters.append("".join(labels) + f"concat=n={len(slides)}:v=1:a=0[v]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error"] + inputs
    tracks = sorted(glob.glob(os.path.join(music_dir, "*.mp3")))
    total = secs * len(slides)
    if tracks:
        cmd += ["-i", random.choice(tracks)]
        filters.append(f"[{len(slides)}:a]atrim=0:{total},afade=t=out:st={total-1}:d=1[a]")
        cmd += ["-filter_complex", ";".join(filters), "-map", "[v]", "-map", "[a]", "-c:a", "aac"]
    else:
        cmd += ["-filter_complex", ";".join(filters), "-map", "[v]"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    return out
