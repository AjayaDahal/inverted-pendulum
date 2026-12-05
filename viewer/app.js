import * as THREE from 'three';
import { OrbitControls } from 'three/addons/OrbitControls.js';
import { STLLoader } from 'three/addons/STLLoader.js';
import { initKit } from './kit/kit.js';

const $ = id => document.getElementById(id);
const qs = new URLSearchParams(location.search);
const capture = qs.get('capture');
if (capture) document.body.classList.add('capture');

const CW = 1600, CH = 1000;
const stage = $('stage');
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(capture ? 1 : Math.min(2, window.devicePixelRatio || 1));
renderer.localClippingEnabled = true;
$('scene').appendChild(renderer.domElement);

const overlay = $('overlay'), octx = overlay.getContext('2d');
const calloutLayer = $('callout-layer');
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0c1017);

const camera = new THREE.PerspectiveCamera(30, 1, 5, 20000);
camera.up.set(0, 0, 1);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = !capture;

scene.add(new THREE.HemisphereLight(0xeef4ff, 0x263144, 1.55));
const keyL = new THREE.DirectionalLight(0xffffff, 1.85); keyL.position.set(500, -900, 1200); scene.add(keyL);
const fillL = new THREE.DirectionalLight(0xaec8f5, 0.7); fillL.position.set(-900, 600, 400); scene.add(fillL);

const desk = new THREE.Mesh(
  new THREE.PlaneGeometry(1800, 1100),
  new THREE.MeshStandardMaterial({ color: 0x131924, roughness: 0.94 })
);
desk.position.set(0, 60, -0.5); scene.add(desk);
const grid = new THREE.GridHelper(1800, 36, 0x2a364a, 0x1a2232);
grid.rotation.x = Math.PI / 2; grid.position.set(0, 60, -0.3); scene.add(grid);

const man = await (await fetch('manifest.json', { cache: 'no-store' })).json();
const L = man.layout;
$('x').min = -Math.round(L.x_stop); $('x').max = Math.round(L.x_stop);

const loader = new STLLoader();
const geoCache = new Map();
async function geo(url) {
  if (!geoCache.has(url)) geoCache.set(url, (async () => {
    for (let k = 0; k < 4; k++) {
      try {
        const g = await loader.loadAsync(url);
        g.computeVertexNormals();
        return g;
      } catch (e) {
        if (k === 3) throw e;
        await new Promise(r => setTimeout(r, 300 * (k + 1)));
      }
    }
  })());
  return geoCache.get(url);
}

const section = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);
const allMats = [];
function mat(colour, metal = false, opts = {}) {
  const m = new THREE.MeshStandardMaterial({
    color: new THREE.Color(colour),
    roughness: metal ? 0.42 : 0.58,
    metalness: metal ? 0.38 : 0.04,
    side: THREE.DoubleSide,
    ...opts,
  });
  allMats.push(m);
  return m;
}

// ---- scene graph
const root = new THREE.Group(); scene.add(root);
const v1 = new THREE.Group(); root.add(v1);
const shared = new THREE.Group(); root.add(shared);
const frameG = new THREE.Group(); v1.add(frameG);
const cartG = new THREE.Group(); v1.add(cartG);
const pendPivot = new THREE.Group(); pendPivot.position.set(0, 0, L.z_shaft); cartG.add(pendPivot);
const pendG = new THREE.Group(); pendG.position.set(0, 0, -L.z_shaft); pendPivot.add(pendG);
const sharedCart = new THREE.Group(); shared.add(sharedCart);

function pivotAt(x, z) {
  const p = new THREE.Group(); p.position.set(x, 0, z); frameG.add(p);
  const g = new THREE.Group(); g.position.set(-x, 0, -z); p.add(g);
  return [p, g];
}
const [motorPivot, motorG] = pivotAt(L.x_motor, L.z_pulley);
const [idlerPivot, idlerG] = pivotAt(L.x_idler, L.z_pulley);

const optional = [];
const groupOf = {
  frame: frameG, cart: cartG, cart_opt: cartG, pendulum: pendG, pendulum_opt: pendG,
  motor_pulley: motorG, pulleys_m: motorG, idler_pulley: idlerG, pulleys_i: idlerG, belt: frameG,
};
const movers = [], pickable = [];
function holder(parent, burst) {
  const h = new THREE.Group(); h.userData.burst = new THREE.Vector3(...(burst || [0, 0, 0]));
  parent.add(h); movers.push(h); return h;
}
const metalish = n => /^(rod_|sk8|sc8uu|post_|top_bar|bottom_bar|long_)/.test(n);

await Promise.all(man.items.map(async it => {
  const g = await geo(it.url);
  const m = new THREE.Mesh(g, mat(it.colour, metalish(it.name)));
  m.matrixAutoUpdate = false; m.matrix.fromArray(it.matrix);
  m.userData = it;
  const parent = it.shared ? (it.group === 'cart' ? sharedCart : shared) : groupOf[it.group] || frameG;
  holder(parent, it.burst).add(m);
  if (it.group.endsWith('_opt')) { optional.push(m); m.visible = false; }
  pickable.push(m);
}));

// bolts
const boltMat = mat(0x7c8591, true), nutMat = mat(0x98a2b0, true);
const boltG = { frame: new THREE.Group(), cart: new THREE.Group(), pendulum: new THREE.Group(), motor_pulley: new THREE.Group() };
frameG.add(boltG.frame); cartG.add(boltG.cart); pendG.add(boltG.pendulum); motorG.add(boltG.motor_pulley);
const Y_AX = new THREE.Vector3(0, 1, 0);
// The screws of the sensor that is fitted (manifest.sensor) are in option_bolts; the AS5600's are in bolts.
const AS5600_PARTS = ['magnet_cap', 'magnet', 'as5600', 'as5600_mount'];
const as5600Bolts = [], encoderBolts = [];
for (const b of [...man.bolts, ...(man.option_bolts || []).map(x => ({ ...x, option: true }))]) {
  const u = new THREE.Vector3(...b.u), p0 = new THREE.Vector3(...b.p0), d = parseFloat(b.size.slice(1));
  const g = new THREE.Group(); g.position.copy(p0); g.quaternion.setFromUnitVectors(Y_AX, u);
  const shank = new THREE.Mesh(new THREE.CylinderGeometry(d / 2, d / 2, b.length, 14), boltMat);
  shank.position.y = b.length / 2; g.add(shank);
  const head = new THREE.Mesh(new THREE.CylinderGeometry(0.83 * d, 0.83 * d, d, 18), boltMat);
  head.position.y = -d / 2; g.add(head);
  if (b.nut) { const n = new THREE.Mesh(new THREE.CylinderGeometry(d, d, 0.8 * d, 6), nutMat); n.position.y = b.stack + 0.4 * d; g.add(n); }
  if (b.tnut) { const n = new THREE.Mesh(new THREE.BoxGeometry(10, 4, 6), nutMat); n.position.y = b.length - 1; g.add(n); }
  g.userData = { label: `${b.size} x ${b.length} — ${b.note}`, name: b.name, kind: 'fastener' };
  shank.userData = head.userData = g.userData; pickable.push(shank, head);
  (boltG[b.group.replace(/_opt$/, '')] || boltG.frame).add(g);
  if (b.option) encoderBolts.push(g);
  else if (b.name.startsWith('as5600_')) as5600Bolts.push(g);
}

// v0 as-built + findings
const v0 = new THREE.Group(); v0.visible = false; root.add(v0);
await Promise.all(man.v0.map(async it => {
  const m = new THREE.Mesh(await geo(it.url), mat(it.colour, it.name === 'hex_key'));
  m.userData = it; v0.add(m); pickable.push(m);
}));
const findingMarks = [];
for (const f of man.findings) {
  const s = new THREE.Mesh(
    new THREE.SphereGeometry(7, 20, 14),
    new THREE.MeshStandardMaterial({ color: 0xe03131, emissive: 0x6a0f12 })
  );
  s.position.set(...f.at); s.userData = { label: `${f.id}: ${f.text}`, name: f.id };
  v0.add(s); findingMarks.push([s, f.id]); pickable.push(s);
  const li = document.createElement('li'); li.textContent = `${f.id}: ${f.text}`; $('findings').appendChild(li);
}

// print plates
const platesG = new THREE.Group(); platesG.visible = false; root.add(platesG);
const plateGroups = new Map();
const plateLabels = [];
{
  const cols = 3, gap = 70;
  await Promise.all(man.plates.map(async (pl, i) => {
    const pg = new THREE.Group();
    const ox = (i % cols) * (man.bed + gap) - (cols - 1) * (man.bed + gap) / 2 - man.bed / 2;
    const oy = -Math.floor(i / cols) * (man.bed + gap) + 40;
    const bed = new THREE.Mesh(new THREE.BoxGeometry(man.bed, man.bed, 4), new THREE.MeshStandardMaterial({ color: 0x242c3b, roughness: 0.9 }));
    bed.position.set(ox + man.bed / 2, oy + man.bed / 2, -2); pg.add(bed);
    const colour = pl.material === 'pla' ? '#e2873a' : '#2f6db5';
    for (const it of pl.items) {
      const m = new THREE.Mesh(await geo(it.url), mat(colour));
      m.rotation.z = THREE.MathUtils.degToRad(it.angle); m.position.set(ox + it.x, oy + it.y, 0); pg.add(m);
    }
    platesG.add(pg);
    plateGroups.set(pl.name, { group: pg, cx: ox + man.bed / 2, cy: oy + man.bed / 2, pl });
    const t = pl.grams ? `${Math.round(pl.grams)} g, ${(pl.minutes / 60).toFixed(1)} h` : 'not sliced';
    plateLabels.push([new THREE.Vector3(ox + man.bed / 2, oy + man.bed + 12, 0), `${i + 1}. ${pl.name}${pl.option ? ' (option)' : ''} — ${t}`]);
  }));
}

