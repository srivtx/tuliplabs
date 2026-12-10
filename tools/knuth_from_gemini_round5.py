# round 5, item 2: "a badge of honour", made literal and calm.
# (v6 first tried three gold picture frames from a new GPT strip, art/knuth/frame0-3; the owner found them odd: loud yellow,
# hanging on no wall, three things at once. Kept in art/ but unused.)
# Now: one big cheque; on the words "a badge of honour" a pink prize rosette (our v4 strip, art/knuth/chq3) drops and pins
# onto its corner with a pop, and the cheque gleams once. chq canvas 603x447, base (248, 441); rosette centre ~ (245, 230).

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
""", """      const pinT = W.b2 + 0.05;                   // the rosette lands on the words "a badge of honour"
      const reT = s - (pinT + 0.02), regleam = reT >= 0 && reT < 0.6;
      const cqIdx2 = regleam ? (reT < 0.16 ? 1 : reT < 0.36 ? 2 : 3) : cqIdx;
      drawCelCentered(CHEQUE_CELS[cqIdx2], 540, cy, cw, 0, (1 - cqOut), unfoldSx, 1);
      { const p = clamp((s - (pinT - 0.30)) / 0.30);
        if (p > 0 && cqOut < 0.995) {
          const rx = 540 - cw * 0.40, ry = cy - cw * 0.19;           // the cheque's empty top-left corner (the stamp is top-right)
          const S = 0.44 * (s < pinT ? 1.15 : lerp(1.18, 1, backOut(clamp((s - pinT) / 0.22), 1.6)));
          const yy = lerp(ry - 260, ry, p * p), rot = lerp(0.35, -0.12, p);
          g.save(); g.translate(rx, yy); g.rotate(rot); spr("chq", 3, 3 * S, 211 * S, S, 0, clamp(p * 3) * (1 - cqOut)); g.restore();
        }
      }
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
R("      [W.badge + 0.5, [760, 626]],", "      [W.badge + 0.5, [985, 545]],")       # the bee perches clear of the rosette
