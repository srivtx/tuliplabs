/* Home-page extras, each one small and switchable while we decide (the picker can replay them):
   1. the tulip logo blooms on load, frame by frame, on its own 7 × 7 pixel grid
   2. a pixel bee flies in once, lands on the film's screen like the bee in the film, and leaves
   3. keycap sounds, made in the browser with Web Audio; off until you turn them on in the menu */
(() => {
  const REDUCED = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const $ = (s) => document.querySelector(s);
  const once = (k) => { try { if (sessionStorage.getItem(k)) return false; sessionStorage.setItem(k, "1"); } catch (e) {} return true; };

  /* ---------------- 1. the logo blooms ----------------
     Thirteen hand-made frames at 11 fps: a seed, the stem, two leaves unrolling, a bud that swells,
     then the petals open around the yellow heart and it lands on the logo exactly. */
  const C = { p: "#ff6fb5", d: "#d23f87", y: "#ffd21f", g: "#3faa52", G: "#24803c", s: "#8a5a3b" };
  const LEAF = ["g..G..g", "gg.G.gg", ".ggGgg."];
  const F = [
    [".......", ".......", ".......", ".......", ".......", ".......", "...s..."],
    [".......", ".......", ".......", ".......", ".......", ".......", "...G..."],
    [".......", ".......", ".......", ".......", ".......", "...G...", "...G..."],
    [".......", ".......", ".......", ".......", "...G...", "...G...", "..gGg.."],
    [".......", ".......", ".......", ".......", "...G...", ".g.G.g.", ".ggGgg."],
    [".......", ".......", ".......", ".......", ...LEAF],
    [".......", ".......", ".......", "...p...", ...LEAF],
    [".......", ".......", "...p...", "..ppp..", ...LEAF],
    [".......", "...p...", "..ppp..", "..ppp..", ...LEAF],
    ["...p...", "..ddd..", "..ppp..", ".ppppp.", ...LEAF],
    ["...p...", ".pdpdp.", ".pyyyp.", ".ppypp.", ...LEAF],
    [".p.p.p.", "ppdpdpp", "ppyyypp", ".ppypp.", ...LEAF],
  ];
  const HOLD = [2, 1, 1, 1, 1, 2, 1, 1, 2, 3, 2, 1]; // frames a picture stays, at 11 fps
  function bloom(force) {
    const logo = $(".top .logo");
    if (!logo || REDUCED || (!force && !once("tl-bloom"))) return;
    logo.querySelector(".bloom")?.remove();
    const cv = document.createElement("canvas"); cv.className = "bloom"; cv.width = 7; cv.height = 7;
    const x = cv.getContext("2d");
    logo.appendChild(cv); logo.classList.add("blooming");
    const seq = F.flatMap((f, i) => Array(HOLD[i]).fill(f));
    let i = 0;
    const draw = (f) => { x.clearRect(0, 0, 7, 7); f.forEach((row, y) => [...row].forEach((c, k) => { if (c !== ".") { x.fillStyle = C[c]; x.fillRect(k, y, 1, 1); } })); };
    const tick = setInterval(() => {
      if (i >= seq.length) { clearInterval(tick); logo.classList.remove("blooming"); cv.remove(); return; }
      draw(seq[i++]);
    }, 1000 / 11);
    draw(seq[0]);
  }

  /* ---------------- 3. sound (before the bee, which buzzes) ---------------- */
  const SKEY = "tl-sound";
  let ac = null, out = null, noise = null;
  const soundOn = () => { try { return localStorage.getItem(SKEY) === "on"; } catch (e) { return false; } };
  function ctx() {
    if (ac) return ac;
    const A = window.AudioContext || window.webkitAudioContext; if (!A) return null;
    ac = new A(); out = ac.createGain(); out.gain.value = 0.5; out.connect(ac.destination);
    noise = ac.createBuffer(1, ac.sampleRate * 0.1, ac.sampleRate);
    const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    return ac;
  }
  // a keycap: a short tick of filtered noise (the switch) over a falling triangle (the cap hitting the board)
  function click(p = 1, soft = false) {
    if (!soundOn() || !ctx()) return;
    if (ac.state === "suspended") ac.resume();
    const t = ac.currentTime, v = soft ? 0.45 : 1;
    const o = ac.createOscillator(), g = ac.createGain();
    o.type = "triangle"; o.frequency.setValueAtTime(240 * p, t); o.frequency.exponentialRampToValueAtTime(85 * p, t + 0.06);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.32 * v, t + 0.004); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.09);
    o.connect(g).connect(out); o.start(t); o.stop(t + 0.1);
    const n = ac.createBufferSource(), f = ac.createBiquadFilter(), g2 = ac.createGain();
    n.buffer = noise; f.type = "bandpass"; f.frequency.value = 2900 * p; f.Q.value = 1.4;
    g2.gain.setValueAtTime(0.22 * v, t); g2.gain.exponentialRampToValueAtTime(0.0001, t + 0.03);
    n.connect(f).connect(g2).connect(out); n.start(t); n.stop(t + 0.05);
  }
  // two soft notes when sound is turned on, so you know it worked
  function chime() {
    if (!ctx()) return; ac.resume();
    [[659.3, 0], [987.8, 0.09]].forEach(([fq, d]) => {
      const t = ac.currentTime + d, o = ac.createOscillator(), g = ac.createGain();
      o.type = "sine"; o.frequency.value = fq;
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.16, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + 0.5);
      o.connect(g).connect(out); o.start(t); o.stop(t + 0.55);
    });
  }
  // the bee: a quiet buzz whose loudness follows how fast it flies
  function buzz() {
    if (!soundOn() || !ctx()) return null;
    ac.resume();
    const o = ac.createOscillator(), lfo = ac.createOscillator(), lg = ac.createGain(), f = ac.createBiquadFilter(), g = ac.createGain();
    o.type = "sawtooth"; o.frequency.value = 205; lfo.frequency.value = 38; lg.gain.value = 14;
    lfo.connect(lg).connect(o.frequency); f.type = "lowpass"; f.frequency.value = 900; g.gain.value = 0;
    o.connect(f).connect(g).connect(out); o.start(); lfo.start();
    return { set: (v) => g.gain.setTargetAtTime(0.06 * v, ac.currentTime, 0.05), stop: () => { g.gain.setTargetAtTime(0, ac.currentTime, 0.06); setTimeout(() => { o.stop(); lfo.stop(); }, 400); } };
  }
  const KEYS = [[".btn.go", 0.9], [".btn", 1.05], [".labs-key", 0.8], [".f0-key", 1.2], [".fig-keys button", 1.25], [".f0", 0.95], [".px-prog button", 1.45], [".fpick a", 1.1]];
  addEventListener("pointerdown", (e) => { for (const [s, p] of KEYS) if (e.target.closest(s)) return click(p); }, true);
  addEventListener("pointerup", (e) => { for (const [s, p] of KEYS) if (e.target.closest(s)) return click(p * 1.5, true); }, true);
  // the switch lives in the section menu, under Colours, the same kind of row
  (function soundRow() {
    const menu = $(".sw-menu"); if (!menu) return;
    const row = document.createElement("div"); row.className = "sw-theme"; row.setAttribute("role", "group"); row.setAttribute("aria-label", "Sound");
    row.innerHTML = '<span>Sound</span><button type="button" data-s="off"><i>·</i>Off</button><button type="button" data-s="on"><i>♪</i>On</button>';
    const sync = () => row.querySelectorAll("button").forEach((b) => b.setAttribute("aria-pressed", (b.dataset.s === "on") === soundOn()));
    row.addEventListener("click", (e) => {
      const b = e.target.closest("button"); if (!b) return;
      try { localStorage.setItem(SKEY, b.dataset.s); } catch (er) {}
      sync(); if (b.dataset.s === "on") chime();
    });
    sync(); menu.append(row);
  })();

  /* ---------------- 2. the bee ----------------
     The footer's 9 × 7 bee, three screen pixels to a cell. It swoops in from the left, lands on the top
     edge of the film's screen (in the film, a bee stands on top of the honeycomb), walks a step, and leaves.
     Press it and it leaves at once. */
  const BEE = ["..ww.ww..", "..ww.ww..", ".yykyykk.", "kyykyykyk", ".yykyykk.", "...k.k...", "........."];
  const beeSvg = `<svg viewBox="0 0 9 7" shape-rendering="crispEdges" aria-hidden="true">${BEE.map((r, y) => [...r].map((c, x) => c === "." ? "" :
    `<rect x="${x}" y="${y}" width="1" height="1" fill="${{ y: "#ffd21f", k: "#1b1a12", w: "#e8f4ff" }[c]}"${c === "w" ? ` class="w${y}"` : ""}/>`).join("")).join("")}</svg>`;
  let flying = false;
  function bee(force) {
    const hero = $(".hero");
    if (!hero || REDUCED || flying || (!force && !once("tl-bee"))) return;
    if (!force && scrollY > innerHeight * 0.4) return;
    flying = true;
    const B = document.createElement("button"); B.type = "button"; B.className = "hb"; B.setAttribute("aria-label", "A bee. Press to shoo it");
    B.innerHTML = beeSvg; hero.appendChild(B);
    const H = hero.getBoundingClientRect(), bw = 27, bh = 21;
    // where to land: the film's screen if it shows, else the LABS keycap
    const scr = window.TL_FILM && $(".fig.film-on") ? TL_FILM.screen : $(".labs-key");
    const T = scr.getBoundingClientRect();
    const land = { x: T.left - H.left + T.width * 0.7 - bw / 2, y: T.top - H.top - bh + 4 };
    const from = { x: -40, y: Math.min(H.height * 0.3, land.y + 160) }, away = { x: H.width + 40, y: -40 };
    const hum = buzz();
    let t0 = performance.now(), phase = 0, flip = 1, last = { ...from }, raf = 0, leaveAt = 0, out2 = 1500;
    const ease = (t) => (t < 0.5 ? 2 * t * t : 1 - (-2 * t + 2) ** 2 / 2);
    const bez = (a, b, c, d, t) => (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d;
    function place(p, wings) {
      if (Math.abs(p.x - last.x) > 0.3) flip = p.x < last.x ? -1 : 1;
      B.style.transform = `translate(${p.x.toFixed(1)}px,${p.y.toFixed(1)}px) scaleX(${flip})`;
      B.classList.toggle("up", wings);
      if (hum) hum.set(Math.min(1, Math.hypot(p.x - last.x, p.y - last.y) / 4));
      last = p;
    }
    function leave(shoo) { if (phase < 2) { phase = 2; t0 = performance.now(); leaveAt = { ...last }; out2 = shoo ? 800 : 1500; } }
    B.addEventListener("click", () => leave(true));
    function frame(now) {
      const e = now - t0, wing = Math.floor(now / 55) % 2 === 0;
      if (phase === 0) { // swoop in: a loop below the title, then up onto the screen
        const k = Math.min(1, e / 2900), t = ease(k);
        const x = bez(from.x, H.width * 0.15, land.x - 260, land.x, t), y = bez(from.y, from.y + 200, land.y - 160, land.y, t);
        place({ x, y: y + Math.sin(k * Math.PI * 7) * 7 * (1 - k) }, wing);
        if (k >= 1) { phase = 1; t0 = now; }
      } else if (phase === 1) { // stand: wings slow, two little steps
        const step = e < 700 ? 0 : e < 1100 ? (e - 700) / 400 * 6 : e < 1700 ? 6 : e < 2100 ? 6 - (e - 1700) / 400 * 6 : 0;
        place({ x: land.x + step, y: land.y }, Math.floor(now / 160) % 2 === 0);
        if (hum) hum.set(0);
        if (e > 2600) leave();
      } else { // off to the top right
        const k = Math.min(1, e / out2), t = k * k;
        place({ x: leaveAt.x + (away.x - leaveAt.x) * t, y: leaveAt.y + (away.y - leaveAt.y) * t + Math.sin(k * 9) * 5 }, wing);
        if (k >= 1) { cancelAnimationFrame(raf); B.remove(); hum && hum.stop(); flying = false; return; }
      }
      raf = requestAnimationFrame(frame);
    }
    raf = requestAnimationFrame(frame);
  }

  window.TL_FX = { bloom: () => bloom(true), bee: () => bee(true), sound: { on: soundOn, click } };
  const go = () => { bloom(false); setTimeout(() => bee(false), 1500); };
  if (document.readyState === "complete") go(); else addEventListener("load", go);
})();
