> This skill is a tool to save Game Masters time, we are full-time story tellers and part time cartographers. Every moment spent walling a map is a moment lost crafting amazing worlds and endless adventures. Let a machine do the lifting, while we do the difficult part. Creating.

# DungeonWaller

You hand it the map image and the scene UUID. It hands you back one macro. Run it, and the scene has walls and doors.

## What is DungeonWaller?

A skill for Claude and ChatGPT that walls [Foundry VTT](https://foundryvtt.com) maps rapidly, and repairs the walls a scene already has. It lays a grid over the map, traces every wall, door and window, then draws its own work over your image and checks it before you ever see a macro. If it can't tell a door from a window? It asks. Once.

It never touches your world. You run the macros, so the last word stays with the GM.

## What you need

- Claude or ChatGPT with skills and code execution. It runs two small Python scripts that need [Pillow](https://pypi.org/project/pillow/).
- Foundry VTT and a GM login. Built on version 12.
- The original map image, full size. Not a screenshot.

## Install

**Claude Code**, for every project:

```bash
git clone https://github.com/DatJavaClass/DungeonWaller.git ~/.claude/skills/DungeonWaller
```

On Windows that path is `%USERPROFILE%\.claude\skills\DungeonWaller`.

**ChatGPT:** download this repo as a zip and upload it as a skill. In Codex, clone it into `~/.agents/skills/DungeonWaller`.

> The folder must hold `SKILL.md` directly, with `scripts` and `macros` beside it.

## Use

### Walling a map

```
DungeonWaller <image> <scene UUID> [door and window examples]
```

1. Give it the image and the scene UUID. Examples are optional but they help: "there is a door at X1373 Y3229, just wide enough for a medium creature."
2. It asks you to run [`macros/sceneInfo.js`](./macros/sceneInfo.js) as a script macro on that scene and paste back what it copies.
3. It traces the map and checks its work against your image. Unsure features come back to you as one question.
4. It hands you a wall macro. Run it once. It refuses to run twice.
5. Don't like the result? [`macros/undoWalls.js`](./macros/undoWalls.js) removes the last batch and nothing else.

### Repairing walls

```
DungeonWaller Repair <description of the area to be repaired>
```

"DungeonWaller Repair the foyer on the south side was missed." It reads the walls you have, traces only the part you described, and hands you a patch macro. A repair only adds walls. Yours are never edited or deleted.

If the scene has no walls, it says "No Walls detected, unable to repair" and stops. A scene with only border walls counts as no walls.

See [`SKILL.md`](./SKILL.md) for the full method.

## Tested

Tested with Fable 5.2 and Sol 6.2. Astra had a conniption fit with it.

Windows are the newest part and the least tested.

## License

[MIT](./LICENSE) © DatJavaClass (Victor S.)
