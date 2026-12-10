#!/usr/bin/env python3
"""Build brand/instagram/knuth.html = Gemini's gemini/knuth/knuth-gemini-v9.html (never edited) + our cleanups.
Rerunnable from scratch: python3 tools/knuth_from_gemini.py. When Gemini ships a newer version, point it there and fix any missing anchors."""
import re, sys
import os
IG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brand", "instagram")
s = open(f"{IG}/gemini/knuth/knuth-gemini-v9.html").read()
miss = []
def R(a, b, n=1):
    global s
    c = s.count(a)
    if c != n:
        miss.append((c, a[:90])); return
    s = s.replace(a, b)

R("<title>Help, I'm drowning · Tulip Labs (Gemini Cut v9 — Editorial Cinema Master)</title>",
  "<title>Help, I'm drowning · Tulip Labs (v5: built on Gemini's v9)</title>")
R('data-post="knuth-gemini-v9"', 'data-post="knuth"')
R("im.src = `art/cel-", "im.src = `art/knuth-g/cel-", 4)

# ---------- our GPT strips: the stamp and the small report envelopes ----------
R("const DESK_CELS   =", """// our GPT strips (art/knuth/, cut by tools/sheet_frames.py): the rubber stamp and small report envelopes
const SB = { env: [194, 559], stamp: [228, 528] };
const SPR = {}; Object.keys(SB).forEach((n) => { SPR[n] = [0, 1, 2, 3].map((k) => { const im = new Image(); im.src = `art/knuth/${n}${k}.png`; return im; }); });
function spr(n, k, bx, by, S = 1, rot = 0, a = 1) { const g = ctx(), im = SPR[n][k]; if (!im || !im.naturalWidth || a <= 0) return;
  g.save(); g.globalAlpha *= a; g.translate(bx, by); g.rotate(rot); g.scale(S, S); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = "high"; g.drawImage(im, -SB[n][0], -SB[n][1]); g.restore(); }
const DESK_CELS   =""")
R("DESK_CELS.concat(ENV_CELS, CHEQUE_CELS, AIR_CELS).map((im) => im.decode())",
  "DESK_CELS.concat(ENV_CELS, CHEQUE_CELS, AIR_CELS, Object.values(SPR).flat()).map((im) => im.decode())")

# ---------- true labels ----------
R('mono("VOL. 1  ·  p. 142  ·  FIRST FINDER ERROR REPORT", 540, 1020, VERM, 22, "center", 600);',
  'mono("one reader\\u2019s error report", 540, 1020, VERM, 25, "center", 600);')
# cheques: no invented years
R("""          mono(yr, cx, yy + 106, MUTED, 22, "center", 500);
""", "")
R("""        mono("1994", 540, cy + 148, MUTED, 22, "center", 500);
""", "")
R("""        mono("0x100 cents  =  256¢", 540, cy + 216, MUTED, 23, "center", 500);
        mono("= $2.56", 540, cy + 282, DEEP, 70, "center", 700);
        mono("at his (fictional) Bank of San Serriffe", 540, cy + 328, MUTED, 25, "center", 400);""",
"""        mono("0x$1.00 = 0x100 cents = 256 cents", 540, cy + 220, INK, 29, "center", 600);
        mono("= $2.56", 540, cy + 286, DEEP, 70, "center", 700);
        mono("from his own (fictional) Bank of San Serriffe", 540, cy + 324, MUTED, 23, "center", 400);""")
# no unsourced "17": 91 and 200+ carry the beat, bigger
R("""      drawRollingCount(235, 935, `${n17}`, "errors", backOut(c17), c17 * fadeForNotice, clamp((s - (W.ai + 1.06)) / 0.55));
      drawRollingCount(540, 875, `${n91}`, "errors", backOut(c91), c91 * fadeForNotice, clamp((s - (W.email + 0.84)) / 0.55));
      drawRollingCount(835, 815, str200, "errors", backOut(c200), c200 * fadeForNotice, clamp((s - (W.another + 0.52)) / 0.55));""",
"""      const n91b = Math.max(1, Math.round(lerp(1, 91, easeOut(c91))));
      drawRollingCount(330, 875, `${n91b}`, "errors", 1.35 * backOut(c91), c91 * fadeForNotice, clamp((s - (W.email + 0.84)) / 0.55));
      drawRollingCount(760, 830, str200, "errors", 1.35 * backOut(c200), c200 * fadeForNotice, clamp((s - (W.another + 0.52)) / 0.55));""")
