---
name: DungeonWaller
description: >-
  Wall a Foundry VTT scene from its map image: trace walls, doors and windows
  on gridded crops of the original image, check the result drawn over the
  image, then hand the GM one macro that creates everything. Takes the original
  map image and the scene UUID, plus optional door and window examples.
  Second form, "DungeonWaller Repair" plus a description of the area, patches
  a scene that is already walled. Use when the user says "DungeonWaller",
  "wall this map", "wall this scene", or asks to add or repair walls and doors
  on a Foundry scene.
---

# DungeonWaller

Walls a Foundry VTT scene from the map image. The whole method rests on one
rule: no macro is handed over until the wall list has been drawn over the
image and every part of it has been looked at.

You never touch the world yourself. The GM runs three small macros: one that
copies the scene's facts to the clipboard, one that creates the walls, and one
that removes the last batch if they do not like it.

## 1. Inputs

Two ways to call it, same skill:

    DungeonWaller <image> <scene UUID> [door and window examples]
    DungeonWaller Repair <description of the area to be repaired>

The first walls a scene from nothing (sections 2 to 6). The second, when the
first word after the name is Repair, fixes part of a scene that already has
walls (section 7). Everything after Repair is the GM's description of the area.

| Input | Required | Notes |
|---|---|---|
| Original map image | yes | The full resolution file, not a screenshot |
| Scene UUID | yes | `Scene.xxxxxxxx`, from the scene's sheet header |
| Door examples | no | Coordinates of known doors, with size if given |
| Window examples | no | Same, for windows |

If the image or the UUID is missing, ask for it. If no examples are given,
carry on and raise unclear features as one question (section 5).

Repair takes only the description. The image and the UUID come from the
conversation when an earlier run already named them; if either is not known,
ask for it. Door and window rulings given earlier for the same scene still
hold.

Example coordinates are usually read off a token placed on the door, which
makes them the token's top left corner. Add half a grid square to each axis
to get the centre of the door. If unsure, ask how the GM read them.

## 2. Get the scene's facts

You need Python with Pillow. `scripts/` and `macros/` below mean the folders
in this skill's base directory; call the scripts by their full path.

Ask the GM to open the scene, run `macros/sceneInfo.js` as a script macro,
and paste what it copied. Give them the file's contents if they cannot reach
it. Save the paste as `scene.json`. It holds the UUID, the size, the grid, the
padding offset (`sceneX`, `sceneY`), the background offset, and every existing
wall as `[x1, y1, x2, y2, code]`.

Check three things before tracing:

- The UUID matches the one you were given. If not, stop and say so.
- The image size matches `width` and `height`, and the background offset is 0.
  Then:

      canvas coordinate = image pixel + (sceneX, sceneY)

  That padding offset is the usual reason hand placed walls land "off and to
  the left". If the sizes do not match, work out the scale as well and say so
  before tracing.
- The existing walls. They belong to the GM: never plan to edit or delete
  them. Border walls tell you what is inside and what is outside.

## 3. Trace

All coordinates are canvas coordinates from here on. The offset is passed to
the tool once and never done by hand.

Reference tiles of the whole map, with a labelled grid:

    python scripts/maptool.py tiles <outDir> 800 580 src=<image> off=<sceneX>,<sceneY> s=2 step=50

One region, closer:

    python scripts/maptool.py <x0> <y0> <w> <h> <out.jpg> src=<image> off=<sceneX>,<sceneY> s=3 step=50

Look at every tile. Write the walls into `walls.txt`:

    ## comment
    L x1 y1 x2 y2 | D a b | N a b | B a b
    W x1 y1 x2 y2
    DD x1 y1 x2 y2
    NN x1 y1 x2 y2
    BB x1 y1 x2 y2

- `L` is an axis aligned line. Each cut gives a start and end along the axis
  that varies: `D` door, `N` window, `B` undecided.
- `W`, `DD`, `NN`, `BB` are single segments of any angle: wall, door, window,
  undecided.

Rules that hold up:

