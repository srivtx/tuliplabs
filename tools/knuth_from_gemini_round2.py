# round 2 (owner: "the stamped page still looks AI… make many things clean"): exec'd by build_knuth.py
R('mono("A TOY PAGE · IN THE STYLE OF TAOCP", PG.x + 44, PG.y + 50, MUTED, 21, "left", 500);\n  mono("4 planted errors", PG.x + PG.w - 44, PG.y + 50, MUTED, 21, "right", 500);', '')
R("  g.beginPath(); g.moveTo(PG.x + 42, PG.y + 66); g.lineTo(PG.x + PG.w - 42, PG.y + 66); g.stroke();\n", "")
R("const lineY = (k) => PG.y + 150 + k * 74;", "const lineY = (k) => PG.y + 110 + k * 77;")
R("const washA = clamp((s - (W.sampled + 0.35)) / 0.40);", "const washA = 0;   // no highlight bands")
R("    g.fillStyle = `rgba(210,63,135,${0.095 * rareLanded})`;\n    g.fillRect(PG.x + 30, yy - 27, divX - PG.x - 44, 54);\n", "")
R("  if (dupTotal > 0) {", "  if (false) {      // no running tally: the envelopes and their counts say it")
R('    mono("REPORTS LANDING", PG.x + PG.w - 44, PG.y + 102, MUTED, 17, "right", 600);\n', "")
R("a toy sample, drawn to show the pattern", "a toy page in the style of TAOCP, with planted errors")

# the mark: an inked pixel stamp, same pixel language as the stamp sprite; two lines; worn ink; no box UI
R("const STAMP_HIT = W.stopped + 0.48;", """let STAMP_MARK = null;
function stampMark() {                       // drawn small in Pixelify, hard-thresholded, worn, shown 3x with no smoothing
  if (STAMP_MARK) return STAMP_MARK;
  const CW = 234, CH = 88;
  const c = document.createElement("canvas"); c.width = CW; c.height = CH;
  const q = c.getContext("2d");
  q.fillStyle = "#000"; q.textAlign = "center"; q.textBaseline = "alphabetic";
  q.font = '700 34px "Pixelify Sans"'; q.fillText("MORATORIUM", CW / 2, 46);
  q.font = '700 17px "IBM Plex Mono"'; q.fillText("AFTER 25 NOV 2026", CW / 2, 72);
  q.fillRect(4, 4, CW - 8, 4); q.fillRect(4, CH - 8, CW - 8, 4); q.fillRect(4, 4, 4, CH - 8); q.fillRect(CW - 8, 4, 4, CH - 8);
  const im = q.getImageData(0, 0, CW, CH), d = im.data, r = rnd(55);
  const worn = Array.from({ length: 14 }, () => [r() * CW, r() * 50, 1.5 + r() * 3.5]);   // wear only in the top line and border
  for (let y = 0; y < CH; y++) for (let x = 0; x < CW; x++) {
    const i = (y * CW + x) * 4;
    let on = d[i + 3] > 110 && r() > (y > 54 && y < 78 ? 0.0 : 0.06);
    for (const [wx, wy, wr] of worn) if ((x - wx) ** 2 + (y - wy) ** 2 < wr * wr && r() > 0.3) on = false;
    d[i] = 201; d[i + 1] = 59; d[i + 2] = 43; d[i + 3] = on ? (r() > 0.2 ? 235 : 175) : 0;
  }
  q.putImageData(im, 0, 0);
  return (STAMP_MARK = c);
}
const STAMP_HIT = W.stopped + 0.48;""")
R("""    g.fillStyle = "rgba(251,248,241,0.72)";
    g.fillRect(-348, -108, 696, 216);
    g.strokeStyle = VERM;
    g.lineWidth = 6.5;
    g.strokeRect(-348, -108, 696, 216);
    mono("MORATORIUM", 0, -26, VERM, 54, "center", 700);
    mono("NO NEW REPORTS READ", 0, 24, INK, 28, "center", 600);
    mono("AFTER 25 NOVEMBER 2026", 0, 64, VERM, 26, "center", 600);
    g.fillStyle = "rgba(251,248,241,0.38)";
    for (const [nx, ny, nr] of STAMP_NOISE) {
      g.fillRect(nx, ny, nr, nr * 0.7);
    }""", """    g.imageSmoothingEnabled = false;
    g.drawImage(stampMark(), -351, -132, 702, 264);""")