R("  [W.ai + 1.06, 4.5],     // 17 impact (16.07s)\n", "")
R("  [W.ai + 0.80, 0.55, 508, 1078, 1.05, easeOut],     // Lean left onto \"17\"\n", "")
R("  [W.email + 0.65, 0.50, 540, 1068, 1.07, easeOut],  // Whip center onto \"91\"",
  "  [W.email + 0.65, 0.50, 470, 1068, 1.06, easeOut],  // lean onto \"91\"")
R("  [W.another + 0.38, 0.55, 566, 1062, 1.03, easeOut],// Whip right onto \"200+\"",
  "  [W.another + 0.38, 0.55, 600, 1062, 1.05, easeOut],// then onto \"200+\"")
# paper credit: month only
R('mono("Don Knuth · Stanford · 28 Feb 2026", 540, 626, MUTED, 23, "center", 400);',
  'mono("Don Knuth · Stanford · Feb 2026", 540, 626, MUTED, 23, "center", 400);')
R('posed by Filip Stappers · odd sizes solved;<br>the even case stayed open',
  'Filip Stappers put it to Claude · odd sizes solved;<br>the even case stayed open')

# ---------- the exercise page: honest, readable, physical ----------
R('''  "Given X[1], X[2], …, X[n], locate max:",
  "M1. Set j ← n, k ← n, m ← X[n].",      // line 2 -> ERR 0
  "M2. If j = 0, stop; m is largest.",
  "M3. If X[j] ≤ m, go to step M5.",
  "M4. Set k ← j, m ← X[k + 1].",         // line 5 -> ERR 1
  "M5. Decrease j by 1; go to M2.",
  "Exercise 4.2.10: Average updates:",
  "  H_n = ln(n) + 0.57721 + O(1/n).",    // line 8 -> ERR 2
  "Answer: Use generating function G(z)",
  "  A_n = A_{n-1} + 1 / (n + 1)."        // line 10 -> RARE NEW FIND!''',
'''  "Given X[1], …, X[n], find the largest.",
  "M1. Set j ← n, k ← n, m ← X[n].",      // planted: k starts at n − 1
  "M2. If k = 0, stop; m is largest.",
  "M3. If X[k] ≤ m, go to step M5.",
  "M4. Set j ← k, m ← X[k + 1].",         // planted: m ← X[k]
  "M5. Decrease k by 1; go to M2.",
  "Exercise: how often does m change?",
  "  H_n = ln(n) − 0.57721 + O(1/n).",    // planted: it's + γ
  "Answer: on average A_n = H_n − 1,",
  "  so A_n = A_{n−1} + 1/(n + 1)."       // planted: it's + 1/n (the rare new find)''')
R('mono("THE ART OF COMPUTER PROGRAMMING", PG.x + 44, PG.y + 50, MUTED, 20, "left", 500);\n  mono("§ 4.2 · p. 142", PG.x + PG.w - 44, PG.y + 50, MUTED, 20, "right", 500);',
  'mono("A TOY PAGE · IN THE STYLE OF TAOCP", PG.x + 44, PG.y + 50, MUTED, 21, "left", 500);\n  mono("4 planted errors", PG.x + PG.w - 44, PG.y + 50, MUTED, 21, "right", 500);')