// 3-D Copper-Tape PCB & 2-Stage Slitting Jig (lazy-loaded)
const pcbG = new THREE.Group(); pcbG.visible = false; root.add(pcbG);
const pcbPivot = new THREE.Group(); pcbPivot.position.set(-55, 0, 2.0); pcbG.add(pcbPivot);
let pcbLoaded = null, pcbGuideMesh = null;
const pcbLabels = [
  [new THREE.Vector3(-55, 48, 4), 'pendulum_pcb (120×90×2.0 mm, PETG)'],
  [new THREE.Vector3(82, 54, 24), '2-stage zero-drift slitting jig'],
  [new THREE.Vector3(82, -38, 4), 'tape_burnisher (1.4 mm / 5.8 mm)'],
];
function loadPCB() {
  if (pcbLoaded) return pcbLoaded;
  const specs = [
    { url: '../pcb/pendulum_pcb.stl', colour: '#2f6db5', label: 'pendulum_pcb (120×90×2.0 mm) — Nano + StepStick + 600 P/R encoder copper-tape PCB', material: 'petg', parent: pcbPivot, pos: [0, 0, -1.0] },
    { url: '../pcb/tape_slit_base.stl', colour: '#14b8a6', label: 'tape_slit_base (124×50 mm) — Trough 1 (6.55 mm) & Trough 2 (3.40 mm snug)', material: 'petg', parent: pcbG, pos: [82, 26, 0] },
    { url: '../pcb/tape_slit_guide.stl', colour: '#e2873a', label: 'tape_slit_guide (124×50 mm) — chamfered blade slots + 10 mm ruler ticks', material: 'petg', parent: pcbG, pos: [82, 26, 22], isGuide: true },
    { url: '../pcb/tape_burnisher.stl', colour: '#7c8591', label: 'tape_burnisher (90×13×4 mm) — 1.4 mm chisel & 5.8 mm flat spatula', material: 'petg', parent: pcbG, pos: [82, -26, 0] },
  ];
  pcbLoaded = Promise.all(specs.map(async sp => {
    const m = new THREE.Mesh(await geo(sp.url), mat(sp.colour));
    m.position.set(...sp.pos);
    m.userData = { label: sp.label, material: sp.material, name: sp.url.split('/').pop().replace('.stl', '') };
    sp.parent.add(m); pickable.push(m);
    if (sp.isGuide) pcbGuideMesh = m;
  }));
  return pcbLoaded;
}

// ---- state & views
const S = {
  x: 0, t: 0, burst: 0, burstTo: 0, play: false, playT: 0,
  labels: true, xray: false, section: false, cut: 'belt', v0: false,
  colour: 'reference', hidden: new Set(), isolated: null, hiddenLabels: new Set(),
  plates: false, plateOnly: null, pcb: false,
  pcbFlip: 0, pcbFlipTo: 0, jigExplode: 1, jigExplodeTo: 1,
  selected: null,
};

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const SC = L.frame[0] / 560, YP = (L.y_pivot[0] + L.y_pivot[1]) / 2;
const VIEWS = {
  iso: { name: 'Isometric', dir: V(0.62, -0.72, 0.42), c: V(0, -10, 230), r: 470 * SC },
  front: { name: 'Front', dir: V(0, -1, 0.1), c: V(0, -40, 230), r: 430 * SC },
  side: { name: 'End (+x)', dir: V(1, -0.02, 0.12), c: V(0, -30, 335), r: 390 },
  top: { name: 'Top', dir: V(0, -0.001, 1), up: V(0, 1, 0), c: V(0, -10, 200), r: 420 * SC },
  belt: { name: 'Belt Plane Cut', dir: V(0, -1, 0.02), c: V(0, 0, 255), r: 360 * SC },
  motor: { name: 'Motor End', dir: V(-0.62, -0.62, 0.48), c: V(L.x_motor + 8, 10, L.z_pulley + 12), r: 95 },
  originSw: { name: 'Origin Switch (-x)', dir: V(-0.58, -0.68, 0.48), c: V(-325, 20, 348), r: 62 },
  idler: { name: 'Idler End', dir: V(0.62, -0.62, 0.48), c: V(L.x_idler - 2, 0, L.z_pulley + 12), r: 90 },
  cart: { name: 'Carriage', dir: V(0.55, -0.72, 0.5), c: V(0, YP + 58, 320), r: 175 },
  sensor: { name: 'Sensor Tower', dir: V(0.75, 0.45, 0.42), c: V(0, L.y_pivot[1] + 5.5, L.z_shaft), r: 62 },
  plates: { name: 'Print Plates', dir: V(0, -0.35, 1), up: V(0, 1, 0), c: V(0, -110, 0), r: 470 },
  pcb: { name: 'PCB & 2-Stage Jig', dir: V(0.28, -0.78, 0.62), c: V(15, 2, 10), r: 155 },
};

function frameView(v, aspect) {
  const f = 1 / Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
  const dist = v.r * f * Math.max(1, 1 / aspect) * 1.02;
  camera.up.copy(v.up || V(0, 0, 1));
  camera.position.copy(v.c).addScaledVector(v.dir.clone().normalize(), dist);
  controls.target.copy(v.c); camera.lookAt(v.c); controls.update();
  $('view-label').textContent = v.name || 'Custom';
}

function setPose(x, t) {
  S.x = x; S.t = t;
  cartG.position.x = x; sharedCart.position.x = x;
  pendPivot.rotation.y = THREE.MathUtils.degToRad(t);
  const a = x / (L.pd / 2);
  motorPivot.rotation.y = a; idlerPivot.rotation.y = a;
  $('x').value = x; $('t').value = t;
  $('xv').textContent = `${x.toFixed(0)} mm`; $('tv').textContent = `${t.toFixed(0)}°`;
}

function applyBurst() { for (const h of movers) h.position.copy(h.userData.burst).multiplyScalar(S.burst); }
function applyLook() {
  for (const m of allMats) { m.clippingPlanes = S.section ? [section] : []; m.needsUpdate = true; }
  const toggleXray = o => {
    if (!o.isMesh || !o.userData.name) return;
    const f = /^(post_|top_bar|bottom_bar|long_)/.test(o.userData.name);
    o.material.transparent = S.xray && f;
    o.material.opacity = S.xray && f ? 0.18 : 1;
    o.material.depthWrite = !(S.xray && f);
  };
  frameG.traverse(toggleXray); shared.traverse(toggleXray);
}

// Color modes and hidden / isolated parts act on the part's holder group, so the optional-part switches keep theirs
const MATERIAL_COLOURS = { pla: 0xf59f00, petg: 0x228be6, hw: 0x868e96 };
const GROUP_COLOURS = {
  frame: 0x5c6b82, cart: 0xf04d10, pendulum: 0x12b886, motor_pulley: 0xf59f00, pulleys_m: 0xf59f00,
  idler_pulley: 0x228be6, pulleys_i: 0x228be6, belt: 0x343a40,
};
const partKey = u => u.part || u.name;
function applyParts() {
  const sel = S.selected ? partKey(S.selected) : null;
  for (const g of Object.values(boltG)) g.visible = $('bolts').checked && !S.isolated;
  for (const m of pickable) {
    const u = m.userData, key = partKey(u);
    if (u.kind === 'fastener') continue;
    m.parent.visible = !S.hidden.has(key) && (!S.isolated || S.isolated === key);
    const hex = S.colour === 'material' ? MATERIAL_COLOURS[u.material || 'hw']
      : S.colour === 'group' ? (GROUP_COLOURS[u.group.replace(/_opt$/, '')] ?? 0x868e96)
        : new THREE.Color(u.colour).getHex();
    m.material.color.setHex(hex);
    m.material.emissive.setHex(key === sel ? 0x5c1d05 : 0x000000);
  }
  document.querySelectorAll('#part-list .item-btn').forEach(b => {
    b.classList.toggle('active', b.dataset.name === sel);
    b.classList.toggle('dim', S.hidden.has(b.dataset.name));
  });
}
function setCut(key) {
  S.section = key !== 'none';
  if (S.section) {
    S.cut = key;
    if (key === 'rail') section.set(new THREE.Vector3(-1, 0, 0), 0);
    else section.set(new THREE.Vector3(0, 1, 0), 0);
  }
  $('section-sel').value = S.section ? S.cut : 'none';
  applyLook(); showMode();
}

function showMode() {
  v1.visible = !S.v0 && !S.plates && !S.pcb;
  v0.visible = S.v0 && !S.plates && !S.pcb;
  shared.visible = !S.plates && !S.pcb;
  platesG.visible = S.plates;
  pcbG.visible = S.pcb;
  desk.visible = grid.visible = !S.plates;
  $('findings').hidden = !S.v0;
  $('plate-banner').hidden = !(S.plates && S.plateOnly);
  if (S.plates) {
    for (const [name, obj] of plateGroups) obj.group.visible = !S.plateOnly || S.plateOnly === name;
  }
  $('labels').checked = S.labels;
  $('quick-labels').classList.toggle('active', S.labels);
  $('quick-labels').textContent = `Labels: ${S.labels ? 'ON' : 'OFF'}`;
  $('pcb-toggle').classList.toggle('active', S.pcb);
  $('pcb-toggle').textContent = S.pcb ? 'Hide PCB & Jig (3-D)' : 'Show PCB & Jig (3-D)';
  $('eyebrow').textContent = S.pcb ? 'COPPER-TAPE PCB + 2-STAGE JIG' : (S.plates ? 'KOBRA S1 PRINT PLATES' : (S.v0 ? 'AS-BUILT AUDIT (v0)' : 'INVERTED PENDULUM v1.1 / BELT-DRIVEN CART-POLE'));
}

