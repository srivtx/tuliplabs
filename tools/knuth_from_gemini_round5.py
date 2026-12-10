# round 5, item 2: "a badge of honour", made literal and calm.
# (v6 first tried three gold picture frames from a new GPT strip, art/knuth/frame0-3; the owner found them odd: loud yellow,
# hanging on no wall, three things at once. Kept in art/ but unused.)
# Then a rosette pinned on the cheque; the owner: "it already rotates and blinks, why add this?" So: just the one cheque,
# which flips in and gleams (Gemini's cels). No side cheques, no frames, no rosette.

R("const SB = { env: [194, 559], stamp: [228, 528], fat: [212, 563], scroll: [253, 552] };",
  "const SB = { env: [194, 559], stamp: [228, 528], fat: [212, 563], scroll: [253, 552], chq: [248, 441] };")

R("""      if (bd > 0.01) {
        [[186, -0.045, 0.36, "1978"], [894, 0.045, 0.64, "2011"]].forEach(([tx, rot, delay, yr]) => {
          const p = easeOut(clamp((s - (W.badge + delay)) / 0.42));
          if (p <= 0) return;
          const cx = lerp(tx < 540 ? -240 : 1320, tx, p);
          const yy = 824 - cqOut * 360;
          drawCelCentered(CHEQUE_CELS[3], cx, yy, 264, rot, p * (1 - cqOut));
          g.save(); g.globalAlpha *= p * (1 - cqOut);
          g.fillStyle = "rgba(29,27,23,0.22)";
          g.beginPath(); g.arc(cx + 2, yy - 28, 6.2, 0, Math.PI * 2); g.fill();
          g.fillStyle = DEEP;
          g.beginPath(); g.arc(cx, yy - 30, 5.8, 0, Math.PI * 2); g.fill();
          g.fillStyle = "#fff";
          g.beginPath(); g.arc(cx - 1.5, yy - 31.5, 1.9, 0, Math.PI * 2); g.fill();
          g.restore();
        });
      }

      drawCelCentered(CHEQUE_CELS[cqIdx], 540, cy, cw, 0, (1 - cqOut), unfoldSx, 1);
""", """      drawCelCentered(CHEQUE_CELS[cqIdx], 540, cy, cw, 0, (1 - cqOut), unfoldSx, 1);   // one cheque: it already flips and gleams
""")
R("""      if (bd > 0.5) {
        const ma = (bd - 0.5) * 2 * (1 - cqOut);
        g.save(); g.globalAlpha *= ma;
        g.fillStyle = "rgba(29,27,23,0.22)";
        g.beginPath(); g.arc(542, cy - 46, 7.2, 0, Math.PI * 2); g.fill();
        g.fillStyle = DEEP;
        g.beginPath(); g.arc(540, cy - 48, 6.8, 0, Math.PI * 2); g.fill();
        g.fillStyle = "#fff";
        g.beginPath(); g.arc(538.2, cy - 49.8, 2.2, 0, Math.PI * 2); g.fill();
        g.restore();
      }
""", "")
R("      const cw = lerp(heroW, 408, bd);", "      const cw = lerp(heroW, 620, bd);")   # the cheque stays big: it is the only thing on stage
R("      [W.badge + 0.5, [760, 626]],", "      [W.badge + 0.5, [985, 545]],")       # the bee perches clear of the cheque
R("      const n200 = Math.round(lerp(91, 200, easeOut(c200)));", "      const n200 = Math.round(lerp(1, 200, easeOut(c200)));")   # it counted up from 91, so '91' flashed where 200+ lands

# ---------- round 6: ChatGPT director head-to-head vs Gemini v9 (ours 8.1, Gemini 8.6); the cheap 'remove' fixes ----------
# half the flying letters in the AI flood, so the bursting 91 envelope and the 200+ printout carry the beat
R("  for (let k = 0; k < 32; k++) {\n    const u = k / 32;", "  for (let k = 0; k < 16; k++) {\n    const u = k / 16;")
# the tight opening shot is shorter, so the 'Help, I'm drowning!' note is readable sooner
R("  [0.62, 2.10, 540, 1080, 1.00, easeInOut],          // then pull back to the whole drowning desk", "  [0.42, 1.55, 540, 1080, 1.00, easeInOut],          // then pull back to the whole drowning desk")
R("easeOut(clamp((s - 2.35) / 0.45)), 1, out * -0.04, ulP);", "easeOut(clamp((s - 1.75) / 0.40)), 1, out * -0.04, ulP);")
R("      [2.5, [832, 622]],", "      [2.0, [832, 622]],")
# the climax: the heap recedes further, so the one pink answer dominates
R("  const dimLeft = lerp(1.0, 0.56, pRight);", "  const dimLeft = lerp(1.0, 0.38, pRight);")
