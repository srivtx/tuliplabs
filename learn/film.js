/* The film on the home page, in six placements to choose from: ?film=a … f.
   Every placement plays our own copy of the film (no player from outside loads), and "Watch the film"
   in the hero always leads to it. Temporary: once one is picked, the others and the picker go. */
(() => {
  const $ = (s) => document.querySelector(s);
  const REDUCED = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const SAVE = !!(navigator.connection && navigator.connection.saveData);
  const FILM = "brand/film/film-720.mp4", LOOP = "brand/film/film-loop.mp4", POSTER = "brand/film/poster-1280.webp";
  const YT = "https://www.youtube.com/watch?v=gou06QL8I28", LEN = 30;
  const TRI = '<svg viewBox="0 0 4 7" shape-rendering="crispEdges" aria-hidden="true"><rect x="0" y="0" width="1" height="7"/><rect x="1" y="1" width="1" height="5"/><rect x="2" y="2" width="1" height="3"/><rect x="3" y="3" width="1" height="1"/></svg>';
  const OPTS = {
    b: ["Inside the letters", "the film plays through the TULIP letters, between the simulations; press the letters for sound"],
    c: ["Fig. 0 (chosen)", "the film is the hero's first picture, beside the title; the voxel drawings are 1 to 4"],
    d: ["Lights down", "nothing new on the page; Watch the film turns the page dark, square by square"],
    e: ["Scroll the film", "a full-screen stage after the hero; scrolling plays the film frame by frame"],
    f: ["Section under the hero", "what PR #34 shipped: a poster and side text, YouTube on press"],
  };
  const q = new URLSearchParams(location.search).get("film");
  const K = OPTS[q] ? q : "c"; // C was chosen on 2026-12-07
  const local = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname);
  if (local || q) picker();
  if (K === "f") return;

  // every other placement replaces fig. 0's section, and takes over the hero's "Watch the film"
  $("#film")?.remove();
  const go = $("#film-go"), go2 = go.cloneNode(true);
  go.replaceWith(go2);
  const watch = (fn) => go2.addEventListener("click", (e) => { e.preventDefault(); fn(); });
  const silent = (v) => { v.muted = true; v.defaultMuted = true; v.playsInline = true; v.setAttribute("muted", ""); v.setAttribute("playsinline", ""); };
  // a silent video plays only while it is on screen (and never with reduced motion or data saver)
  function whenSeen(v, el = v, src = LOOP) {
    if (REDUCED || SAVE) return;
    new IntersectionObserver(([e]) => {
      if (e.isIntersecting) { if (!v.src) v.src = src; v.play().catch(() => {}); } else v.pause();
    }, { threshold: 0.15 }).observe(el);
  }

  /* ---------- the 30-square row: one square is one second ---------- */
  function prog(v, seek = true) {
    const el = document.createElement("div"); el.className = "px-prog"; el.setAttribute("aria-hidden", "true");
    el.innerHTML = Array.from({ length: LEN }, (_, i) => `<button type="button" tabindex="-1" data-s="${i}"></button>`).join("");
    const b = [...el.children];
    if (seek) el.addEventListener("click", (e) => { const t = e.target.closest("button"); if (t) { v.currentTime = +t.dataset.s; v.play().catch(() => {}); } });
    let raf = 0;
    const paint = () => {
      const t = v.currentTime, n = Math.floor(t);
      b.forEach((x, i) => { x.classList.toggle("done", i < n); x.style.setProperty("--p", i === n ? (t - n).toFixed(3) : 0); });
    };
    const loop = () => { paint(); if (!v.paused) raf = requestAnimationFrame(loop); };
    v.addEventListener("play", () => { cancelAnimationFrame(raf); loop(); });
    v.addEventListener("seeked", paint); v.addEventListener("pause", paint);
    el.paint = paint;
    return el;
  }
  const mmss = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, "0")}`;

  /* ---------- the theater: the page goes dark square by square, then the film rises, with sound ---------- */
  let open = false;
  function theater() {
    if (open) return; open = true;
    const back = document.activeElement;
    const th = document.createElement("div"); th.className = "th";
    th.setAttribute("role", "dialog"); th.setAttribute("aria-modal", "true"); th.setAttribute("aria-label", "Introducing Tulip Labs, the film");
    th.innerHTML = `<canvas class="th-px"></canvas><div class="th-stage">
      <video class="th-v" preload="auto" playsinline poster="${POSTER}" src="${FILM}"></video>
      <div class="th-end"><p>one piece at a time.</p><div><a class="btn go" href="#tracks" data-close>Pick a track</a><button class="btn ghost" type="button" data-again>Watch again</button></div></div>
      <div class="th-bar"><button class="w th-pp" type="button">pause</button><span class="th-t">0:00 / 0:30</span>
        <a class="th-yt" href="${YT}" target="_blank" rel="noopener">on YouTube ↗</a><button class="w th-x" type="button" data-close>close<kbd>esc</kbd></button></div></div>`;
    document.body.appendChild(th);
    const v = th.querySelector("video"), pp = th.querySelector(".th-pp"), tt = th.querySelector(".th-t");
    th.querySelector(".th-bar").insertBefore(prog(v), tt);
    document.documentElement.style.overflow = "hidden";

    // the squares: fill in a random order to go dark, clear in a random order to come back
    const cv = th.querySelector(".th-px"), x = cv.getContext("2d"), dpr = Math.min(2, devicePixelRatio || 1);
    const S = 34, W = innerWidth, H = innerHeight, cols = Math.ceil(W / S), rows = Math.ceil(H / S);
    cv.width = W * dpr; cv.height = H * dpr; x.scale(dpr, dpr);
    const order = Array.from({ length: cols * rows }, (_, i) => i).sort(() => Math.random() - 0.5);
    const dark = getComputedStyle(document.documentElement).getPropertyValue("--bg").trim() === "#0b0c0a" ? "#040504" : "#0b0c0a";
    function squares(fill, ms, done) {
      if (REDUCED) { x.fillStyle = dark; if (fill) x.fillRect(0, 0, W, H); else x.clearRect(0, 0, W, H); return done && done(); }
      const t0 = performance.now(); let k = 0;
      (function step(now) {
        const want = Math.min(order.length, Math.ceil(((now - t0) / ms) * order.length));
        x.fillStyle = dark;
        for (; k < want; k++) { const i = order[k], cx = (i % cols) * S, cy = ((i / cols) | 0) * S; fill ? x.fillRect(cx, cy, S + 0.5, S + 0.5) : x.clearRect(cx, cy, S + 0.5, S + 0.5); }
        if (k < order.length) requestAnimationFrame(step); else done && done();
      })(t0);
    }
    squares(true, 420, () => { th.classList.add("on"); v.play().catch(() => {}); });

    v.addEventListener("timeupdate", () => { tt.textContent = `${mmss(v.currentTime)} / ${mmss(v.duration || LEN)}`; });
    v.addEventListener("play", () => { pp.textContent = "pause"; th.classList.remove("ended"); });
    v.addEventListener("pause", () => { pp.textContent = "play"; });
    v.addEventListener("ended", () => th.classList.add("ended"));
    const toggle = () => (v.paused ? v.play() : v.pause());
    v.addEventListener("click", toggle); pp.addEventListener("click", toggle);
    th.querySelector("[data-again]").addEventListener("click", () => { v.currentTime = 0; v.play(); });
    function close(e) {
      // "Pick a track" closes first, then goes to the tracks
      const to = e && e.target.closest && e.target.closest("a[data-close]") ? $("#tracks") : null;
      if (e && e.preventDefault) e.preventDefault();
      v.pause(); th.classList.remove("on");
      removeEventListener("keydown", key);
      setTimeout(() => squares(false, 380, () => {
        th.remove(); document.documentElement.style.overflow = ""; open = false;
        if (to) to.scrollIntoView({ behavior: REDUCED ? "auto" : "smooth" }); else if (back && back.focus) back.focus({ preventScroll: true });
      }), 200);
    }
    th.querySelectorAll("[data-close]").forEach((b) => b.addEventListener("click", close));
    th.addEventListener("click", (e) => { if (e.target === th || e.target === cv) close(e); });
    function key(e) { if (e.key === "Escape") close(e); else if (e.key === " " && e.target === document.body) { e.preventDefault(); toggle(); } }
    addEventListener("keydown", key);
    th.querySelector(".th-x").focus({ preventScroll: true });
  }

  /* ---------- B · inside the letters ---------- */
  if (K === "b") {
    const v = document.createElement("video"); silent(v); v.loop = true; v.preload = "auto";
    if (!REDUCED && !SAVE) v.src = LOOP;
    window.TL_TITLE && TL_TITLE.film(v, theater);
    watch(theater);
  }

  /* ---------- C · fig. 0, the hero's first picture ---------- */
  if (K === "c") {
    const fig = $("#fig"), keys = $("#fig-keys");
    const scr = document.createElement("div"); scr.className = "f0"; scr.setAttribute("role", "button"); scr.tabIndex = 0;
    scr.setAttribute("aria-label", "Play the film, Introducing Tulip Labs, with sound");
    scr.innerHTML = `<video loop preload="none" poster="${POSTER}"></video><span class="f0-go">${TRI}Sound on · 0:30</span>`;
    fig.querySelector("svg").after(scr);
    const cap = document.createElement("p"); cap.className = "f0-cap";
    cap.style.cssText = "font:12px var(--f-mono);color:var(--muted);text-align:center;margin:-6px 0 0";
    cap.innerHTML = 'fig. 0 · <b style="color:var(--pink-soft);font-weight:600">the film</b>, thirty seconds';
    fig.querySelector("figcaption").after(cap);
    const v = scr.querySelector("video"); silent(v); whenSeen(v, scr);
    const key = document.createElement("button"); key.type = "button"; key.className = "f0-key"; key.setAttribute("aria-label", "The film");
    key.innerHTML = TRI.replace('aria-hidden="true"', "");
    // the screen arrives the way the drawings do: in pieces. A sheet of page-coloured squares clears in a random order.
    function reveal() {
      if (REDUCED) return;
      scr.querySelector("canvas")?.remove();
      const cv = document.createElement("canvas"), r = scr.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio || 1);
      if (!r.width) return;
      cv.style.cssText = "position:absolute;inset:0;width:100%;height:100%;pointer-events:none";
      cv.width = r.width * dpr; cv.height = r.height * dpr; scr.appendChild(cv);
      const x = cv.getContext("2d"); x.scale(dpr, dpr);
      const S = Math.max(14, Math.round(r.width / 18)), cols = Math.ceil(r.width / S), rows = Math.ceil(r.height / S);
      x.fillStyle = getComputedStyle(document.body).backgroundColor; x.fillRect(0, 0, r.width, r.height);
      const order = Array.from({ length: cols * rows }, (_, i) => i).sort(() => Math.random() - 0.5), t0 = performance.now(), ms = 520;
      let k = 0;
      (function step(now) {
        const want = Math.min(order.length, Math.ceil(((now - t0) / ms) * order.length));
        for (; k < want; k++) { const i = order[k]; x.clearRect((i % cols) * S, ((i / cols) | 0) * S, S + 0.5, S + 0.5); }
        if (k < order.length) requestAnimationFrame(step); else cv.remove();
      })(t0);
    }
    const on = (yes) => {
      const was = fig.classList.contains("film-on");
      fig.classList.toggle("film-on", yes);
      if (yes) { if (!was) reveal(); if (!REDUCED && !SAVE) { v.src || (v.src = LOOP); v.play().catch(() => {}); } } else v.pause();
    };
    // the ▶ key sits beside the number keys, not among them: the drawing counts its keys by position
    const row = document.createElement("div"); row.className = "f0-row";
    keys.before(row); row.append(key, keys);
    key.addEventListener("click", () => on(true));
    keys.addEventListener("click", (e) => { if (e.target.closest("button")) on(false); });
    scr.addEventListener("click", theater);
    scr.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); theater(); } });
    on(true);
    window.TL_FILM = { screen: scr, theater };
    watch(theater);
  }

  /* ---------- D · lights down: nothing new on the page ---------- */
  if (K === "d") watch(theater);

  /* ---------- E · scroll the film ---------- */
  if (K === "e") {
    const fs = document.createElement("section"); fs.className = "fs"; fs.id = "film"; fs.setAttribute("aria-label", "The film");
    fs.innerHTML = `<div class="fs-stick"><video class="fs-v" preload="auto" poster="${POSTER}"></video><span class="fs-hint">scroll to play the film ↓</span>
      <div class="fs-ui"><span>fig. 0 · <b>the film</b></span><button class="fs-go" type="button">${TRI.replace("<svg", '<svg style="width:.7em;height:.7em;display:inline-block;margin-right:.5em;fill:currentColor"')}with sound</button></div></div>`;
    $(".hero").after(fs);
    const v = fs.querySelector("video"), ui = fs.querySelector(".fs-ui");
    silent(v);
    fs.querySelector(".fs-go").addEventListener("click", theater);
    watch(theater);
    if (REDUCED || SAVE) { fs.classList.add("still"); return; }
    v.src = LOOP;
    const p = prog(v, false); ui.insertBefore(p, ui.lastElementChild);
    let want = 0, cur = 0, run = false;
    function aim() {
      const r = fs.getBoundingClientRect(), span = fs.offsetHeight - innerHeight;
      const k = Math.min(1, Math.max(0, -r.top / span));
      want = k * ((v.duration || LEN) - 0.05);
      if (k > 0.01) fs.classList.add("moved");
      if (!run && r.top < innerHeight && r.bottom > 0) { run = true; requestAnimationFrame(tick); }
    }
    function tick() {
      const r = fs.getBoundingClientRect();
      if (r.bottom < 0 || r.top > innerHeight) { run = false; return; }
      cur += (want - cur) * 0.22;
      if (Math.abs(v.currentTime - cur) > 1 / 30 && !v.seeking && v.readyState >= 1) { v.currentTime = cur; p.paint(); }
      requestAnimationFrame(tick);
    }
    addEventListener("scroll", aim, { passive: true }); addEventListener("resize", aim);
    v.addEventListener("loadedmetadata", aim); aim();
  }

  /* ---------- the picker: temporary, only while we choose ---------- */
  function picker() {
    const el = document.createElement("div"); el.className = "fpick";
    let min = false; try { min = sessionStorage.getItem("tl-fpick-min") === "1"; } catch (e) {}
    const [n, d] = OPTS[K];
    el.innerHTML = `<div class="fpick-h"><span>choosing · the film and extras</span><button type="button">${min ? "open" : "hide"}</button></div>
      <div class="fpick-k">${Object.keys(OPTS).map((k) => `<a href="?film=${k}" title="${OPTS[k][0]}" ${k === K ? 'aria-current="true"' : ""}>${k.toUpperCase()}</a>`).join("")}</div>
      <div class="fpick-n"><b>${K.toUpperCase()}</b> · ${n}</div><div class="fpick-d">${d}</div>
      <div class="fpick-x"><span>extras</span><button type="button" data-fx="bloom">logo bloom ↻</button><button type="button" data-fx="bee">bee ↻</button><button type="button" data-fx="sound"></button></div>`;
    if (min) el.classList.add("min");
    const snd = el.querySelector('[data-fx="sound"]');
    const label = () => { snd.textContent = window.TL_FX && TL_FX.sound.on() ? "sound: on" : "sound: off"; };
    setTimeout(label, 0);
    el.querySelector(".fpick-x").addEventListener("click", (e) => {
      const b = e.target.closest("button"); if (!b || !window.TL_FX) return;
      if (b.dataset.fx === "sound") { document.querySelector(`.sw-theme[aria-label="Sound"] [data-s="${TL_FX.sound.on() ? "off" : "on"}"]`)?.click(); label(); }
      else TL_FX[b.dataset.fx]();
    });
    el.querySelector("button").addEventListener("click", (e) => {
      min = !min; el.classList.toggle("min", min); e.target.textContent = min ? "open" : "hide";
      try { sessionStorage.setItem("tl-fpick-min", min ? "1" : "0"); } catch (er) {}
    });
    document.body.appendChild(el);
  }
})();