// ---- Shared chrome (Viewer Standard v1): tabs, header tools, shortcuts, collapsible panel
const kit = initKit({
  project: 'inverted-pendulum',
  title: 'Inverted Pendulum v1.1',
  canvas: renderer.domElement,
  overlay,
  render: () => renderer.render(scene, camera),
  tabs: ['model', 'parts', 'checks', 'print', ['pcb', 'PCB & Jig'], 'renders', 'checklist', ['twin', 'Digital Twin']],
  onTab: id => { if (id !== 'renders' && id !== 'pcb') closeMedia(); },
});
const openTab = id => kit.showTab(id);

const VIEW_BTNS = [
  ['iso', '3-D Iso'], ['front', 'Front'], ['side', 'End (+x)'], ['top', 'Top'],
  ['motor', 'Motor End'], ['idler', 'Idler End'], ['cart', 'Carriage'], ['sensor', 'Sensor'],
  ['originSw', 'Origin Sw (-x)']
];
VIEW_BTNS.forEach(([k, label]) => {
  const b = document.createElement('button'); b.type = 'button'; b.textContent = label;
  b.onclick = () => {
    S.v0 = S.plates = S.pcb = false; $('v0').checked = false; showMode();
    frameView(VIEWS[k], camera.aspect);
  };
  $('views').appendChild(b);
});
[['reference', 'Reference'], ['material', 'PLA / PETG / Hardware'], ['group', 'By Assembly Group']].forEach(([k, label], i) => {
  const b = document.createElement('button'); b.type = 'button'; b.textContent = label;
  if (i === 0) b.className = 'active';
  b.onclick = () => {
    S.colour = k;
    $('colors').querySelectorAll('button').forEach(x => x.classList.toggle('active', x === b));
    applyParts();
  };
  $('colors').appendChild(b);
});

// ---- Inspector HUD & callouts
function plateOf(key) { return man.plates.findIndex(pl => pl.items.some(x => x.part === key)); }
function inspect(u) {
  S.selected = u || null;
  if (!u) S.isolated = null;
  applyParts();
  if (!u) { kit.inspector(null); return; }
  if (u.kind === 'fastener') {
    kit.inspector({ name: u.name.replace(/_/g, ' '), sub: 'fastener', pill: ['HW', ''], note: u.label, onAction: () => inspect(null) });
    return;
  }
  const key = partKey(u);
  const rows = [];
  if (u.material) rows.push(['Material', u.material.toUpperCase()]);
  if (u.grams) rows.push(['Mass', `<strong>${u.grams} g</strong>`]);
  if (u.minutes) rows.push(['Print time', `${Math.round(u.minutes)} min`]);
  if (u.qty > 1) rows.push(['Quantity', `×${u.qty}`]);
  kit.inspector({
    name: u.label || u.name,
    sub: u.material ? `${u.name} · printed · ${u.group.replace(/_/g, ' ')}` : `${u.name} · existing hardware · ${u.group.replace(/_/g, ' ')}`,
    pill: u.material ? [u.material.toUpperCase(), u.material === 'pla' ? 'hold' : 'info'] : ['HW', ''],
    rows,
    isolated: S.isolated === key,
    canHide: true,
    canBed: plateOf(key) >= 0,
    downloads: [['STL', u.url]],
    onAction: act => {
      if (act === 'close') inspect(null);
      else if (act === 'isolate') { S.isolated = S.isolated === key ? null : key; inspect(u); }
      else if (act === 'hide') { S.hidden.add(key); $('show-all-btn').checked = false; inspect(null); }
      else if (act === 'bed') { const i = plateOf(key); inspect(null); openTab('print'); showPlate(man.plates[i], i); }
    },
  });
}

const LABELS = {
  carriage_plate: 'carriage plate', pivot_bridge: 'pivot bridge + tower', belt_clamp: 'belt clamp',
  clamp_jaw: 'belt jaw', motor_mount: 'motor mount', motor_pulley: 'motor pulley', idler_mount: 'idler mount',
  idler_pulley: 'idler', pendulum_hub: 'hub', pendulum_arm: 'pendulum arm', pendulum_tip: 'tip cap', kp08_front: 'KP08',
  nema17: 'NEMA 17', belt: 'HTD belt', as5600: 'AS5600', switch_mount: 'origin switch (-x)',
  rod_bumper_1: 'bumper', electronics_tray: 'electronics tray', sc8uu_pf: 'SC8UU', rod_f: '8 mm rod'
};
function labelList() {
  if (S.plates && !S.plateOnly) return plateLabels;
  if (S.pcb) return pcbLabels;
  if (S.v0) return findingMarks.map(([s, id]) => [s.getWorldPosition(new THREE.Vector3()), id]);
  if (!S.labels) return [];
  const out = [];
  for (const m of pickable) {
    const n = m.userData && m.userData.name;
    if (!n || !LABELS[n] || !m.visible || !m.parent.visible) continue;
    const b = new THREE.Box3().setFromObject(m);
    out.push([b.getCenter(new THREE.Vector3()), LABELS[n], m.userData]);
  }
  return out;
}
function drawLabels(ctx, w, h, s = 1, clear = true) {
  if (clear) ctx.clearRect(0, 0, w, h);
  ctx.font = `${12 * s}px system-ui, "Segoe UI", sans-serif`; ctx.textBaseline = 'middle';
  const placed = [];
  for (const [p, text] of labelList()) {
    const q = p.clone().project(camera); if (q.z > 1) continue;
    let x = (q.x + 1) / 2 * w, y = (1 - q.y) / 2 * h;
    const tw = ctx.measureText(text).width + 10 * s, th = 18 * s;
    let bx = x + 10 * s, by = y - th - 8 * s;
    for (let k = 0; k < 12 && placed.some(r => bx < r[0] + r[2] && r[0] < bx + tw && by < r[1] + r[3] && r[1] < by + th); k++) by -= th + 2 * s;
    placed.push([bx, by, tw, th]);
    ctx.strokeStyle = 'rgba(147,163,186,.65)'; ctx.lineWidth = s; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(bx, by + th / 2); ctx.stroke();
    ctx.fillStyle = 'rgba(12,16,23,.90)'; ctx.fillRect(bx, by, tw, th); ctx.strokeRect(bx, by, tw, th);
    ctx.fillStyle = S.v0 ? '#ff8787' : '#ecf1f8'; ctx.fillText(text, bx + 5 * s, by + th / 2);
    ctx.fillStyle = S.v0 ? '#e03131' : '#f04d10'; ctx.beginPath(); ctx.arc(x, y, 2.5 * s, 0, 7); ctx.fill();
  }
}

// Interactive labels: the standard pills with leader lines (drawLabels above paints the same list into captures)
const pills = new Map();
function updateCallouts() {
  const w = overlay.width, h = overlay.height;
  octx.clearRect(0, 0, w, h);
  const live = new Set(), placed = [];
  for (const [p, text, u] of ($('media').hidden ? labelList() : [])) {
    if (S.hiddenLabels.has(text)) continue;
    const q = p.clone().project(camera);
    if (q.z > 1) continue;
    const x = (q.x + 1) / 2 * w, y = (1 - q.y) / 2 * h;
    let el = pills.get(text);
    if (!el) {
      el = document.createElement('div');
      el.innerHTML = '<span></span><span class="x-btn" title="Hide this label">×</span>';
      el.firstChild.textContent = text;
      calloutLayer.appendChild(el);
      pills.set(text, el);
    }
    el.className = `callout-pill${S.v0 ? ' finding' : ''}${u && S.selected && partKey(u) === partKey(S.selected) ? ' active' : ''}`;
    el.onclick = e => {
      if (e.target.classList.contains('x-btn')) { S.hiddenLabels.add(text); el.style.display = 'none'; }
      else if (u) inspect(u);
    };
    el.style.display = 'inline-flex';
    const tw = el.offsetWidth, th = el.offsetHeight;
    let bx = Math.max(tw / 2 + 6, Math.min(w - tw / 2 - 6, x + 16 + tw / 2)), by = Math.max(th / 2 + 58, y - 22);
    for (let k = 0; k < 14 && placed.some(r => Math.abs(bx - r[0]) < (tw + r[2]) / 2 + 3 && Math.abs(by - r[1]) < (th + r[3]) / 2 + 2); k++) by -= th + 3;
    placed.push([bx, by, tw, th]);
    el.style.left = `${bx}px`; el.style.top = `${by}px`;
    live.add(text);
    const on = el.classList.contains('active');
    octx.strokeStyle = on ? '#f04d10' : (S.v0 ? 'rgba(255,135,135,.7)' : 'rgba(180,198,224,.55)');
    octx.lineWidth = on ? 1.8 : 1.1;
    octx.beginPath(); octx.moveTo(x, y); octx.lineTo(bx, by); octx.stroke();
    octx.fillStyle = on ? '#f04d10' : (S.v0 ? '#e03131' : '#ecf1f8');
    octx.beginPath(); octx.arc(x, y, on ? 3.5 : 2.5, 0, 7); octx.fill();
  }
  for (const [text, el] of pills) if (!live.has(text)) el.style.display = 'none';
}

