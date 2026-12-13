import sys, json

CODES = {"W": 0, "D": 1, "B": 2, "N": 3} ## wall, door, undecided, window
MACRO = """// DungeonWaller wall macro, run once as a script macro
const data = JSON.parse('__PAYLOAD__');
const scene = await fromUuid("__UUID__");
const batch = Date.now();

if (!scene) return ui.notifications.error("DungeonWaller: scene not found");
if (scene.walls.size !== __EXPECT__) return ui.notifications.error(`DungeonWaller: expected __EXPECT__ walls, found ${scene.walls.size}. Nothing written.`);

const P = CONST.WALL_SENSE_TYPES.PROXIMITY, d = scene.grid.distance; // window preset values
const kinds = [{}, {door: 1, ds: 0}, {}, {sight: P, light: P, threshold: {sight: 2 * d, light: 2 * d, attenuation: true}}];
const docs = data.map(w => ({c: w.slice(0, 4), flags: {dungeonwaller: {batch}}, ...kinds[w[4]]}));

const made = await scene.createEmbeddedDocuments("Wall", docs);
ui.notifications.info(`DungeonWaller: ${made.length} walls created`);
"""

def cutLine(parts):
    x1, y1, x2, y2 = map(int, parts[0].split()[1:5])
    ax = 0 if y1 == y2 else 1 ## axis that varies
    cuts = sorted((int(a), int(b), t) for t, a, b in (c.split() for c in parts[1:]))
    pt = lambda v: (v, y1) if ax == 0 else (x1, v)
    out, pos, end = [], (x1, y1)[ax], (x2, y2)[ax]

    for a, b, t in cuts: ## emit wall up to cut, then cut
        if a > pos: out.append((pt(pos) + pt(a), "W"))
        out.append((pt(a) + pt(b), t)); pos = b

    if end > pos: out.append((pt(pos) + pt(end), "W"))
    return out

def parse(path):
    segs = []
    for raw in open(path):
        line = raw.split("##")[0].strip()
        if not line: continue
        parts, kind = [p.strip() for p in line.split("|")], line.split()[0]
        if kind == "L": segs += cutLine(parts)
        else: segs.append((tuple(map(int, line.split()[1:5])), kind[0]))
    return [{"c": list(c), "door": CODES[t]} for c, t in segs]

def writeMacro(walls, kw):
    payload = json.dumps([w["c"] + [w["door"]] for w in walls], separators=(",", ":"))
    text = MACRO.replace("__PAYLOAD__", payload).replace("__UUID__", kw["uuid"]).replace("__EXPECT__", str(int(kw["expect"])))
    with open(kw["macro"], "w") as f: f.write(text)
    print("macro written:", kw["macro"])

if __name__ == "__main__":
    a = [v for v in sys.argv[1:] if "=" not in v]
    kw = dict(v.split("=", 1) for v in sys.argv[1:] if "=" in v)
    walls = parse(a[0])
    count = lambda code: sum(w["door"] == code for w in walls)

    json.dump(walls, open(a[1], "w"))
    print(len(walls), "segments,", count(1), "doors,", count(3), "windows,", count(2), "undecided")

    if "macro" in kw and count(2): print("macro not written: undecided segments remain") ## settle them first
    elif "macro" in kw: writeMacro(walls, kw)
