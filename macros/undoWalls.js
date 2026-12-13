// DungeonWaller undo, removes the latest batch
const walls = canvas.scene.walls.filter(w => w.flags.dungeonwaller?.batch);
const last = Math.max(...walls.map(w => w.flags.dungeonwaller.batch));
const ids = walls.filter(w => w.flags.dungeonwaller.batch === last).map(w => w.id);

if (!ids.length) return ui.notifications.warn("DungeonWaller: no batch found on this scene");

const ok = await Dialog.confirm({title: "DungeonWaller", content: `<p>Delete the ${ids.length} walls of the latest batch?</p>`});
if (ok) await canvas.scene.deleteEmbeddedDocuments("Wall", ids);
