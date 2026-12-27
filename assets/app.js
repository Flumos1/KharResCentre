(() => {
  const $ = (s, r = document) => [...r.querySelectorAll(s)], root = document.documentElement;
  // теми
  const cur = () => root.dataset.theme || (matchMedia("(prefers-color-scheme:dark)").matches ? "dark" : "light");
  const paint = () => $("[data-t]").forEach(b => b.tagName === "BUTTON" && b.setAttribute("aria-pressed", b.dataset.t === cur()));
  $("button[data-t]").forEach(b => b.onclick = () => { root.dataset.theme = b.dataset.t; try { localStorage.setItem("krc-theme", b.dataset.t); } catch (e) {} paint(); });
  paint();
  // меню
  const m = document.querySelector(".all");
  addEventListener("keydown", e => { if (e.key === "Escape" && m.open) { m.open = false; m.firstElementChild.focus(); } });
  addEventListener("click", e => { if (m.open && !m.contains(e.target)) m.open = false; });
  // до і після
  $(".ba").forEach(b => {
    const i = b.querySelector("input"), set = v => b.style.setProperty("--p", v + "%");
    i.addEventListener("input", () => set(i.value)); set(i.value);
    if (b.classList.contains("ba-hero") && !matchMedia("(prefers-reduced-motion:reduce)").matches) {
      let t0, stop = false; i.addEventListener("pointerdown", () => stop = true, { once: true }); i.addEventListener("keydown", () => stop = true, { once: true });
      const f = t => { if (stop) return; t0 ??= t; const k = Math.min((t - t0) / 2200, 1), e = 1 - (1 - k) ** 3, v = 88 - 38 * e; set(v); i.value = v; if (k < 1) requestAnimationFrame(f); };
      requestAnimationFrame(f);
    }
  });
  // фільтри
  const apply = (n, v) => {
    const f = document.querySelector(`[data-filter="${n}"]`); if (!f) return;
    $("button", f).forEach(b => b.setAttribute("aria-pressed", b.dataset.v === v));
    $(`[data-list="${n}"]>*`).forEach(x => x.classList.toggle("hide", !!v && x.dataset.g !== v));
  };
  $("[data-filter]").forEach(f => f.addEventListener("click", e => e.target.dataset.v !== undefined && apply(f.dataset.filter, e.target.dataset.v)));
  const g = new URLSearchParams(location.search).get("g"); if (g && /^\w+$/.test(g)) apply("cases", g);
  if (/^#g-\w+$/.test(location.hash)) apply("works", location.hash.slice(3));
  // запит
  const r = document.querySelector(".req");
  if (r) {
    const ul = r.querySelector(".picked"), on = new Set();
    const draw = () => { ul.textContent = ""; (on.size ? [...on] : [ul.dataset.none]).forEach(x => ul.append(Object.assign(document.createElement("li"), { textContent: x }))); };
    $(".addb").forEach(b => b.onclick = () => { const n = b.dataset.n, y = !on.has(n); y ? on.add(n) : on.delete(n); b.setAttribute("aria-pressed", y); b.textContent = y ? b.dataset.on : b.dataset.off; draw(); });
    r.onsubmit = async e => {
      e.preventDefault();
      const L = [r.dataset.t, "", ...[...on].map(x => "• " + x)];
      $("label", r).forEach(l => { const v = l.querySelector("input,textarea").value.trim(); if (v) L.push("", l.firstChild.textContent.trim() + ": " + v); });
      const s = L.join("\n"), o = r.querySelector("output"), b = r.querySelector("[type=submit]"); o.textContent = s;
      try { await navigator.clipboard.writeText(s); const t = b.textContent; b.textContent = b.dataset.ok; setTimeout(() => b.textContent = t, 2000); } catch (x) {}
    };
  }
  // перегляд фото
  const d = document.querySelector(".lb");
  if (d) {
    const A = $(".th a"), im = d.querySelector("img"), cap = d.querySelector("p"); let k = 0;
    const show = i => { k = (i + A.length) % A.length; im.src = A[k].href; im.alt = cap.textContent = A[k].firstElementChild.alt; };
    A.forEach((a, i) => a.addEventListener("click", e => { if (e.ctrlKey || e.metaKey) return; e.preventDefault(); show(i); d.showModal(); }));
    d.querySelector(".x").onclick = () => d.close(); d.querySelector(".pv").onclick = () => show(k - 1); d.querySelector(".nx").onclick = () => show(k + 1);
    d.addEventListener("keydown", e => { if (e.key === "ArrowLeft") show(k - 1); if (e.key === "ArrowRight") show(k + 1); });
    d.addEventListener("close", () => A[k].focus());
    let x0; d.addEventListener("touchstart", e => x0 = e.touches[0].clientX, { passive: true }); d.addEventListener("touchend", e => { const q = e.changedTouches[0].clientX - x0; if (Math.abs(q) > 50) show(k + (q < 0 ? 1 : -1)); });
  }
})();
