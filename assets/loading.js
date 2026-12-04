(() => {
  const root = document.documentElement;
  if (root.dataset.rpLoadingReady) return;
  root.dataset.rpLoadingReady = "true";
  const delay = 100;
  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
  const masks = new Map();
  let app, timer, wave, waveBounds, observedWorkspace;
  let active = false;
  let scheduled = false;
  const resizeObserver = new ResizeObserver(schedule);
  const status = document.createElement("div");
  status.className = "rp-loading-status";
  status.setAttribute("role", "status");
  status.setAttribute("aria-live", "polite");
  status.setAttribute("aria-atomic", "true");
  document.body.append(status);
  const isRunning = () => app?.getAttribute("data-test-script-state") === "running"
    && app.getAttribute("data-test-connection-state") === "CONNECTED";
  function removeWave() {
    wave?.remove(); wave = undefined; waveBounds = undefined;
  }
  function restore(element, state) {
    element.classList.remove("rp-pending"); state.overlay.remove();
    if (state.hidden === null) element.removeAttribute("aria-hidden");
    else element.setAttribute("aria-hidden", state.hidden);
    element.inert = state.inert;
  }
  function finish() {
    clearTimeout(timer); timer = undefined; active = false; removeWave();
    app?.removeAttribute("data-rp-loading");
    app?.querySelectorAll('[data-rp-busy]').forEach(element => {
      element.removeAttribute("aria-busy"); element.removeAttribute("data-rp-busy");
    });
    masks.forEach((state, element) => restore(element, state)); masks.clear();
    status.textContent = "";
  }
  function measure(element, kind) {
    const previous = masks.get(element);
    const box = element.getBoundingClientRect();
    if (element.contains(document.activeElement) || !box.height || !box.width
        || box.bottom <= 0 || box.top >= innerHeight) return previous ? { element, release: true } : null;
    const text = element.textContent;
    if (previous && previous.overlay.isConnected && element.classList.contains("rp-pending")
        && previous.width === box.width && previous.height === box.height && previous.text === text) return null;
    const bars = [];
    if (kind === "text") {
      const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
      while (walker.nextNode()) {
        if (!walker.currentNode.textContent.trim()) continue;
        const range = document.createRange(); range.selectNodeContents(walker.currentNode);
        for (const rect of range.getClientRects()) {
          const width = Math.min(rect.right, box.right) - Math.max(rect.left, box.left);
          if (width <= 0 || rect.height <= 0) continue;
          const height = Math.min(rect.height * 0.62, 24);
          bars.push({ left: Math.max(0, rect.left - box.left),
            top: rect.top - box.top + (rect.height - height) / 2, width, height });
        }
      }
      if (!bars.length) return previous ? { element, release: true } : null;
    }
    return { element, kind, bars, width: box.width, height: box.height, text,
      hidden: previous ? previous.hidden : element.getAttribute("aria-hidden"),
      inert: previous ? previous.inert : element.inert };
  }
  function apply(plan) {
    const { element } = plan;
    const previous = masks.get(element);
    if (previous) { restore(element, previous); masks.delete(element); }
    if (plan.release) return;
    const overlay = document.createElement("span");
    overlay.className = `rp-skeleton-mask rp-skeleton-mask-${plan.kind}`;
    overlay.setAttribute("aria-hidden", "true");
    if (plan.kind === "text") {
      for (const rect of plan.bars) {
        const bar = document.createElement("span");
        for (const [name, value] of Object.entries(rect)) bar.style[name] = `${value}px`;
        overlay.append(bar);
      }
    } else if (plan.kind === "table") {
      for (let row = 0; row < Math.ceil(plan.height / 32); row++) {
        const line = document.createElement("span"); line.className = "rp-skeleton-grid-row";
        for (let col = 0; col < 5; col++) line.append(document.createElement("span"));
        overlay.append(line);
      }
    }
    masks.set(element, { ...plan, overlay }); element.append(overlay);
    element.setAttribute("aria-hidden", "true"); element.inert = true; element.classList.add("rp-pending");
  }
  function updateWave(box) {
    if (!box || reducedMotion.matches || root.dataset.rpInput === "keyboard" || document.hidden) {
      removeWave(); return;
    }
    const top = Math.max(0, box.top);
    const height = Math.min(innerHeight, box.bottom) - top;
    if (height <= 0 || !box.width) { removeWave(); return; }
    const bounds = `${box.left}|${top}|${box.width}|${height}`;
    if (!wave) {
      wave = document.createElement("div"); wave.className = "rp-loading-wave";
      wave.setAttribute("aria-hidden", "true"); wave.inert = true;
      wave.append(document.createElement("span")); document.body.append(wave);
    }
    if (bounds === waveBounds) return;
    waveBounds = bounds;
    Object.assign(wave.style, { left: `${box.left}px`, top: `${top}px`, width: `${box.width}px`, height: `${height}px` });
    wave.style.setProperty("--rp-wave-travel", `${box.width + 180}px`);
  }
  function reconcile() {
    scheduled = false;
    if (!active || !isRunning()) return;
    if (app.hasAttribute("data-rp-page-phase")) { removeWave(); return; }
    const loading = app.querySelector('.st-key-workbook_loading');
    const workspace = app.querySelector('.st-key-workspace');
    const surface = loading || workspace;
    if (!surface) return;
    if (surface !== observedWorkspace) {
      resizeObserver.disconnect(); resizeObserver.observe(surface); observedWorkspace = surface;
    }
    // Read every range and box before attaching masks or changing presentation.
    const box = surface.getBoundingClientRect();
    const plans = [];
    if (workspace && !loading) {
      const scope = '.st-key-results';
      workspace.querySelectorAll(`${scope} [data-testid="stMetricValue"], ${scope} [data-testid="stMetricDelta"],
        ${scope} [data-testid="stCaptionContainer"] p, ${scope} [data-testid="stMarkdownContainer"] > p,
        .st-key-source_metadata [data-testid="stCaptionContainer"] p,
        .st-key-selection_metadata [data-testid="stCaptionContainer"] p`).forEach(element => {
        if (element.closest('[data-testid="stWidgetLabel"], button, a, summary, [role="tab"], [data-testid="stMetric"], .st-key-methodology')
            && !element.matches('[data-testid="stMetricValue"], [data-testid="stMetricDelta"]')) return;
        if (element.closest('[data-testid="stAlert"]') || element.parentElement.closest('.rp-pending')) return;
        const plan = measure(element, "text"); if (plan) plans.push(plan);
      });
      workspace.querySelectorAll(`${scope} [data-testid="stPlotlyChart"], ${scope} [data-testid="stDataFrame"]`).forEach(element => {
        const plan = measure(element, element.dataset.testid === "stDataFrame" ? "table" : "chart"); if (plan) plans.push(plan);
      });
    }
    masks.forEach((state, element) => { if (!element.isConnected) { restore(element, state); masks.delete(element); } });
    surface.setAttribute("aria-busy", "true"); surface.setAttribute("data-rp-busy", "true");
    plans.forEach(apply); updateWave(box);
  }
  function schedule() {
    if (active && !scheduled) { scheduled = true; requestAnimationFrame(reconcile); }
  }
  function sync() {
    const current = document.querySelector('.stApp');
    if (current !== app) { finish(); app = current; }
    app?.querySelectorAll('.st-key-workbook_loading').forEach(element => {
      element.setAttribute("aria-hidden", "true"); element.inert = true;
    });
    if (!isRunning()) { if (timer !== undefined || active) finish(); return; }
    if (!active && timer === undefined) {
      timer = setTimeout(() => {
        timer = undefined; if (!isRunning()) return;
        active = true; app.setAttribute("data-rp-loading", "true");
        if (!app.hasAttribute("data-rp-page-phase")) status.textContent = `Loading ${app.querySelector('h1')?.textContent || 'RetailPulse'} results.`;
        reconcile();
      }, delay);
    }
  }
  const observer = new MutationObserver(records => {
    const relevant = records.some(record => !record.target.closest?.('.rp-skeleton-mask, .rp-loading-status, .rp-loading-wave')
      && !(record.type === "childList" && [...record.addedNodes, ...record.removedNodes].every(
        node => node.nodeType === Node.ELEMENT_NODE && node.matches('.rp-skeleton-mask, .rp-loading-wave'))));
    if (relevant) { sync(); schedule(); }
  });
  observer.observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true,
    attributeFilter: ["data-test-script-state", "data-test-connection-state"] });
  window.addEventListener("pagehide", finish);
  window.addEventListener("resize", schedule, { passive: true });
  document.addEventListener("scroll", schedule, { capture: true, passive: true });
  document.addEventListener("keydown", removeWave, { capture: true });
  document.addEventListener("pointerdown", schedule, { capture: true, passive: true });
  document.addEventListener("visibilitychange", () => { if (document.hidden) removeWave(); else schedule(); });
  reducedMotion.addEventListener("change", () => { if (reducedMotion.matches) removeWave(); else schedule(); });
  sync();
})();