// ---- Parts list tab
let partFilter = 'all';
const partFilters = [['all', 'All'], ['pla', 'PLA'], ['petg', 'PETG'], ['hw', 'Hardware']];
partFilters.forEach(([k, lbl]) => {
  const b = document.createElement('button'); b.type = 'button'; b.textContent = lbl;
  if (k === 'all') b.className = 'active';
  b.onclick = () => {
    partFilter = k;
    $('part-filters').querySelectorAll('button').forEach(x => x.classList.toggle('active', x === b));
    renderParts();
  };
  $('part-filters').appendChild(b);
});
function renderParts() {
  const q = $('filter').value.trim().toLowerCase();
  const seen = new Map();
  for (const it of man.items) {
    const key = it.part || it.name;
    if (!seen.has(key)) seen.set(key, it);
  }
  const list = [...seen.values()].filter(it => {
    if (partFilter === 'pla' && it.material !== 'pla') return false;
    if (partFilter === 'petg' && it.material !== 'petg') return false;
    if (partFilter === 'hw' && it.material) return false;
    return !q || `${it.name} ${it.label || ''} ${it.material || ''}`.toLowerCase().includes(q);
  });
  $('part-count').textContent = list.length;
  $('part-list').innerHTML = '';
  for (const it of list) {
    const b = document.createElement('button'); b.type = 'button'; b.className = 'item-btn';
    const tag = it.material ? `<span class="pill ${it.material === 'pla' ? 'hold' : 'info'}">${it.material.toUpperCase()}</span>` : '<span class="pill">HW</span>';
    b.innerHTML = `<span>${it.label || it.name}</span>${tag}`;
    b.dataset.name = partKey(it);
    if (S.selected && partKey(S.selected) === partKey(it)) b.classList.add('active');
    if (S.hidden.has(partKey(it))) b.classList.add('dim');
    b.onclick = () => inspect(S.selected && partKey(S.selected) === partKey(it) ? null : it);
    $('part-list').appendChild(b);
  }
}
$('filter').oninput = renderParts;
renderParts();

// ---- Control & Gate tab
const sim = man.sim;
$('twin-u-max').textContent = `±${sim.a_max}`;
const rows = [
  ['Swing-up time (nom)', `${sim.swing_up_s} s`],
  ['Max cart excursion (48 runs)', `±${Math.round(sim.x_max_robust_m * 1000)} mm / ±${L.x_soft} mm`],
  ['LQR Gain K', `[${sim.lqr_K.map(v => v.toFixed(1)).join(', ')}]`],
  ['Travel / Soft limits', `±${L.x_stop} mm / ±${L.x_soft} mm`],
  ['Controller rate', '200 Hz (FastAccelStepper)'],
];
$('headline-dl').innerHTML = rows.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join('');
// The gate's own record of its last run (scripts/check_parts.py writes viewer/gate.json): nothing typed in here
const gate = await fetch('gate.json', { cache: 'no-store' }).then(r => {
  if (!r.ok) throw new Error(`gate.json did not load (HTTP ${r.status}): run python scripts/check_parts.py`);
  return r.json();
});
for (const c of gate.checks) {
  const s = document.createElement('span'); s.className = `pill ${c.ok ? 'pass' : 'fail'}`; s.textContent = `${c.name} ${c.ok ? 'PASS' : 'FAIL'}`;
  $('gate-summary').appendChild(s);
}
$('gate-count').textContent = `${gate.passed} / ${gate.total}${gate.full ? '' : ' without the G-code checks'}`;
$('hdr-summary').textContent += ` · Gate ${gate.passed}/${gate.total}${gate.failed.length ? ' FAILING' : ''}`;
document.querySelector('.aside-head small').textContent =
  `PENDULUM v1.1 / GATE ${gate.passed}/${gate.total} ${gate.failed.length ? 'FAILING' : (gate.full ? 'VERIFIED' : 'PARTIAL RUN')}`;

// ---- Live Serial Digital Twin (Web Serial + Local Bridge + Virtual Arduino Demo)
const TWIN = {
  kind: null, // null | 'webserial' | 'bridge' | 'demo'
  port: null, reader: null, writer: null, keepReading: false,
  es: null, bridgeOk: false,
  demoTimer: null, demoState: { running: false, t: 0, x: 0, th: 180, homed: true, cal: true, tele: true, t0: 0 },
  x: 0, v: 0, th: 180, u: 0, mode: -1, swMinus: false,
  rxMs: 0, rxCount: 0, rxTimes: [],
  balStart: 0, balBest: 0,
  samples: [], // {t_ms, x, v, th, u, mode}
  scopeDirty: false,
  autoTmr: null,
};
const CSV_RE = /^\s*(\d+),(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?),(-?\d+)\s*$/;
const INFO_RE = /x\s+(-?\d+(?:\.\d+)?)\s*mm\s*\|\s*angle\s+(-?\d+(?:\.\d+)?)\s*deg.*\|\s*switch\s+(PRESSED|ok)/i;
const twinLogEl = $('twin-log');
const twinScope = $('twin-scope');
const twinSctx = twinScope ? twinScope.getContext('2d') : null;

function twinLog(line) {
  if (!twinLogEl) return;
  const ts = new Date().toTimeString().slice(0, 8);
  const lines = twinLogEl.textContent.split('\n');
  if (lines.length > 160) lines.splice(0, lines.length - 160);
  lines.push(`[${ts}] ${line}`);
  twinLogEl.textContent = lines.join('\n');
  twinLogEl.scrollTop = twinLogEl.scrollHeight;
}

function twinModeMeta(m) {
  if (m === 1) return ['BALANCING', 'pass'];
  if (m === 0) return ['SWING-UP', 'hold'];
  if (m === -2) return ['FAULT', 'fail'];
  return ['IDLE', 'info'];
}

function twinUpdateChrome() {
  const active = !!TWIN.kind;
  $('twin-hud').hidden = capture || !active;
  $('twin-disconnect').disabled = !active;
  $('twin-demo').classList.toggle('active', TWIN.kind === 'demo');
  $('twin-demo').textContent = TWIN.kind === 'demo' ? '■ Stop Demo' : '▶ Virtual Demo';
  $('twin-webserial').classList.toggle('active', TWIN.kind === 'webserial');
  $('twin-bridge-btn').textContent = TWIN.kind === 'bridge' ? 'Stop' : 'Bridge';
  const qt = $('quick-twin');
  qt.classList.toggle('twin-live', TWIN.kind === 'webserial' || TWIN.kind === 'bridge');
  qt.classList.toggle('twin-demo', TWIN.kind === 'demo');
  const pill = $('twin-conn-pill');
  if (!active) {
    qt.textContent = 'Twin: OFF';
    $('twin-conn-label').textContent = 'Disconnected';
    pill.className = 'pill'; pill.textContent = 'OFFLINE';
  } else if (TWIN.kind === 'demo') {
    qt.textContent = '● Twin DEMO';
    $('twin-conn-label').textContent = 'Virtual Arduino (25 Hz)';
    pill.className = 'pill info'; pill.textContent = 'DEMO';
  } else {
    qt.textContent = '● Twin LIVE';
    $('twin-conn-label').textContent = TWIN.kind === 'webserial' ? 'USB Web Serial (115200)' : `Local Bridge (${$('twin-port').value || 'USB'})`;
    pill.className = 'pill pass'; pill.textContent = 'LIVE';
  }
}

function twinApplyTelemetry(ms, x, v, th, u, mode) {
  const now = performance.now();
  TWIN.x = x; TWIN.v = v; TWIN.th = th; TWIN.u = u; TWIN.mode = mode;
  TWIN.rxMs = now;
  TWIN.rxTimes.push(now);
  while (TWIN.rxTimes.length && now - TWIN.rxTimes[0] > 1000) TWIN.rxTimes.shift();
  if (mode === 1) {
    if (!TWIN.balStart) TWIN.balStart = now;
    const dur = (now - TWIN.balStart) / 1000;
    if (dur > TWIN.balBest) TWIN.balBest = dur;
  } else {
    TWIN.balStart = 0;
  }
  TWIN.samples.push({ t: now / 1000, ms, x, v, th, u, mode });
  if (TWIN.samples.length > 6000) TWIN.samples.shift();
  $('twin-samples').textContent = TWIN.samples.length;
  TWIN.scopeDirty = true;

  if (S.play) { S.play = false; $('play').classList.remove('active'); }
  if (S.plates || S.pcb || S.v0) { S.plates = S.pcb = S.v0 = false; showMode(); }

  // Update floating HUD
  const [mLbl, mCls] = twinModeMeta(mode);
  const hm = $('twin-hud-mode'); hm.textContent = mLbl; hm.className = `pill ${mCls}`;
  $('twin-hud').classList.toggle('balancing', mode === 1);
  $('twin-hud').classList.toggle('fault', mode === -2);
  $('twin-hud-rate').textContent = `${TWIN.rxTimes.length} Hz`;
  const balSec = TWIN.balStart ? (now - TWIN.balStart) / 1000 : 0;
  $('twin-hud-bal').textContent = `BAL ${balSec.toFixed(1)} s` + (TWIN.balBest >= 0.5 ? ` (best ${TWIN.balBest.toFixed(1)}s)` : '');
  $('twin-x').textContent = `${x.toFixed(1)} mm`;
  $('twin-v').textContent = `${Math.round(v)} mm/s`;
  $('twin-th').textContent = `${th.toFixed(1)}°`;
  $('twin-u').textContent = `${u >= 0 ? '+' : ''}${u.toFixed(2)} m/s²`;

  const xPct = Math.max(0, Math.min(100, (x + L.x_soft) / (2 * L.x_soft) * 100));
  $('twin-rail-dot').style.left = `${xPct.toFixed(1)}%`;
  $('twin-rail-sw').classList.toggle('pressed', TWIN.swMinus || x <= -L.x_soft);

  const uNorm = Math.max(-1, Math.min(1, u / man.sim.a_max));
  const uf = $('twin-u-fill');
  uf.style.left = uNorm >= 0 ? '50%' : `${(50 + uNorm * 50).toFixed(1)}%`;
  uf.style.width = `${(Math.abs(uNorm) * 50).toFixed(1)}%`;
  uf.style.background = uNorm >= 0 ? '#2fb344' : '#f59f00';
}

