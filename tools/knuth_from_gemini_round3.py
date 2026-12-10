# round 3 (owner: "claude cycles is not ready yet, improve it"): exec'd by knuth_from_gemini_round2.py
# Claude's Cycles as 27 voxel tiles you can count: the 3x3x3 torus as three stacked isometric trays (all 27 points
# visible). Dead ends light grey and end on a red x; Claude's loop lights the tiles pink in order with the bee riding
# it, then a wave of light runs the loop. The same trays carry into the climax and the dark ending.
# Truth: C1 visits all 27 vertices, +1 mod 3 in exactly one coordinate per step, and closes.

R("const ISO_YAW = (s) => 0.64 + 0.14 * Math.sin((s - W.yet) * 0.58);", """const ISO_YAW = (s) => 0.64 + 0.14 * Math.sin((s - W.yet) * 0.58);
const TRAY = { tw: 168, th: 84, gap: 304, slab: 18 };   // gap > tray height: three clear layers
function trayPt(v, cx, cy, sc) {             // centre of the top face of tile v = [x, y, layer]
  return [cx + (v[0] - v[1]) * TRAY.tw / 2 * sc, cy + ((v[0] + v[1] - 2) * TRAY.th / 2 - (v[2] - 1) * TRAY.gap) * sc];
}
const isWrap = (a, b) => a.some((q, i) => Math.abs(q - b[i]) > 1);
function trayPathPt(path, u, cx, cy, sc) {   // a point travelling along a path; wrap-around steps hop in an arc
  const n = path.length - 1, f = clamp(u) * n, k = Math.min(n - 1, Math.floor(f)), t = f - k;
  const a = trayPt(path[k], cx, cy, sc), b = trayPt(path[k + 1], cx, cy, sc);
  const hop = isWrap(path[k], path[k + 1]) ? Math.sin(Math.PI * t) * 90 * sc : 0;
  return [lerp(a[0], b[0], t), lerp(a[1], b[1], t) - hop];
}
function drawTrays(cx, cy, sc, o = {}) {
  const g = ctx(), dark = o.dark || 0;
  const f = (o.cycleP || 0) * 27, upto = o.cycleP > 0 ? Math.min(27, Math.floor(f) + 1) : 0;
  const order = new Map(); for (let i = 0; i < upto; i++) order.set(C1[i].join(","), i);
  const fail = o.failPath, failSet = new Map();
  if (fail) fail.slice(0, -1).forEach((v, i) => failSet.set(v.join(","), i));
  const deadKey = fail ? fail[fail.length - 1].join(",") : null;
  const hw = TRAY.tw / 2 * sc * 0.9, hh = TRAY.th / 2 * sc * 0.9, d = TRAY.slab * sc;
  const ol = dark > 0.5 ? "rgba(242,237,226,0.55)" : INK;
  function tile(v) {
    const key = v.join(","), lit = order.has(key), idx = order.get(key);
    let [px, py] = trayPt(v, cx, cy, sc);
    let top = mixRGB([251, 248, 241], [40, 37, 33], dark), s1 = mixRGB([231, 224, 210], [30, 28, 25], dark), s2 = mixRGB([214, 205, 189], [24, 22, 20], dark);
    if (failSet.has(key)) { top = "#d4ccbd"; s1 = "#bdb4a4"; s2 = "#a9a090"; }
    if (lit) {
      const age = f - idx, wave = o.wave >= 0 ? Math.max(0, 1 - Math.abs(o.wave * 27 - idx) / 2.2) : 0;
      py -= (age < 1 ? (1 - age) * 12 : 0) * sc + wave * 10 * sc;
      const w = Math.min(1, wave + (age < 0.6 ? 0.5 * (1 - age / 0.6) : 0));
      top = mixRGB([255, 111, 181], [255, 226, 240], w); s1 = mixRGB([224, 85, 154], [255, 170, 210], w); s2 = mixRGB([194, 59, 126], [240, 130, 185], w);
    }
    if (key === deadKey) { top = "#f08a78"; s1 = "#d9695a"; s2 = "#c25446"; }
    g.lineJoin = "miter"; g.lineWidth = 2.4 * sc; g.strokeStyle = ol;
    g.fillStyle = s1; g.beginPath(); g.moveTo(px - hw, py); g.lineTo(px, py + hh); g.lineTo(px, py + hh + d); g.lineTo(px - hw, py + d); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = s2; g.beginPath(); g.moveTo(px + hw, py); g.lineTo(px, py + hh); g.lineTo(px, py + hh + d); g.lineTo(px + hw, py + d); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = top; g.beginPath(); g.moveTo(px, py - hh); g.lineTo(px + hw, py); g.lineTo(px, py + hh); g.lineTo(px - hw, py); g.closePath(); g.fill(); g.stroke();
    if (key === deadKey) { g.strokeStyle = INK; g.lineWidth = 4 * sc; g.lineCap = "round"; const q = 11 * sc;
      g.beginPath(); g.moveTo(px - q, py - q / 2); g.lineTo(px + q, py + q / 2); g.moveTo(px + q, py - q / 2); g.lineTo(px - q, py + q / 2); g.stroke(); g.lineCap = "butt"; }
  }
  g.save(); g.globalAlpha *= (o.a ?? 1);
  for (let k = 0; k < 3; k++) {                                  // each tray, back to front
    const ts = []; for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) ts.push([i, j, k]);
    ts.sort((a, b) => (a[0] + a[1]) - (b[0] + b[1])).forEach(tile);
  }
  const thread = (path, upTo, col, lw) => {                     // a thread over neighbouring steps; wrap steps are shown by the lit tiles
    g.strokeStyle = col; g.lineWidth = lw * sc; g.lineCap = "round";
    for (let k = 0; k < Math.min(path.length - 1, Math.ceil(upTo)); k++) {
      if (isWrap(path[k], path[k + 1])) continue;
      const t = Math.min(1, upTo - k), a = trayPt(path[k], cx, cy, sc), b = trayPt(path[k + 1], cx, cy, sc);
      g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(lerp(a[0], b[0], t), lerp(a[1], b[1], t)); g.stroke();
    }
  };
  if (fail) thread(fail, fail.length - 1, "rgba(29,27,23,0.45)", 4);
  if (o.cycleP > 0 && (o.threadA ?? 1) > 0.01) { g.save(); g.globalAlpha *= (o.threadA ?? 1); thread(C1, f, dark > 0.5 ? "#ffd1e8" : "#8f1f58", 4.5); g.restore(); }   // the thread fades once every tile is lit
  g.restore();
}""")

