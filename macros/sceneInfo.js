// DungeonWaller scene info, run on the viewed scene
const s = canvas.scene, dims = s.dimensions;
const info = {uuid: s.uuid, name: s.name, width: s.width, height: s.height, grid: s.grid.size, sceneX: dims.sceneX, sceneY: dims.sceneY, bgOffsetX: s.background.offsetX, bgOffsetY: s.background.offsetY, walls: s.walls.map(w => [...w.c, w.sight === CONST.WALL_SENSE_TYPES.PROXIMITY ? 3 : w.door ? 1 : 0])};
const text = JSON.stringify(info);

try { // clipboard can be blocked
  await game.clipboard.copyPlainText(text);
  ui.notifications.info(`DungeonWaller: scene info copied, ${info.walls.length} walls`);
} catch (e) {
  console.log(text);
  ui.notifications.warn("DungeonWaller: clipboard blocked, copy the line from the console (F12)");
}