R("const divX = PG.x + 548;", "const divX = PG.x + 606;")
R('''  g.strokeStyle = "rgba(29,27,23,0.12)";
  g.setLineDash([4, 6]);
  g.beginPath(); g.moveTo(divX, PG.y + 86); g.lineTo(divX, PG.y + PG.h - 70); g.stroke();
  g.setLineDash([]);
''', "")
R('g.font = `${isErr || isRare ? 600 : 400} 19px "IBM Plex Mono"`;', 'g.font = `${isErr || isRare ? 600 : 400} 22px "IBM Plex Mono"`;')
R('''  const OVAL_SPECS = {
    2: { cx: PG.x + 266, rx: 224 },
    5: { cx: PG.x + 244, rx: 204 },
    8: { cx: PG.x + 274, rx: 218 }
  };''', '''  const OVAL_SPECS = {};                                       // each circle hugs its own line
  g.font = '600 22px "IBM Plex Mono"';
  ERR_LINES.concat([RARE_LINE]).forEach((l) => { const w = g.measureText(PAGE_LINES[l]).width; OVAL_SPECS[l] = { cx: PG.x + 64 + w / 2, rx: w / 2 + 22 }; });''')
R("drawHandOval(PG.x + 260, yy, 208, 25, DEEP, rareLanded, 4.6);",
  "drawHandOval(OVAL_SPECS[RARE_LINE].cx, yy, OVAL_SPECS[RARE_LINE].rx, 25, DEEP, rareLanded, 4.6);")
# repeats = real little envelopes piling up, not chips
R('''    for (let i = 0; i < cnt; i++) {
      const cx = barX + i * (chipW + chipGap);
      const isLast = i === cnt - 1;
      const bounce = isLast ? p * 6 : 0;
      g.fillStyle = i === 0 ? TEAL : (isLast && p > 0.15 ? "#b5ac9c" : "#cfc7b8");
      g.beginPath();
      const ch = (i === 0 ? 30 : 24) + bounce;
      g.roundRect(cx, yy - ch / 2, i === 0 ? chipW + 2 : chipW, ch, 3);
      g.fill();
    }''', '''    const shown = Math.min(cnt, 9);
    for (let i = shown - 1; i >= 0; i--) {                     // the first report in front, the repeats piling behind it
      const bounce = (i === shown - 1) ? p * 5 : 0;
      spr("env", 0, barX + 26 + i * 20, yy + 16 - bounce, 0.105, ((i * 7) % 5 - 2) * 0.035, 1);
    }''')
R("const slotX = divX + 30 + Math.min(15, landedCount[ev.line]) * 14.5;",
  "const slotX = divX + 50 + Math.min(8, landedCount[ev.line]) * 20;")
R("const legA = clamp((s - (W.most + 0.45)) / 0.35);", "const legA = 0;   // no legend: the envelopes explain themselves")
R('''    g.save();
    g.globalAlpha *= rareLanded;
    const badgeSc = backOut(clamp(rareHitAge / 0.28), 1.3);
    g.translate(divX + 96, yy);
    g.scale(badgeSc, badgeSc);
    g.fillStyle = DEEP;
    g.beginPath(); g.roundRect(-72, -18, 144, 36, 5); g.fill();
    mono("NEW · 1st", 0, 7, "#fff", 21, "center", 700);
    g.restore();''', '''    g.save();
    g.globalAlpha *= rareLanded;
    const badgeSc = backOut(clamp(rareHitAge / 0.28), 1.3);
    g.translate(divX + 40, yy);
    g.scale(badgeSc, badgeSc);
    spr("env", 1, 10, 18, 0.12, -0.05);
    serif("new!", 52, 12, DEEP, 46, "left", true);
    g.restore();''')
R("g.arc(divX + 96, yy, 24 + easeOut(rp) * 78, 0, Math.PI * 2);", "g.arc(divX + 50, yy, 24 + easeOut(rp) * 78, 0, Math.PI * 2);")
# the stamp: ink mark only, one border; our stamp sprite cocks above the page and slams
R('''    g.fillStyle = "rgba(251,248,241,0.96)";
    g.fillRect(-348, -108, 696, 216);
    g.strokeStyle = VERM;
    g.lineWidth = 6.5;
    g.strokeRect(-348, -108, 696, 216);
    g.lineWidth = 2.2;
    g.strokeRect(-334, -94, 668, 188);''', '''    g.fillStyle = "rgba(251,248,241,0.72)";
    g.fillRect(-348, -108, 696, 216);
    g.strokeStyle = VERM;
    g.lineWidth = 6.5;
    g.strokeRect(-348, -108, 696, 216);''')
