# round 5, item 2: "a badge of honour" = the cheques framed and hung on the wall (people frame his cheques rather than
# cash them). A new GPT strip, art/knuth/frame0-3 (cut by tools/sheet_frames.py ... frame 4 1 sheet): a gold frame on a
# pink nail; still, swung left, swung right, glint. Inner opening centre is at (268, 262) in the 540x438 canvas; base (266, 432).

R("const SB = { env: [194, 559], stamp: [228, 528], fat: [212, 563], scroll: [253, 552] };",
  "const SB = { env: [194, 559], stamp: [228, 528], fat: [212, 563], scroll: [253, 552], frame: [266, 432] };")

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
""", """      const swing = (t0) => {                    // a frame that lands on its nail swings left, right, left, right, then settles
        const u = s - t0; if (u < 0 || u > 0.62) return [0, 0];
        const k = [1, 2, 1, 2, 0][Math.min(4, Math.floor(u / 0.125))]; return [k, k === 1 ? -0.09 : k === 2 ? 0.09 : 0];
      };
      if (bd > 0.01) {                            // two more framed cheques drop onto their nails, left then right
        [[176, 0.70], [904, 0.95]].forEach(([tx, delay]) => {
          const t0 = W.badge + delay, p = easeOut(clamp((s - (t0 - 0.30)) / 0.30));
          if (p <= 0) return;
          const S = 0.66, yy = lerp(640, 812, p) - cqOut * 360, a = clamp(p * 2) * (1 - cqOut), [k, r] = swing(t0);
          drawCelCentered(CHEQUE_CELS[3], tx, yy, 186, r, a);
          spr("frame", k, tx - 2 * S, yy + 170 * S, S, 0, a);
        });
      }

      drawCelCentered(CHEQUE_CELS[cqIdx], 540, cy, cw, 0, (1 - cqOut), unfoldSx, 1);
      if (bd > 0.01) {                            // the hero cheque settles into a gold frame, which catches the light once
        const S = lerp(1.22, 1.08, easeOut(bd)), hk = (s > W.badge + 1.35 && s < W.badge + 1.65) ? 3 : 0;
        spr("frame", hk, 540 - 2 * S, cy + 170 * S, S, 0, bd * bd * (1 - cqOut));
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
R("      const cw = lerp(heroW, 408, bd);", "      const cw = lerp(heroW, 302, bd);")
R("      [W.badge + 0.5, [760, 626]],", "      [W.badge + 0.5, [985, 545]],")   # the bee perches clear of the frames