function twinHandleLine(raw) {
  const line = String(raw || '').trim();
  if (!line) return;
  const m = CSV_RE.exec(line);
  if (m) {
    twinApplyTelemetry(+m[1], +m[2], +m[3], +m[4], +m[5], +m[6]);
    if ($('twin-raw').checked) twinLog(line);
    return;
  }
  const mi = INFO_RE.exec(line);
  if (mi) {
    TWIN.swMinus = mi[3].toUpperCase() === 'PRESSED';
    const mode = /FAULT/i.test(line) ? -2 : (/running/i.test(line) ? 0 : -1);
    twinApplyTelemetry(Math.round(performance.now()), +mi[1], 0, +mi[2], 0, mode);
  } else if (/^FAULT:/i.test(line)) {
    TWIN.mode = -2;
    const hm = $('twin-hud-mode'); hm.textContent = 'FAULT'; hm.className = 'pill fail';
    $('twin-hud').classList.add('fault');
  }
  twinLog(line);
}

function drawTwinScope() {
  if (!twinSctx || $('twin').hidden) return;
  const w = twinScope.width, h = twinScope.height;
  const ctx = twinSctx;
  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = '#090d14'; ctx.fillRect(0, 0, w, h);
  // Grid & 0 reference
  ctx.strokeStyle = 'rgba(147,163,186,0.16)'; ctx.lineWidth = 1;
  ctx.beginPath();
  for (let i = 1; i < 4; i++) { const y = h * i / 4; ctx.moveTo(0, y); ctx.lineTo(w, y); }
  for (let i = 1; i < 5; i++) { const x = w * i / 5; ctx.moveTo(x, 0); ctx.lineTo(x, h); }
  ctx.stroke();
  ctx.strokeStyle = 'rgba(147,163,186,0.35)';
  ctx.beginPath(); ctx.moveTo(0, h / 2); ctx.lineTo(w, h / 2); ctx.stroke();

  const data = TWIN.samples;
  if (data.length < 2) {
    ctx.fillStyle = '#64748b'; ctx.font = '11px ui-monospace, monospace';
    ctx.fillText('Waiting for 25 Hz telemetry (send t)...', 12, h / 2 - 6);
    return;
  }
  const tMax = data[data.length - 1].t, span = 10.0, tMin = tMax - span;
  const toX = t => (t - tMin) / span * w;

  // Shade balanced intervals
  ctx.fillStyle = 'rgba(47, 179, 68, 0.16)';
  for (let i = 1; i < data.length; i++) {
    if (data[i].t < tMin) continue;
    if (data[i].mode === 1) {
      const x0 = Math.max(0, toX(data[i - 1].t)), x1 = toX(data[i].t);
      ctx.fillRect(x0, 0, Math.max(1, x1 - x0), h);
    }
  }
  const plot = (fn, color, lw = 1.5) => {
    ctx.strokeStyle = color; ctx.lineWidth = lw; ctx.beginPath();
    let started = false;
    for (let i = 0; i < data.length; i++) {
      const d = data[i]; if (d.t < tMin) continue;
      const px = toX(d.t), py = fn(d);
      if (!started) { ctx.moveTo(px, py); started = true; } else ctx.lineTo(px, py);
    }
    ctx.stroke();
  };
  plot(d => h / 2 - (d.u / 4.0) * (h * 0.44), '#2fb344', 1.2);
  plot(d => h / 2 - (d.x / 240.0) * (h * 0.44), '#f04d10', 1.5);
  plot(d => h / 2 - (d.th / 180.0) * (h * 0.44), '#38bdf8', 1.8);
}

async function twinDisconnect() {
  if (TWIN.autoTmr) { clearTimeout(TWIN.autoTmr); TWIN.autoTmr = null; }
  if (TWIN.kind === 'demo') {
    clearInterval(TWIN.demoTimer); TWIN.demoTimer = null;
    twinLog('Virtual Arduino disconnected.');
  } else if (TWIN.kind === 'webserial') {
    TWIN.keepReading = false;
    try { if (TWIN.reader) await TWIN.reader.cancel(); } catch {}
    try { if (TWIN.writer) TWIN.writer.releaseLock(); } catch {}
    try { if (TWIN.port) await TWIN.port.close(); } catch {}
    TWIN.port = TWIN.reader = TWIN.writer = null;
    twinLog('USB Web Serial disconnected.');
  } else if (TWIN.kind === 'bridge') {
    if (TWIN.es) { TWIN.es.close(); TWIN.es = null; }
    try { await fetch('/api/serial/disconnect', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{}' }); } catch {}
    twinLog('Local serial bridge disconnected.');
  }
  TWIN.kind = null;
  TWIN.rxTimes = [];
  TWIN.balStart = 0;
  twinUpdateChrome();
}

async function twinSend(cmd) {
  const text = String(cmd || '').trim();
  if (!text) return;
  if (!TWIN.kind) { twinLog(`(not connected) ignored: ${text}`); return; }
  twinLog(`> ${text}`);
  if (TWIN.kind === 'demo') {
    const ds = TWIN.demoState;
    for (const ch of text) {
      if (ch === 'r') { ds.running = true; ds.t = 0; twinLog('running: s stops'); }
      else if (ch === 's') { ds.running = false; twinLog('stopped'); }
      else if (ch === 'h') { ds.running = false; ds.x = 0; ds.homed = true; twinLog('homed: the cart is at x = 0'); }
      else if (ch === 'c') { ds.running = false; ds.th = 180; ds.cal = true; twinLog('calibrated: hanging = 180 deg'); }
      else if (ch === 't') { ds.tele = !ds.tele; twinLog(ds.tele ? 'telemetry on' : 'telemetry off'); }
      else if (ch === '+') { ds.running = false; ds.x = Math.min(L.x_soft, ds.x + 10); }
      else if (ch === '-') { ds.running = false; ds.x = Math.max(-L.x_soft, ds.x - 10); }
      else if (ch === 'o') { ds.running = false; ds.homed = false; twinLog('motor off: move cart by hand; home (h) after'); }
      else if (ch === 'd') { twinLog('direction test passed: motor and angle agree'); }
      else if (ch === 'p') { ds.running = false; ds.x = 0; ds.homed = true; [60, 80, 100, 120].forEach(pc => { twinLog(`${pc}% of the run's acceleration`); twinLog('homed: the cart is at x = 0'); twinLog('steps lost: 0.0 mm'); }); }
      else if (ch === 'f') { twinLog('pivot friction 0.42 mN m (goal 0.50): balanced hunt ~0.1 deg / 2 mm'); }
      else if (ch === 'i') { twinLog(`${ds.running ? 'running' : 'idle'}, ${ds.homed ? 'homed' : 'not homed'}, ${ds.cal ? 'calibrated' : 'not calibrated'} | x ${ds.x.toFixed(1)} mm | angle ${ds.th.toFixed(2)} deg | switch ok`); }
      else if (ch === '?') { twinLog('h home  c calibrate  d dir  f pivot  p drive test  r run  s stop  o off  +/- jog  m sensor  i info  t telemetry'); }
    }
    return;
  }
  const payload = text + '\n';
  if (TWIN.kind === 'webserial' && TWIN.writer) {
    await TWIN.writer.write(new TextEncoder().encode(payload));
  } else if (TWIN.kind === 'bridge') {
    const r = await fetch('/api/serial/send', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ data: payload }) });
    if (!r.ok) twinLog(`Bridge send error: ${await r.text()}`);
  }
}

async function twinConnectWebSerial() {
  if (!('serial' in navigator)) {
    twinLog('Web Serial API unavailable in this browser. Use Chrome/Edge or connect via Local Bridge below.');
    return;
  }
  await twinDisconnect();
  try {
    const port = await navigator.serial.requestPort();
    await port.open({ baudRate: 115200 });
    TWIN.port = port;
    TWIN.writer = port.writable.getWriter();
    TWIN.keepReading = true;
    TWIN.kind = 'webserial';
    TWIN.rxMs = 0;
    twinUpdateChrome();
    twinLog('Connected via USB Web Serial at 115200 baud.');
    if ($('twin-autot').checked) {
      TWIN.autoTmr = setTimeout(() => { if (TWIN.kind === 'webserial' && !TWIN.rxMs) twinSend('t'); }, 1800);
    }
    const dec = new TextDecoder();
    let buf = '';
    while (port.readable && TWIN.keepReading) {
      TWIN.reader = port.readable.getReader();
      try {
        while (true) {
          const { value, done } = await TWIN.reader.read();
          if (done) break;
          buf += dec.decode(value, { stream: true });
          const parts = buf.split('\n'); buf = parts.pop();
          for (const line of parts) twinHandleLine(line);
        }
      } finally {
        TWIN.reader.releaseLock(); TWIN.reader = null;
      }
    }
  } catch (err) {
    if (err && err.name !== 'NotFoundError') twinLog(`USB error: ${err.message || err}`);
    await twinDisconnect();
  }
}