R('''    g.restore();
  }

  g.restore();
}

// ---------- ACT 7''', '''    g.restore();
  }
  { // the rubber stamp itself: cocked above the page while the line builds, slam on the hit, lifts away
    const cock = easeOut(clamp((s - (STAMP_HIT - 0.62)) / 0.30));
    const lift = easeInOut(clamp((s - (STAMP_HIT + 0.07)) / 0.30));
    if (cock > 0 && lift < 1) {
      const hover = s < STAMP_HIT - 0.07 ? -150 - 8 * Math.sin(s * 9) : lerp(-150, 0, easeOutQuart(clamp((s - (STAMP_HIT - 0.07)) / 0.07)));
      const k = s < STAMP_HIT - 0.07 ? 0 : s < STAMP_HIT + 0.06 ? 2 : 1;
      const yy = PG.y + PG.h * 0.49 + 120 + hover - lift * 420 + (1 - cock) * -90;
      spr("stamp", k, PG.x + PG.w * 0.5 + 10 + lift * 260, yy, 0.98, -0.05 + lift * 0.3, cock * (1 - lift));
    }
  }

  g.restore();
}

// ---------- ACT 7''')
# the page leaves before Claude's paper rises (no bleed under the plate)
R("const pageA = win(s, W.sampled - 0.16, W.yet + 0.42, 0.22, 0.26);", "const pageA = win(s, W.sampled - 0.16, W.yet + 0.30, 0.22, 0.22);")

# ---------- climax split: fuller, no divider, honest label ----------
R("drawCel(DESK_CELS[loopIdx], lx, 1222, 468, 1);", "drawCel(DESK_CELS[loopIdx], lx, 1222, 520, 1);")
R('''      mono("× 1,000", lx, 1340, INK, 46, "center", 700);
      mono("same error", lx, 1384, MUTED, 27, "center", 500);''', '''      mono("the same errors,", lx, 1342, INK, 32, "center", 600);
      mono("again and again", lx, 1384, MUTED, 27, "center", 500);''')
R("  const divA = climaxIn * pRight * 0.22 * (1 - clamp(darkP * 1.8));", "  const divA = 0;   // no divider line")

# ---------- dark ending: only the loop, no grey lattice, no colophon rule ----------
R('''  g.save();
  g.strokeStyle = gridCol;
  g.lineWidth = 1.6;''', '''  if (!(opts.bareMix > 0.99)) {
  g.save();
  g.globalAlpha *= 1 - (opts.bareMix || 0);
  g.strokeStyle = gridCol;
  g.lineWidth = 1.6;''')
R('''    if (k < 2) { const q = proj3D([i, j, k + 1], cx, cy, scale, yaw, pitch); g.beginPath(); g.moveTo(p.x, p.y); g.lineTo(q.x, q.y); g.stroke(); }
  }
  g.restore();''', '''    if (k < 2) { const q = proj3D([i, j, k + 1], cx, cy, scale, yaw, pitch); g.beginPath(); g.moveTo(p.x, p.y); g.lineTo(q.x, q.y); g.stroke(); }
  }
  g.restore(); }''')
R('''    darkMix: darkP,
    cycleP: 1,
    bowAmt: lerp(0.54, 0.56, darkP),
    arrows: true,
    sparkU''', '''    darkMix: darkP, bareMix: darkP,
    cycleP: 1,
    bowAmt: lerp(0.54, 0.56, darkP),
    arrows: true,
    sparkU''')
R("    const markA = smooth((s - (W.end + 1.05)) / 0.65);", "    const markA = 0;   // no colophon rule")

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "knuth_from_gemini_round2.py")).read())
R("const DUR = 42.2;", "const DUR = 42.25;   // 1015 frames at 24 fps, exactly")
open(f"{IG}/knuth.html", "w").write(s)
print("missing:", *miss, sep="\n  ") if miss else print("all edits applied")
