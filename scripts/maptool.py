import sys, json, os
from PIL import Image, ImageDraw, ImageFont

COLORS = {0: (0, 255, 255), 1: (255, 0, 255), 2: (255, 255, 0), 3: (255, 140, 0)} ## wall, door, undecided, window

def loadFont():
    for name in ("arial.ttf", "DejaVuSans.ttf"): ## first font the box has
        try: return ImageFont.truetype(name, 15)
        except OSError: continue
    return ImageFont.load_default()

def loadWalls(paths):
    walls = []
    for path in paths.split(","): ## one or more wall files
        try: ## file may be missing or malformed
            with open(path) as f: data = json.load(f)
        except (OSError, ValueError) as e:
            print("walls not loaded:", e); continue
        rows = data.get("walls", []) if isinstance(data, dict) else data ## scene info or wall list
        walls += [r if isinstance(r, dict) else {"c": r[:4], "door": r[4]} for r in rows]
    return walls

def drawGrid(d, x0, y0, w, h, s, step, font):
    for gx in range((x0 // step + 1) * step, x0 + w, step): ## vertical lines, canvas coords
        px = (gx - x0) * s
        d.line([(px, 0), (px, h * s)], fill=(255, 255, 0, 150 if gx % 100 == 0 else 70), width=1)
        d.text((px, 2), str(gx), fill=(255, 255, 0), font=font, stroke_width=2, stroke_fill=(0, 0, 0), anchor="mt")

    for gy in range((y0 // step + 1) * step, y0 + h, step): ## horizontal lines, canvas coords
        py = (gy - y0) * s
        d.line([(0, py), (w * s, py)], fill=(255, 255, 0, 150 if gy % 100 == 0 else 70), width=1)
        d.text((2, py), str(gy), fill=(255, 255, 0), font=font, stroke_width=2, stroke_fill=(0, 0, 0), anchor="lm")

def drawWalls(d, walls, x0, y0, s, font, ids):
    for i, wl in enumerate(walls): ## every wall, clipped by PIL
        c, col = [(v - o) * s for v, o in zip(wl["c"], (x0, y0, x0, y0))], COLORS[wl.get("door", 0)]
        d.line([(c[0], c[1]), (c[2], c[3])], fill=col + (255,), width=3)
        for ex, ey in ((c[0], c[1]), (c[2], c[3])): d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], outline=(255, 255, 255, 255))
        if ids: d.text(((c[0] + c[2]) / 2 + 4, (c[1] + c[3]) / 2 + 4), str(i), fill=(255, 255, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0))

def crop(src, off, x0, y0, w, h, out, s=1.0, step=100, wallsPath=None, grid=True, ids=False):
    im = Image.open(src).convert("RGB")
    box = (x0 - off[0], y0 - off[1], x0 - off[0] + w, y0 - off[1] + h)
    tile = im.crop(box).resize((int(w * s), int(h * s)), Image.LANCZOS).convert("RGBA")
    layer = Image.new("RGBA", tile.size, (0, 0, 0, 0))
    d, font = ImageDraw.Draw(layer), loadFont()

    if grid: drawGrid(d, x0, y0, w, h, s, step, font)
    if wallsPath: drawWalls(d, loadWalls(wallsPath), x0, y0, s, font, ids)

    Image.alpha_composite(tile, layer).convert("RGB").save(out, quality=92)
    print(out, tile.size)

def tileAll(src, off, outDir, tw, th, **kw):
    iw, ih = Image.open(src).size
    os.makedirs(outDir, exist_ok=True)

    for y in range(off[1], off[1] + ih, th - 50): ## rows overlap 50 px
        for x in range(off[0], off[0] + iw, tw - 50): crop(src, off, x, y, tw, th, os.path.join(outDir, "t_%d_%d.jpg" % (x, y)), **kw)

if __name__ == "__main__":
    a = [v for v in sys.argv[1:] if "=" not in v]
    kw = dict(v.split("=", 1) for v in sys.argv[1:] if "=" in v)
    off = tuple(map(int, kw.get("off", "0,0").split(",")))
    opts = dict(s=float(kw.get("s", 1)), step=int(kw.get("step", 100)), wallsPath=kw.get("walls"), grid=kw.get("grid", "1") == "1", ids=kw.get("ids", "0") == "1")

    if a[0] == "tiles": tileAll(kw["src"], off, a[1], int(a[2]), int(a[3]), **opts) ## whole map
    else: crop(kw["src"], off, *map(int, a[:4]), a[4], **opts) ## one region