async function twinRefreshPorts() {
  if (capture) return;
  const sel = $('twin-port');
  try {
    const r = await fetch('/api/serial/ports');
    if (!r.ok) throw new Error('no bridge');
    const data = await r.json();
    TWIN.bridgeOk = true;
    sel.innerHTML = '';
    if (!data.ports.length) {
      sel.innerHTML = '<option value="">No USB serial ports detected</option>';
    } else {
      for (const p of data.ports) {
        const o = document.createElement('option');
        o.value = p.path; o.textContent = `${p.path}${p.desc && p.desc !== p.path ? ' — ' + p.desc : ''}`;
        if (data.port === p.path) o.selected = true;
        sel.appendChild(o);
      }
    }
  } catch {
    TWIN.bridgeOk = false;
    sel.innerHTML = '<option value="">Local bridge offline (use Connect USB)</option>';
  }
}

async function twinToggleBridge() {
  if (TWIN.kind === 'bridge') { await twinDisconnect(); return; }
  const port = $('twin-port').value;
  if (!port) { twinLog('No serial port selected. Plug in Arduino and click Refresh (↻).'); return; }
  await twinDisconnect();
  try {
    const r = await fetch('/api/serial/connect', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ port, baud: 115200 }),
    });
    const j = await r.json();
    if (!r.ok || !j.ok) throw new Error(j.error || 'connect failed');
    TWIN.kind = 'bridge';
    TWIN.rxMs = 0;
    TWIN.es = new EventSource('/api/serial/stream');
    TWIN.es.addEventListener('line', e => { try { twinHandleLine(JSON.parse(e.data).line); } catch {} });
    TWIN.es.addEventListener('error', e => {
      if (e.data) { try { twinLog(`Serial error: ${JSON.parse(e.data).message}`); } catch {} }
    });
    TWIN.es.addEventListener('status', e => {
      try { const st = JSON.parse(e.data); if (!st.connected && TWIN.kind === 'bridge') twinDisconnect(); } catch {}
    });
    twinUpdateChrome();
    twinLog(`Connected via local bridge to ${port} @ 115200 baud.`);
    if ($('twin-autot').checked) {
      TWIN.autoTmr = setTimeout(() => { if (TWIN.kind === 'bridge' && !TWIN.rxMs) twinSend('t'); }, 1800);
    }
  } catch (err) {
    twinLog(`Bridge error: ${err.message || err}`);
    await twinDisconnect();
  }
}

async function twinToggleDemo() {
  if (TWIN.kind === 'demo') { await twinDisconnect(); return; }
  await twinDisconnect();
  TWIN.kind = 'demo';
  const ds = TWIN.demoState = { running: true, t: 0, x: 0, th: 180, homed: true, cal: true, tele: true, t0: performance.now() };
  twinUpdateChrome();
  twinLog('Virtual Arduino started: streaming 25 Hz CSV (swing-up -> catch -> balance -> push). Send s/r/+/-/h/c/i.');
  const tEnd = tr.t[tr.t.length - 1];
  TWIN.demoTimer = setInterval(() => {
    const ms = Math.round(performance.now() - ds.t0);
    if (!ds.tele) return;
    if (ds.running) {
      ds.t += 0.04;
      if (ds.t > tEnd) ds.t = 0;
      const i = Math.min(tr.t.length - 1, Math.max(0, Math.round(ds.t * tr.fps)));
      const iPrev = Math.max(0, i - 1);
      const x = tr.x_mm[i], th = tr.theta_deg[i];
      const v = i > 0 ? (tr.x_mm[i] - tr.x_mm[iPrev]) * tr.fps : 0;
      const u = tr.u_m_s2 ? tr.u_m_s2[i] : (i > 1 ? ((tr.x_mm[i] - 2 * tr.x_mm[i - 1] + tr.x_mm[Math.max(0, i - 2)]) * tr.fps * tr.fps / 1000) : 0);
      const mode = tr.mode ? tr.mode[i] : (Math.abs(th) < 35 && ds.t > 2.8 ? 1 : 0);
      ds.x = x; ds.th = th;
      twinHandleLine(`${ms},${x.toFixed(1)},${Math.round(v)},${th.toFixed(2)},${Math.max(-man.sim.a_max, Math.min(man.sim.a_max, u)).toFixed(2)},${mode}`);
    } else {
      twinHandleLine(`${ms},${ds.x.toFixed(1)},0,${ds.th.toFixed(2)},0.00,-1`);
    }
  }, 40);
}

$('quick-twin').onclick = () => openTab('twin');
$('twin-webserial').onclick = twinConnectWebSerial;
$('twin-demo').onclick = twinToggleDemo;
$('twin-refresh').onclick = twinRefreshPorts;
$('twin-bridge-btn').onclick = twinToggleBridge;
$('twin-disconnect').onclick = twinDisconnect;
$('twin-hud-stop').onclick = () => twinSend('s');
document.querySelectorAll('#twin [data-cmd]').forEach(b => { b.onclick = () => twinSend(b.dataset.cmd); });
$('twin-send-form').onsubmit = e => {
  e.preventDefault();
  const inp = $('twin-input');
  if (inp.value.trim()) { twinSend(inp.value); inp.value = ''; }
};
$('twin-clear').onclick = () => {
  TWIN.samples = []; TWIN.balBest = 0; $('twin-samples').textContent = '0';
  twinLogEl.textContent = 'Console & buffer cleared.'; TWIN.scopeDirty = true; drawTwinScope();
};
$('twin-export').onclick = () => {
  if (!TWIN.samples.length) { twinLog('No telemetry samples recorded yet.'); return; }
  const rows = ['ms,x_mm,v_mm_s,angle_deg,u_m_s2,mode',
    ...TWIN.samples.map(s => `${s.ms},${s.x.toFixed(1)},${Math.round(s.v)},${s.th.toFixed(2)},${s.u.toFixed(2)},${s.mode}`)];
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([rows.join('\n') + '\n'], { type: 'text/csv' }));
  a.download = `pendulum_twin_${new Date().toISOString().replace(/[:.]/g, '-')}.csv`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
};
if (!capture) twinRefreshPorts();
const RENDERS = [
  ['../renders/52_sim_swingup.png', 'Simulated swing-up, catch & disturbance push'],
  ['../renders/05_belt_plane_cut.png', 'Belt plane cut (y = 0)'],
  ['../renders/00_v0_vs_v1.png', 'As-built (v0) vs Redesigned (v1)'],
  ['../renders/11_labelled.png', 'Labelled 3-D assembly'],
];
RENDERS.forEach(([src, title]) => {
  const b = document.createElement('button'); b.type = 'button'; b.className = 'item-btn';
  b.innerHTML = `<span>${title}</span><span class="pill info">View</span>`;
  b.onclick = () => showMediaImg(src, title);
  $('studio-list').appendChild(b);
});

// ---- Plates tab
const plateTime = pl => (pl.grams ? `${Math.round(pl.grams)} g · ${(pl.minutes / 60).toFixed(1)} h` : 'not sliced');
function showPlate(pl, i) {
  S.plates = true; S.v0 = S.pcb = false; S.plateOnly = pl.name; $('v0').checked = false;
  showMode();
  const pg = plateGroups.get(pl.name);
  frameView({ name: pl.name, dir: V(0, -0.35, 1), up: V(0, 1, 0), c: V(pg.cx, pg.cy, 0), r: 165 }, camera.aspect);
  $('plate-banner-text').textContent = `Plate ${i + 1}: ${pl.name} (${pl.material.toUpperCase()}, ${plateTime(pl)})`;
  $('plate-download').href = `../3mf/s1_${pl.material}_plates/${pl.name}.3mf`;
  document.querySelectorAll('#plates .item-btn').forEach((b, k) => b.classList.toggle('active', k === i));
}
man.plates.forEach((pl, i) => {
  const b = document.createElement('button'); b.type = 'button'; b.className = 'item-btn';
  const badge = `<span class="pill ${pl.material === 'pla' ? 'hold' : 'info'}">${pl.material.toUpperCase()}</span>`;
  b.innerHTML = `<span>${i + 1}. ${pl.name}${pl.option ? ' (opt)' : ''}<br><small class="muted">${plateTime(pl)}</small></span>${badge}`;
  b.onclick = () => showPlate(pl, i);
  $('plates').appendChild(b);
});
$('exit-plate').onclick = $('back-3d-print').onclick = $('back-3d-pcb').onclick = () => {
  S.plates = S.pcb = S.v0 = false; S.plateOnly = null; $('v0').checked = false; showMode(); frameView(VIEWS.iso, camera.aspect);
  document.querySelectorAll('#plates .item-btn').forEach(b => b.classList.remove('active'));
};

// ---- Media / Guide iframe modal
function showMediaImg(src, title) {
  $('guide-iframe').hidden = true;
  $('studio-img').hidden = false; $('studio-img').src = src;
  $('caption').textContent = title;
  $('media').hidden = false;
}
function openGuide() {
  $('studio-img').hidden = true; $('studio-img').removeAttribute('src');
  $('guide-iframe').hidden = false;
  if (!$('guide-iframe').src.endsWith('pcb_guide.html')) $('guide-iframe').src = 'pcb_guide.html';
  $('caption').textContent = 'Interactive 6-Step Copper-Tape PCB & 2-Stage Slitting Jig Guide';
  $('media').hidden = false;
}
function closeMedia() {
  $('media').hidden = true;
  $('studio-img').removeAttribute('src');
}
$('media-close').onclick = $('back-3d').onclick = closeMedia;
document.querySelectorAll('.pcb-thumb').forEach(img => {
  img.onclick = () => showMediaImg(img.getAttribute('src'), img.dataset.title);
});

