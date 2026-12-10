# round 4 (owner: "yes, do all seven"): exec'd after round 3
# (1 a falling letter in the hook and 3 pink sparkle stamps on the AI flood were tried and removed on the owner's call:
#  the letter didn't match Gemini's cel style, and the sparkles made the falling mail messy)
# 4 91 and 200+ become things: one fat envelope bursting, one printout unrolling (our v4 strips)
# 5 the climax sits bigger and higher, filling the frame under the line

R("const SB = { env: [194, 559], stamp: [228, 528] };", "const SB = { env: [194, 559], stamp: [228, 528], fat: [212, 563], scroll: [253, 552] };")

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
R("      [W.ai + 0.3, [895, 596]],", "      [W.ai + 0.3, [985, 470]],")
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "knuth_from_gemini_round5.py")).read())
