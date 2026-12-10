# round 4 (owner: "yes, do all seven"): exec'd after round 3
# 1 the hook opens tight on one letter landing on the pile, then pulls back to the drowning desk
# 3 "then readers got AI": the flood's letters carry a small pink sparkle stamp
# 4 91 and 200+ become things: one fat envelope bursting, one printout unrolling (our v4 strips)
# 5 the climax sits bigger and higher, filling the frame under the line

# ---- 1. the hook ----
R("const SB = { env: [194, 559], stamp: [228, 528] };", "const SB = { env: [194, 559], stamp: [228, 528], fat: [212, 563], scroll: [253, 552] };")
R("  [-1, 0, 540, 1005, 1.30],                          // Frame 0: In-medias-res crisp macro on notice + pile!\n  [0.25, 2.25, 540, 1080, 1.00, easeInOut],          // Smooth macro-to-wide dolly-out!",
  "  [-1, 0, 596, 1030, 2.30],                          // frame 0: tight on one letter falling onto the pile\n  [0.62, 2.10, 540, 1080, 1.00, easeInOut],          // then pull back to the whole drowning desk")
R("  [0.08, 4.5],            // Frame 0 envelope slap!", "  [0.32, 4.5],            // the first letter lands")
R("      drawNewsNotice(540, lerp(780, 495, out), s, 1 - out, 1, out * -0.04, ulP);",
  "      drawNewsNotice(540, lerp(780, 495, out), s, (1 - out) * easeOut(clamp((s - 2.35) / 0.45)), 1, out * -0.04, ulP);   // the note appears once we have pulled back")
R("    // ACT 1 Hook Notice", """    { // the first letter: falls, lands with a squash, then lies on the pile until the rewind blows it away
      const fall = clamp(s / 0.32), land = s - 0.32, gone = clamp((s - (W.fifty - 0.45)) / 0.3);
      if (gone < 1) {
        const yy = lerp(905, 1100, fall * fall), sq = land > 0 && land < 0.16 ? Math.sin(land / 0.16 * Math.PI) * 0.12 : 0;
        g.save(); g.translate(598, yy); g.rotate(lerp(-0.32, 0.10, fall)); g.scale(1 + sq, 1 - sq);
        spr("env", 0, 0, 0, 0.30, 0, 1 - gone); g.restore();
      }
    }
    // ACT 1 Hook Notice""")

# ---- 3. AI-sent letters carry a sparkle stamp ----
R("""    const cel = (p.pose < 2) ? (Math.floor(s * 6.0 + p.phase) % 2) : p.pose;
    drawCelCentered(AIR_CELS[cel], px, py, p.w, rot, a);""", """    const cel = (p.pose < 2) ? (Math.floor(s * 6.0 + p.phase) % 2) : p.pose;
    drawCelCentered(AIR_CELS[cel], px, py, p.w, rot, a);
    if (list === AIR_FLOOD) {                    // written with AI: a small pink pixel sparkle stamped on the corner
      g.save(); g.globalAlpha *= a; g.translate(px, py); g.rotate(rot); g.translate(p.w * 0.26, -p.w * 0.16);
      const tw = 1 + 0.18 * Math.sin(s * 9 + p.phase), q = Math.max(3, p.w / 17) * tw;
      g.fillStyle = INK; [[0, -3], [0, -2], [0, 2], [0, 3], [-3, 0], [-2, 0], [2, 0], [3, 0]].forEach(([i, j]) => g.fillRect((i - 0.5) * q - q * 0.25, (j - 0.5) * q - q * 0.25, q * 1.5, q * 1.5));
      g.fillStyle = PINK; [[0, -2], [0, -1], [0, 1], [0, 2], [-2, 0], [-1, 0], [1, 0], [2, 0], [0, 0], [-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([i, j]) => { if (Math.abs(i) + Math.abs(j) <= 2) g.fillRect((i - 0.5) * q, (j - 0.5) * q, q, q); });
      g.fillStyle = "#fff"; g.fillRect(-0.5 * q, -0.5 * q, q, q);
      g.restore();
    }""")
_air_first = s.count("list === AIR_FLOOD")