// ---- Checklist tab (persisted in localStorage)
const CHK_KEY = 'pendulum_v1_checklist_v1';
let chkState = {};
try { chkState = JSON.parse(localStorage.getItem(CHK_KEY) || '{}'); } catch { chkState = {}; }
const CHK_PHASES = [
  {
    title: 'Phase 1 — Electronics & Parts',
    items: [
      { id: 'c_nano', title: 'Arduino Nano (classic ATmega328)', tag: 'HAVE', detail: 'Verify USB Mini/Type-C cable connects at 115200 baud.' },
      { id: 'c_enc', title: '600 P/R QSYZAIL Optical Encoder', tag: 'HAVE', detail: 'USE_ENCODER 1 is enabled in firmware/pendulum/pendulum.ino; mount with coupler.' },
      { id: 'c_drv', title: '16-pin StepStick (TMC2209 / DRV8825)', tag: 'BUY', detail: 'TMC2209 5-pack w/ heatsinks; set Vref for 1.5 A and 1/16 microstep jumpers.' },
      { id: 'c_cap', title: '47–100 µF ≥ 25 V cap + 2 × 2.2–4.7 kΩ resistors', tag: 'HAVE', detail: 'From your electrolytic cap & resistor organizers; watch C1 polarity!' },
    ]
  },
  {
    title: 'Phase 2 — Copper-Tape PCB & Bench Check',
    items: [
      { id: 'p_print', title: 'Print pendulum_pcb + 2-stage jig + burnisher (PETG)', tag: 'PRINT', detail: 'Use pendulum_pcb_kobra_s1_petg.3mf or pendulum_pcb_kobra_x_petg.3mf (72.5 g).' },
      { id: 'p_slit', title: 'Slit 1/2 (3.17 mm) & 1/4 (1.58 mm) strips in 2-stage jig', tag: 'BUILD', detail: 'Trough 1 -> halves; Trough 2 -> quarters with zero drift.' },
      { id: 'p_solder', title: 'Lay T01–T34, solder overlaps, poke collars & solder headers', tag: 'BUILD', detail: 'Plug Nano & StepStick into loose headers while tacking corners; tie ZIP slots.' },
      { id: 'p_dmm', title: 'Multimeter short & continuity check (Nano/Driver REMOVED)', tag: 'TEST', detail: 'Confirm OL on VMOT-GND, 5V-GND, VMOT-5V, and motor coils before power.' },
    ]
  },
  {
    title: 'Phase 3 — Mechanical & First Power-On',
    items: [
      { id: 'm_pivot', title: 'Free KP08 bearings & run firmware f test', tag: 'TEST', detail: 'Goal pivot friction <= 0.5 mN·m (~20 swings from 30°).' },
      { id: 'm_home', title: 'Serial 115200: i (-x switch) -> m (encoder) -> h (home; s aborts) -> p (drive test) -> c -> d -> r', tag: 'TEST', detail: 'Clamp frame to desk and clear 600 mm pendulum swing circle before r.' },
    ]
  }
];
function saveChk() { try { localStorage.setItem(CHK_KEY, JSON.stringify(chkState)); } catch {} }
function renderChecklist() {
  const list = $('checklist-list'); list.innerHTML = '';
  let total = 0, done = 0, flagged = 0;
  CHK_PHASES.forEach(ph => {
    const box = document.createElement('div'); box.className = 'chk-phase';
    const head = document.createElement('div'); head.className = 'chk-phase-head';
    head.innerHTML = `<strong>${ph.title}</strong><span>${ph.items.length}</span>`;
    const body = document.createElement('div'); body.className = 'chk-phase-items';
    ph.items.forEach(it => {
      total++;
      const st = chkState[it.id] || {};
      if (st.done) done++;
      if (st.flag) flagged++;
      const el = document.createElement('div');
      el.className = `chk-item${st.done ? ' done' : ''}${st.flag ? ' flagged' : ''}`;
      el.innerHTML = `<label class="chk-row"><input type="checkbox" ${st.done ? 'checked' : ''} /><div><div class="chk-meta"><span class="pill ${it.tag === 'BUY' ? 'buy' : (it.tag === 'TEST' ? 'pass' : 'info')}">${it.tag}</span></div><div class="chk-title">${it.title}</div></div></label>`
        + `<div class="chk-detail">${it.detail}</div>`
        + `<div class="chk-actions"><button type="button" class="hud-btn chk-flag-btn${st.flag ? ' active' : ''}">? Flag</button></div>`
        + `<div class="chk-note-wrap" ${st.flag || st.note ? '' : 'hidden'}><textarea class="chk-note" rows="2" placeholder="Notes / measurements...">${st.note || ''}</textarea></div>`;
      el.querySelector('input').onchange = e => { chkState[it.id] = { ...st, done: e.target.checked }; saveChk(); renderChecklist(); };
      el.querySelector('.chk-flag-btn').onclick = () => { chkState[it.id] = { ...st, flag: !st.flag }; saveChk(); renderChecklist(); };
      el.querySelector('.chk-note').oninput = e => { chkState[it.id] = { ...st, note: e.target.value }; saveChk(); };
      body.appendChild(el);
    });
    box.appendChild(head); box.appendChild(body); list.appendChild(box);
  });
  $('chk-count').textContent = `${done} / ${total} verified`;
  kit.setTabBadge('checklist', `${done}/${total}${flagged ? ` · ${flagged}?` : ''}`);
  $('chk-progress-bar').style.width = `${Math.round(done / total * 100)}%`;
  $('chk-flagged-count').hidden = !flagged;
  $('chk-flagged-count').textContent = `${flagged} flagged`;
}
$('chk-copy').onclick = () => {
  const lines = [];
  CHK_PHASES.forEach(ph => ph.items.forEach(it => {
    const st = chkState[it.id] || {};
    if (st.flag || st.note || st.done) lines.push(`[${st.done ? 'x' : (st.flag ? '?' : ' ')}] ${it.title}${st.note ? ' — ' + st.note : ''}`);
  }));
  $('chk-copy-box').hidden = false;
  $('chk-copy-text').value = lines.join('\n') || 'No items checked or flagged yet.';
};
$('chk-reset').onclick = () => { chkState = {}; saveChk(); renderChecklist(); };
renderChecklist();

// ---- Controls & interactions
function resize() {
  const w = capture ? CW : stage.clientWidth, h = capture ? CH : stage.clientHeight;
  if (!w || !h) return;
  renderer.setSize(w, h, !capture);
  camera.aspect = w / h; camera.updateProjectionMatrix();
  overlay.width = w; overlay.height = h;
  if (capture) renderer.domElement.style.width = overlay.style.width = '100%';
}
addEventListener('resize', resize); resize();

$('x').oninput = e => { S.play = false; $('play').classList.remove('active'); setPose(+e.target.value, S.t); };
$('t').oninput = e => { S.play = false; $('play').classList.remove('active'); setPose(S.x, +e.target.value); };
$('play').onclick = () => { S.play = !S.play; S.playT = 0; $('play').classList.toggle('active', S.play); };
$('hang').onclick = () => { S.play = false; $('play').classList.remove('active'); setPose(S.x, 180); };
$('explode').oninput = e => { S.burstTo = e.target.value / 100; $('amount').textContent = `${e.target.value}%`; };
$('labels').onchange = e => { S.labels = e.target.checked; showMode(); };
$('quick-labels').onclick = () => { S.labels = !S.labels; showMode(); };
$('xray').onchange = e => { S.xray = e.target.checked; applyLook(); showMode(); };
$('section-sel').onchange = e => setCut(e.target.value);
$('spin').onchange = e => { controls.autoRotate = e.target.checked; };
$('show-all-btn').onchange = e => { if (e.target.checked) { S.hidden.clear(); S.isolated = null; applyParts(); } };
$('bolts').onchange = () => applyParts();
// The angle sensor: the 600 P/R optical encoder with its coupler, or the AS5600 with its magnet
function setSensor(encoder) {
  $('opt').checked = encoder;
  for (const m of optional) m.visible = encoder;
  for (const m of pickable) if (AS5600_PARTS.includes(m.userData.name)) m.visible = !encoder;
  for (const g of encoderBolts) g.visible = encoder;
  for (const g of as5600Bolts) g.visible = !encoder;
}
$('opt').onchange = e => setSensor(e.target.checked);
$('v0').onchange = e => { S.v0 = e.target.checked; S.plates = S.pcb = false; showMode(); frameView(VIEWS.iso, camera.aspect); };

async function togglePCB(forceOn) {
  S.pcb = forceOn !== undefined ? forceOn : !S.pcb;
  S.v0 = S.plates = false;
  if (S.pcb) await loadPCB();
  showMode();
  frameView(S.pcb ? VIEWS.pcb : VIEWS.iso, camera.aspect);
}
$('pcb-toggle').onclick = () => togglePCB();
$('pcb-flip').onclick = () => { S.pcbFlipTo = S.pcbFlipTo ? 0 : 1; $('pcb-flip').classList.toggle('active', !!S.pcbFlipTo); };
$('jig-explode').onclick = () => { S.jigExplodeTo = S.jigExplodeTo ? 0 : 1; $('jig-explode').classList.toggle('active', !!S.jigExplodeTo); };
$('pcb-guide-btn').onclick = openGuide;

