/* Compile un projet Atelier avec le moteur du Huawei Watchface Editor. */
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

async function main() {
  const [editor, dir] = process.argv.slice(2);
  const HW = require(path.resolve(editor, 'editor/core.js'));
  const load = (name) => fs.readFileSync(path.join(dir, name));
  const project = JSON.parse(load('projet.json'));
  const face = await HW.newFace(project.title, project.code);
  const images = project.images.map(({ w, h, file }, index) => {
    const format = face.screen.rgb565 && index < 2 ? HW.RGB565 : HW.ARGB8888;
    return HW.fromRGBA(format, w, h, load(file), false);
  });
  assert.equal(images[1].w, face.screen.w);
  assert.equal(images[1].h, face.screen.h);
  let layout = face.layout;
  // newFace crée déjà le calque du fond actif avec l’image 1.
  for (const { group, ...layer } of project.layers.slice(1)) {
    layout = HW.addLayer(layout, group, layer).layout;
  }
  const names = project.aod ? ['cover', 'aod', 'icon_small'] : ['cover', 'icon_small'];
  const previews = Object.fromEntries(names.map(
    (name) => ['preview/' + name + '.jpg', load(name + '.jpg')]));
  const built = await HW.saveHwt({ ...face, layout, images }, face.title, previews);
  const entries = await HW.readZip(built);
  const entry = (name) => entries.find((item) => item.name === name);
  const desc = entry('description.xml');
  const xml = new TextDecoder().decode(desc.data);
  assert.ok(xml.includes('<author>me</author>') && xml.includes('<designer>me</designer>'));
  desc.data = Buffer.from(xml.replace('<author>me</author>', '<author>Norulab</author>')
    .replace('<designer>me</designer>', '<designer>Norulab</designer>'));
  entry('hashCode').data = Buffer.from([await HW.sha256(desc.data),
    await HW.sha256(entry('com.huawei.watchface').data)].join(','));
  entries.push({name: 'licence-chiffres.txt', data: load('licence-chiffres.txt')});
  const hwt = await HW.writeZip(entries);
  const restored = await HW.openHwt(hwt);
  assert.equal(restored.title, project.title);
  assert.equal(restored.screen.code, project.code);
  assert.deepEqual(restored.originalBin, HW.buildBin(restored));
  const decoded = HW.readElements(restored.layout, restored.images, restored.screen);
  const layers = decoded.map(({ kind, ambient, x, y, image, digits, source }) =>
    kind === 'digit' ? { kind, ambient, x, y, digits, source } : { kind, ambient, x, y, image });
  const expected = project.layers.map(({group, ...layer}) => layer);
  assert.deepEqual(layers, expected);
  fs.writeFileSync(path.join(dir, 'cadran.hwt'), hwt);
  fs.writeFileSync(path.join(dir, 'calques-relus.json'), JSON.stringify(layers));
}
main().catch((error) => { console.error(error); process.exitCode = 1; });