R("g.fillStyle = `rgba(251,248,241,${0.56 * p})`;", "g.fillStyle = `rgba(251,248,241,${0.70 * p})`;")
R("'700 38px \"Pixelify Sans\"'", "'700 38px \"Pixelify Sans\"', '500 12px \"Pixelify Sans\"', '700 34px \"Pixelify Sans\"', '700 18px \"Pixelify Sans\"'")

# fewer UI marks elsewhere
R("c91 * fadeForNotice, clamp((s - (W.email + 0.84)) / 0.55));", "c91 * fadeForNotice, 0);")
R("c200 * fadeForNotice, clamp((s - (W.another + 0.52)) / 0.55));", "c200 * fadeForNotice, 0);")
R("  for (let i = 1; i <= 31; i++) {", "  for (let i = 1; i <= 0; i++) {     // no progress-dot row")
R("  if (done > 0) {\n    const p0 = proj3D([0, 0, 0], 540, 1118", "  if (false) {\n    const p0 = proj3D([0, 0, 0], 540, 1118")
R("  if (pulseU > 0 && pulseU < 1 && darkP < 0.25) {", "  if (false) {")
R('    mono("✓ 27 / 27 · solved", cubeX, 1384, INK, 26, "center", 600);\n', "")
R('    mono("1st new idea", cubeX, 1340, DEEP, 36, "center", 700);', '    mono("the first new idea", cubeX, 1342, DEEP, 32, "center", 700);')

# clean hand-off into the climax: the proof plate is gone before the desk arrives
R("const cubeSheetA = win(s, W.yet, W.same + 0.36, 0.24, 0.32);", "const cubeSheetA = win(s, W.yet, W.same + 0.12, 0.24, 0.26);")
R("const climaxIn = clamp((s - (W.same - 0.05)) / 0.38);", "const climaxIn = clamp((s - (W.same + 0.14)) / 0.34);", 2)

# the desk starts centred, then makes room for the cube
R("    const lx = lerp(295, 275, pRight) - darkP * 55;", "    const lx = lerp(540, 285, easeInOut(pRight)) - darkP * 55;")

# the hook notice: a paper note, not a browser card (no URL bar, no date we can't vouch for, no rule)
R('''  paperMount(-w / 2, -h / 2, w, h, "#ffffff", "rgba(29,27,23,0.15)", 1.0);
  mono("cs.stanford.edu/~knuth/news.html", -w / 2 + 30, -h / 2 + 40, "#8d877b", 20, "left", 400);
  mono("25 Nov 2026", w / 2 - 30, -h / 2 + 40, DEEP, 19, "right", 600);
  g.fillStyle = "#e6dfd0";
  g.fillRect(-w / 2 + 30, -h / 2 + 56, w - 60, 2);''', '''  paperMount(-w / 2, -h / 2 + 22, w, h - 22, PAPER, "rgba(29,27,23,0.12)", 1.0);''')
R('''  g.fillText("Help, I'm drowning!", 0, 34);''', '''  g.fillText("Help, I'm drowning!", 0, 26);''')
R('''drawHandUnderline(-275, 275, 50, DEEP, ulProgress, 4.4, 0.88);''', '''drawHandUnderline(-275, 275, 44, DEEP, ulProgress, 4.4, 0.88);''')
R('''  mono("temporary moratorium · error reports", 0, 82, MUTED, 20, "center", 500);''', '''  mono("Don Knuth · his Stanford news page", 0, 80, MUTED, 21, "center", 500);''')