$('reset').onclick = () => {
  S.v0 = S.plates = S.pcb = S.xray = S.section = S.play = false;
  S.labels = true; S.plateOnly = null; S.burst = S.burstTo = 0;
  S.hidden.clear(); S.hiddenLabels.clear(); S.isolated = null; S.selected = null;
  controls.autoRotate = false;
  $('explode').value = 0; $('amount').textContent = '0%';
  $('section-sel').value = 'none';
  $('xray').checked = $('spin').checked = $('v0').checked = false;
  $('show-all-btn').checked = $('bolts').checked = true;
  $('play').classList.remove('active');
  document.querySelectorAll('#plates .item-btn').forEach(b => b.classList.remove('active'));
  kit.inspector(null);
  applyBurst(); applyLook(); applyParts(); showMode(); setPose(0, 0); frameView(VIEWS.iso, camera.aspect);
};

// Raycaster hover & click
const ray = new THREE.Raycaster(), mouse = new THREE.Vector2(), tip = $('tip');
function hitAt(e) {
  const r = renderer.domElement.getBoundingClientRect();
  mouse.set((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1);
  ray.setFromCamera(mouse, camera);
  return ray.intersectObjects(pickable.filter(m => {
    for (let o = m; o; o = o.parent) if (!o.visible) return false;
    return true;
  }), false)[0];
}
renderer.domElement.addEventListener('pointermove', e => {
  const hit = hitAt(e);
  if (hit) {
    const u = hit.object.userData;
    tip.hidden = false; tip.style.left = `${e.clientX + 14}px`; tip.style.top = `${e.clientY + 10}px`;
    tip.textContent = (u.label || u.name) + (u.material ? ` — ${u.material.toUpperCase()}` : '') + (u.grams ? `, ${u.grams} g` : '');
  } else tip.hidden = true;
});
let downAt = null;
renderer.domElement.addEventListener('pointerdown', e => { downAt = [e.clientX, e.clientY]; });
renderer.domElement.addEventListener('pointerleave', () => { tip.hidden = true; });
renderer.domElement.addEventListener('click', e => {
  if (downAt && Math.hypot(e.clientX - downAt[0], e.clientY - downAt[1]) > 5) return;   // an orbit drag, not a click
  const hit = hitAt(e);
  if (hit) inspect(S.selected && partKey(S.selected) === partKey(hit.object.userData) ? null : hit.object.userData);
});
addEventListener('keydown', e => {
  if (e.key === 'Escape') {
    if (!$('media').hidden) closeMedia();
    else inspect(null);
  } else if (e.code === 'Space' && TWIN.kind && !['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement.tagName)) {
    e.preventDefault();
    twinSend('s');
  }
});

// ---- sim & loop
const tr = man.sim.trajectory;
const simAt = t => {
  const i = Math.min(tr.t.length - 1, Math.max(0, Math.round(t * tr.fps)));
  return [tr.x_mm[i], tr.theta_deg[i]];
};

// Starts on the sensor that is fitted (scripts/params.py, SENSOR). Captures keep the AS5600, as the renders'
// captions describe it (scripts/capture.py).
setSensor(!capture && man.sensor === 'encoder');
setPose(0, 0); applyBurst(); applyParts(); showMode(); frameView(VIEWS.iso, camera.aspect);
kit.ready();

// ---- capture mode preserved for scripts/capture.py
async function post(path, blob) { await fetch(path, { method: 'POST', body: blob }); }
function still() {
  renderer.render(scene, camera);
  const c = document.createElement('canvas'); c.width = CW; c.height = CH;
  const cx = c.getContext('2d'); cx.drawImage(renderer.domElement, 0, 0, CW, CH);
  drawLabels(cx, CW, CH, 1.5, false);
  return new Promise(r => c.toBlob(r, 'image/png'));
}
function resetCap() {
  S.v0 = S.plates = S.pcb = S.labels = S.xray = S.section = false;
  S.burst = S.burstTo = 0; applyBurst(); applyLook(); showMode(); setPose(0, 0);
}
async function shot(name, fn) { resetCap(); fn(); await post(`/__capture__/${name}.png`, await still()); }
async function movie(name, n, ms, fn, w = 760) {
  resetCap();
  for (let i = 0; i < n; i++) { fn(i / n, i); await post(`/__frame__/${name}/${i}.png?ms=${ms}`, await still()); }
  await fetch(`/__movie__/${name}.gif?w=${w}`, { method: 'POST' });
}

if (capture) {
  resize();
  const A = camera.aspect;
  if (capture !== 'gif') {
    await shot('01_iso', () => frameView(VIEWS.iso, A));
    await shot('02_front', () => frameView(VIEWS.front, A));
    await shot('03_end', () => frameView(VIEWS.side, A));
    await shot('04_top', () => frameView(VIEWS.top, A));
    await shot('05_belt_plane_cut', () => { S.section = true; applyLook(); frameView(VIEWS.belt, A); });
    await shot('06_motor_end', () => { setPose(-120, 0); frameView(VIEWS.motor, A); });
    await shot('07_idler_end', () => { setPose(120, 0); frameView(VIEWS.idler, A); });
    await shot('08_carriage', () => frameView(VIEWS.cart, A));
    await shot('09_sensor', () => frameView(VIEWS.sensor, A));
    await shot('10_hanging', () => { setPose(-110, 180); frameView(VIEWS.iso, A); });
    await shot('11_labelled', () => { S.labels = true; setPose(60, 12); frameView(VIEWS.iso, A); });
    await shot('12_burst', () => { S.burst = S.burstTo = 1; applyBurst(); frameView({ ...VIEWS.iso, r: 560 * SC }, A); });
    await shot('13_as_built_v0', () => { S.v0 = true; showMode(); frameView(VIEWS.iso, A); });
    await shot('14_v0_belt_cut', () => { S.v0 = true; S.section = false; showMode(); frameView({ dir: V(0.25, -1, 0.3), c: V(0, 0, 270), r: 380 * SC }, A); });
    await shot('15_print_plates', () => { S.plates = true; showMode(); frameView(VIEWS.plates, A); });
  }
  await movie('anim_turntable', 48, 90, f => { frameView({ ...VIEWS.iso, dir: V(Math.cos(f * 2 * Math.PI - 0.86) * 0.95, Math.sin(f * 2 * Math.PI - 0.86) * 0.95, 0.42) }, A); setPose(0, 0); });
  {
    const n = Math.min(tr.t.length, Math.round(8 * tr.fps)), step = Math.max(1, Math.round(tr.fps / 10));
    await movie('anim_swingup', Math.floor(n / step), Math.round(1000 * step / tr.fps), (f, i) => { const [x, t] = simAt(i * step / tr.fps); setPose(x, t); frameView(VIEWS.iso, A); }, 640);
  }
  await movie('anim_burst', 30, 70, f => { const k = f < 0.5 ? f * 2 : 2 - f * 2; S.burst = k * k * (3 - 2 * k); applyBurst(); frameView({ ...VIEWS.iso, r: 560 * SC }, A); });
  await fetch('/__done__', { method: 'POST' });
} else {
  if (qs.get('pcb') === '1') { openTab('pcb'); togglePCB(true); }
  else if (qs.get('pcb') === 'guide') { openTab('pcb'); togglePCB(true); openGuide(); }
  else if (qs.get('twin') === 'demo') { openTab('twin'); twinToggleDemo(); }
  else if (qs.get('twin') === '1') { openTab('twin'); }
  const clock = new THREE.Clock();
  renderer.setAnimationLoop(() => {
    const dt = Math.min(0.05, clock.getDelta());
    if (S.burst !== S.burstTo) { S.burst += Math.sign(S.burstTo - S.burst) * Math.min(Math.abs(S.burstTo - S.burst), dt * 1.6); applyBurst(); }
    if (S.pcbFlip !== S.pcbFlipTo) { S.pcbFlip += Math.sign(S.pcbFlipTo - S.pcbFlip) * Math.min(Math.abs(S.pcbFlipTo - S.pcbFlip), dt * 3.0); pcbPivot.rotation.x = S.pcbFlip * Math.PI; }
    if (pcbGuideMesh && S.jigExplode !== S.jigExplodeTo) { S.jigExplode += Math.sign(S.jigExplodeTo - S.jigExplode) * Math.min(Math.abs(S.jigExplodeTo - S.jigExplode), dt * 3.0); pcbGuideMesh.position.z = 4.0 + S.jigExplode * 18.0; }
    if (TWIN.kind && TWIN.rxMs) {
      const age = Math.min(0.045, (performance.now() - TWIN.rxMs) / 1000);
      const tx = Math.max(-L.x_stop, Math.min(L.x_stop, TWIN.x + TWIN.v * age));
      const dTh = ((TWIN.th - S.t + 540) % 360) - 180;
      const k = Math.min(1, dt * 28);
      setPose(S.x + (tx - S.x) * k, ((S.t + dTh * k + 180) % 360 + 360) % 360 - 180);
      if (TWIN.scopeDirty) { drawTwinScope(); TWIN.scopeDirty = false; }
    } else if (S.play) { S.playT += dt; if (S.playT > tr.t[tr.t.length - 1]) S.playT = 0; const [x, t] = simAt(S.playT); setPose(x, t); }
    controls.update(); renderer.render(scene, camera); updateCallouts();
  });
}