# ---- 4. the counts become things ----
R("""      const n91b = Math.max(1, Math.round(lerp(1, 91, easeOut(c91))));
      drawRollingCount(330, 875, `${n91b}`, "errors", 1.35 * backOut(c91), c91 * fadeForNotice, 0);
      drawRollingCount(760, 830, str200, "errors", 1.35 * backOut(c200), c200 * fadeForNotice, 0);""",
"""      { // one email: a fat envelope flies in, swells, and bursts with 91 marked-up pages
        const T = [W.email + 0.42, W.email + 0.70, W.email + 0.84, W.another + 0.10];
        let k = -1; T.forEach((t, i) => { if (s >= t) k = i; });
        if (k >= 0) { const p = easeOut(clamp((s - T[0]) / 0.34)), sh = k === 2 ? Math.sin(s * 70) * 4 : 0, u = s - T[k], q = u < 0.14 ? 1 + 0.07 * Math.sin(u / 0.14 * Math.PI) : 1;
          g.save(); g.translate(lerp(150, 300, p) + sh, lerp(800, 1046, p)); g.scale(q, 1 / q); spr("fat", k, 0, 0, 0.62, lerp(-0.4, 0, p), fadeForNotice); g.restore();
          const la = clamp((s - (W.email + 0.70)) / 0.25) * fadeForNotice;
          if (la > 0) { g.save(); g.globalAlpha *= la; mono(`${n91}`, 300, 572, DEEP, 96, "center", 700); mono("errors", 300, 614, MUTED, 28, "center", 500); g.restore(); } }
      }
      { // another: a printout unrolls past 200 errors
        const T = [W.another + 0.30, W.another + 0.52, W.another + 0.80, W.another + 1.10];
        let k = -1; T.forEach((t, i) => { if (s >= t) k = i; });
        if (k >= 0) { const u = s - T[k], q = u < 0.14 ? 1 + 0.06 * Math.sin(u / 0.14 * Math.PI) : 1;
          g.save(); g.translate(770, 690 + 552 * 0.62); g.scale(q, 1 / q); spr("scroll", k, 0, 0, 0.62, 0, fadeForNotice); g.restore();
          const la = clamp((s - (W.another + 0.40)) / 0.25) * fadeForNotice;
          if (la > 0) { g.save(); g.globalAlpha *= la; mono(str200, 770, 572, INK, 96, "center", 700); mono("errors", 770, 614, MUTED, 28, "center", 500); g.restore(); } }
      }""")
R("      const n91 = Math.max(17, Math.round(lerp(17, 91, easeOut(c91))));", "      const n91 = Math.max(1, Math.round(lerp(1, 91, easeOut(c91))));")

# ---- 5. the climax: bigger, higher, filling the frame ----
R("    const lx = lerp(540, 285, easeInOut(pRight)) - darkP * 55;", "    const lx = lerp(540, 312, easeInOut(pRight)) - darkP * 55;")
R("      ctx().fillRect(lx - 210, 1212, 420, 7);", "      ctx().fillRect(lx - 262, 1180, 524, 8);")
R("drawCel(DESK_CELS[loopIdx], lx, 1222, 520, 1);", "drawCel(DESK_CELS[loopIdx], lx, 1190, 600, 1);")
R('''      mono("the same errors,", lx, 1342, INK, 32, "center", 600);
      mono("again and again", lx, 1384, MUTED, 27, "center", 500);''', '''      mono("the same errors,", lx, 1300, INK, 32, "center", 600);
      mono("again and again", lx, 1342, MUTED, 27, "center", 500);''')
R("  const cubeX = lerp(lerp(830, 775, pRight), 540, darkP);", "  const cubeX = lerp(lerp(840, 790, pRight), 540, darkP);")
R("  const cubeY = lerp(1080, 960, darkP);", "  const cubeY = lerp(996, 960, darkP);")
R("  const cubeSc = lerp(0.50, 0.62, darkP);", "  const cubeSc = 0.62;")
R('    mono("the first new idea", cubeX, 1342, DEEP, 32, "center", 700);', '    mono("the first new idea", cubeX, 1300, DEEP, 32, "center", 700);')
R("775, 815", "790, 690", 3)

# the bee flies in once the camera has pulled back (it sat in the caption at frame 0), and keeps clear of "200+"
R("      [0, [832, 622]],", "      [0, [1250, 900]],\n      [2.5, [832, 622]],")
R("      [W.ai + 0.3, [895, 596]],", "      [W.ai + 0.3, [985, 470]],")
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "knuth_from_gemini_round5.py")).read())