# ---------- round 3: Claude's Cycles, cooler and cleaner ----------
# no paper box or rule; a bigger cube that slowly turns; dead ends linger as fading ghosts;
# when the loop closes a spark runs it once and a soft glow blooms; one label, plain words
R("const ISO_YAW = (s) => 0.64 + 0.14 * Math.sin((s - W.yet) * 0.58);", "const ISO_YAW = (s) => 0.50 + 0.21 * (s - W.yet);   // a slow, steady turn")
R("    : `rgba(29,27,23,${lerp(0.14, 0.08, darkMix)})`;", "    : `rgba(29,27,23,${opts.gridA ?? lerp(0.14, 0.08, darkMix)})`;")
R("  const [hx, hy] = headOfCycle3D(C1, u, 540, 1118, 162, ISO_YAW(s), ISO_PITCH, 0.54);", "  const [hx, hy] = headOfCycle3D(C1, u, PC.x, PC.y, PC.sc, ISO_YAW(s), ISO_PITCH, 0.54);")
_a = s.index("function drawProofPlate(s) {"); _b = s.index("// ---------- ACT 8")
s = s[:_a] + r'''const PC = { x: 540, y: 1100, sc: 196 };
function drawProofPlate(s) {
  const g = ctx();
  const yaw = ISO_YAW(s);
  g.save();
  g.translate(0, SHEET_Y(s) - 512);                      // the beat rises in from below

  g.font = 'bold 58px "Times New Roman", Times, Georgia, serif';   // set like the paper's own title
  g.fillStyle = INK; g.textAlign = "center"; g.textBaseline = "alphabetic";
  g.fillText("Claude’s Cycles", 540, 566);
  mono("Don Knuth · Feb 2026", 540, 608, MUTED, 23, "center", 400);

  const inBreath = s >= FAIL_END && s < LOOP[0];
  const tryIdx = s < FAIL_END ? failTryIndexAt(s) : (inBreath ? 30 : 31);
  const cycleP = s >= LOOP[0] ? clamp((s - LOOP[0]) / LOOP[1]) : 0;
  const doneTime = LOOP[0] + LOOP[1];
  const done = clamp((s - doneTime) / 0.30);
  const flashBoost = s >= doneTime ? clamp(1 - (s - doneTime) / 0.48) : 0;

  if (done > 0) {                                         // a soft bloom once the loop closes
    const gl = g.createRadialGradient(PC.x, PC.y, 20, PC.x, PC.y, 430);
    gl.addColorStop(0, `rgba(255,111,181,${0.17 * done})`); gl.addColorStop(1, "rgba(255,111,181,0)");
    g.fillStyle = gl; g.fillRect(0, PC.y - 470, 1080, 940);
  }

  const ghostA = s >= FAIL_START ? 1 - clamp((s - (LOOP[0] + 0.05)) / 0.35) : 0;
  if (ghostA > 0) {                                       // the search leaves faint trails of its dead ends
    for (let k = Math.max(1, tryIdx - 6); k < Math.min(tryIdx, 31); k++) {
      const age = tryIdx - k;
      drawCleanCycle3D(FAILS[k - 1], 1, PC.x, PC.y, PC.sc, yaw, ISO_PITCH, "rgba(29,27,23,1)", 3.0, 0.15 * (1 - age / 7) * ghostA, 0.54, false);
    }
  }
  const searching = s >= FAIL_START && tryIdx < 31 && !inBreath;
  drawCubeLattice3D(PC.x, PC.y, PC.sc, yaw, ISO_PITCH, {
    failPath: searching ? FAILS[tryIdx - 1] : null,
    cycleP, bowAmt: 0.54, onPaper: false, arrows: true, popRings: true, flashBoost, gridA: 0.08,
    sparkU: (s >= doneTime && s < doneTime + 1.25) ? (s - doneTime) / 1.25 : undefined
  });

  const sh = clamp((s - (doneTime - 0.08)) / 0.24);
  if (sh > 0) {
    g.save(); g.globalAlpha *= sh;
    g.translate(540, 714); g.scale(backOut(sh, 1.35), backOut(sh, 1.35));
    serif("“Shock! Shock!”", 0, 0, DEEP, 86, "center", true);
    g.restore();
  }

  let lbl = null, col = MUTED;
  if (s < FAIL_START) lbl = null;
  else if (inBreath) { lbl = "exploration 31"; col = DEEP; }
  else if (tryIdx < 31) lbl = `exploration ${tryIdx}  ·  dead end`;
  else if (done > 0.3) { lbl = "all 27 points, one loop"; col = DEEP; }
  else { lbl = `exploration 31  ·  ${Math.min(27, Math.floor(cycleP * 27) + 1)} / 27`; col = DEEP; }
  if (lbl) mono(lbl, 540, 1446, col, 30, "center", 600);
  g.restore();
}

''' + s[_b:]