_a = s.index("function drawProofPlate(s) {"); _b = s.index("// ---------- ACT 8")
s = s[:_a] + """const PC = { x: 540, y: 1104, sc: 0.84 };
function drawProofPlate(s) {
  const g = ctx();
  g.save();
  g.translate(0, SHEET_Y(s) - 512);                      // the beat rises in from below

  g.font = 'bold 58px "Times New Roman", Times, Georgia, serif';   // set like the paper's own title
  g.fillStyle = INK; g.textAlign = "center"; g.textBaseline = "alphabetic";
  g.fillText("Claude\\u2019s Cycles", 540, 560);
  mono("Don Knuth \\u00b7 Feb 2026", 540, 600, MUTED, 23, "center", 400);

  const inBreath = s >= FAIL_END && s < LOOP[0];
  const tryIdx = s < FAIL_END ? failTryIndexAt(s) : (inBreath ? 30 : 31);
  const cycleP = s >= LOOP[0] ? clamp((s - LOOP[0]) / LOOP[1]) : 0;
  const doneTime = LOOP[0] + LOOP[1];
  const done = clamp((s - doneTime) / 0.30);

  if (done > 0) {                                         // a soft bloom once the loop closes
    const gl = g.createRadialGradient(PC.x, PC.y, 20, PC.x, PC.y, 460);
    gl.addColorStop(0, `rgba(255,111,181,${0.16 * done})`); gl.addColorStop(1, "rgba(255,111,181,0)");
    g.fillStyle = gl; g.fillRect(0, PC.y - 500, 1080, 1000);
  }
  const searching = s >= FAIL_START && tryIdx < 31 && !inBreath;
  drawTrays(PC.x, PC.y, PC.sc, { failPath: searching ? FAILS[tryIdx - 1] : null, cycleP, threadA: 1 - done,
    wave: (s >= doneTime && s < doneTime + 1.3) ? (s - doneTime) / 1.3 : -1 });

  const sh = clamp((s - (doneTime - 0.08)) / 0.24);
  if (sh > 0) {
    g.save(); g.globalAlpha *= sh;
    g.translate(540, 690); g.scale(backOut(sh, 1.35), backOut(sh, 1.35));
    serif("\\u201cShock! Shock!\\u201d", 0, 0, DEEP, 80, "center", true);
    g.restore();
  }

  let lbl = null, col = MUTED;
  if (s < FAIL_START) lbl = "27 points \\u00b7 find one loop through all of them";
  else if (inBreath) { lbl = "exploration 31"; col = DEEP; }
  else if (tryIdx < 31) lbl = `exploration ${tryIdx}  \\u00b7  dead end`;
  else if (done > 0.3) { lbl = "all 27 points, one loop"; col = DEEP; }
  else { lbl = `exploration 31  \\u00b7  ${Math.min(27, Math.floor(cycleP * 27) + 1)} / 27`; col = DEEP; }
  mono(lbl, 540, 1500, col, 28, "center", 600);
  g.restore();
}

""" + s[_b:]

R("""function proofLoopPt(s, u) {
  const sy = SHEET_Y(s) - 512;
  const [hx, hy] = headOfCycle3D(C1, u, 540, 1118, 162, ISO_YAW(s), ISO_PITCH, 0.54);
  return [hx + 4, hy - 32 + sy];
}""", """function proofLoopPt(s, u) {                 // the bee stands on the tile being lit
  const [hx, hy] = trayPathPt(C1, u, PC.x, PC.y, PC.sc);
  return [hx + 2, hy - 34 + SHEET_Y(s) - 512];
}""")
R("""function outroLoopPt(s, u) {
  const [hx, hy] = headOfCycle3D(C1, u, 540, 955, 152, ISO_YAW(s), ISO_PITCH, 0.56);
  return [hx + 4, hy - 30];
}""", """function outroLoopPt(s, u) {
  const [hx, hy] = trayPathPt(C1, u, 540, 960, 0.62);
  return [hx + 2, hy - 30];
}""")
R("  const cubeSc = lerp(124, 152, darkP);", "  const cubeSc = lerp(0.50, 0.62, darkP);")
R("  const cubeY = lerp(1075, 955, darkP);", "  const cubeY = lerp(1080, 960, darkP);")
R("""  drawCubeLattice3D(cubeX, cubeY, cubeSc, yaw, ISO_PITCH, {
    darkMix: darkP, bareMix: darkP,
    cycleP: 1,
    bowAmt: lerp(0.54, 0.56, darkP),
    arrows: true,
    sparkU
  });""", """  drawTrays(cubeX, cubeY, cubeSc, { cycleP: 1, dark: darkP, threadA: 0, wave: sparkU >= 0 ? sparkU % 1 : -1 });""")
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "knuth_from_gemini_round4.py")).read())