- Walls go on the centreline of the wall band, not on its edge.
- A wall that looks continuous is one `L` with cuts, so doors share exact end
  points with the wall beside them.
- Curves are short straight segments that stay on the band.
- A double door is two door segments that meet at the latch.
- Match doors and windows to the GM's examples by look and by width. Mats,
  hinge tabs, flanges and latches mark doors.
- Anything that could be a door, a window or plain wall and matches no example
  is `B`. Do not guess. It is settled in section 5.
- A floor inside a border is a room. A plank floor ringed by logs or beams is
  a foyer or porch, not open ground: wall it. Leave an area unwalled only when
  it is plainly outdoors (garden beds, paths), and list it in the report.
- Do not trust pixel colour sampling to find doors. Lighting varies too much.
- If a label is hard to read, render the region again closer. Never keep a
  coordinate read from a tile you doubted.

Build the list:

    python scripts/build.py walls.txt walls.json

## 4. Check

Draw the list over the image and look at every tile:

    python scripts/maptool.py tiles <ovDir> 1000 720 src=<image> off=<sceneX>,<sceneY> s=1.6 walls=walls.json

Cyan is wall, magenta is door, orange is window, yellow is undecided. For each
tile ask: is every line on its band, does every door sit on its bar, is any
wall missing, is any opening closed by mistake. Zoom on anything unsure, fix
`walls.txt`, rebuild, and look again at each area that changed.

## 5. Ask once

If undecided segments remain, ask the GM one question that names the pattern,
gives the count, and points at one of their own examples if it matches. Offer
whole class answers (all doors, all walls, inside doors and outside walls).
Apply the answer to `walls.txt`, rebuild, and confirm nothing is undecided.

## 6. Hand over the macro

    python scripts/build.py walls.txt walls.json macro=wallMacro.js uuid=<scene UUID> expect=<wall count from scene.json>

The macro is only written when nothing is undecided. Give the GM
`wallMacro.js` to run once as a script macro. It:

- stops without writing if the scene is not found, or if the scene's wall
  count is not the one in `scene.json` (so it cannot run twice, and cannot run
  over changes made since)
- creates plain walls with Foundry's defaults, doors closed, and windows with
  Foundry's own window preset
- marks every wall it makes as one batch

Tell the GM that `macros/undoWalls.js` removes the latest batch on the viewed
scene, after a confirm. Nothing else is ever deleted.

Then report, tersely:

- counts of walls, doors and windows
- the offset used
- every judgement call: what was left unwalled, what was left open, the spot
  you are least sure of
- what you did not check

Ask the GM to run `sceneInfo.js` again if they want the result verified. Draw
the pasted walls over the image and say what you see.

## 7. Repair

Entered with `DungeonWaller Repair <description>`, or when the GM asks for a
fix after a full run.

1. Get fresh scene facts (section 2). An earlier paste is stale the moment
   anyone edits the scene.
2. Set the border walls aside. A border wall runs along an edge of the scene
   rectangle (`sceneX`, `sceneY` to `sceneX + width`, `sceneY + height`), both
   ends within about 5 px of the same edge. Modules make these in one click,
   so they say nothing about whether the map is walled. If no walls are left
   once the border walls are set aside, say exactly
   "No Walls detected, unable to repair" and stop. Trace nothing, and do not
   turn the job into a full run on your own.
3. Find the area the description names on the image. If it could mean more
   than one place, ask which before tracing.
4. Trace only the missing or wrong part into its own file, by the rules of
   section 3.
5. Draw the current walls and the patch together and check as in section 4:

       python scripts/maptool.py <x0> <y0> <w> <h> <out.jpg> src=<image> off=<sceneX>,<sceneY> walls=scene.json,patch.json

   New segments start and end on the exact end points of the walls they join.
6. Hand over the patch as its own macro (section 6), with `expect` set to the
   wall count in the fresh scene facts.
7. A repair only adds walls. If an existing wall is wrong, tell the GM which
   one and where, and let them delete or move it by hand.
