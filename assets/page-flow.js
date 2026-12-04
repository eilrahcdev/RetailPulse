(() => {
  const root = document.documentElement;
  if (root.dataset.rpPageFlowReady) return;
  root.dataset.rpPageFlowReady = "true";

  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
  const destinations = {
    view_sales_analysis: "Sales Analysis",
    view_products: "Product Performance",
    view_countries: "Geographic Analysis",
    view_credits: "Sales Analysis",
    view_excluded: "Data Explorer",
  };
  const status = document.createElement("div");
  status.className = "rp-loading-status";
  status.setAttribute("role", "status");
  status.setAttribute("aria-live", "polite");
  document.body.append(status);
  let flow;
  let scheduled = false;
  let serial = 0;
  let activation;
  let activationTimer;
  let wave;
  const viewportObserver = new ResizeObserver(position);

  const app = () => document.querySelector(".stApp");
  const main = () => app()?.querySelector('[data-testid="stMain"]');
  const scene = () => main()?.querySelector("[data-rp-scene]")?.dataset.rpScene;
  const immediate = () => reducedMotion.matches || root.dataset.rpInput === "keyboard" || document.hidden;

  function stopRipple() {
    if (!wave) return;
    wave.animations.forEach(animation => animation.cancel());
    wave.surface.remove();
    wave = undefined;
  }

  function clear({ keepRipple = false } = {}) {
    if (!keepRipple) stopRipple();
    if (!flow) return;
    clearTimeout(flow.unconfirmed);
    clearTimeout(flow.release);
    viewportObserver.disconnect();
    flow.cover.remove();
    flow.main.inert = flow.wasInert;
    if (flow.busy === null) flow.main.removeAttribute("aria-busy");
    else flow.main.setAttribute("aria-busy", flow.busy);
    flow.app.removeAttribute("data-rp-page-phase");
    status.textContent = "";
    flow = undefined;
  }

  function snapshot(source) {
    const copy = source.cloneNode(true);
    copy.classList.add("rp-page-snapshot");
    copy.setAttribute("aria-hidden", "true");
    copy.inert = true;
    copy.querySelectorAll("script, style, link, .rp-skeleton-mask").forEach(node => node.remove());
    copy.querySelectorAll(".rp-pending").forEach(node => node.classList.remove("rp-pending"));
    copy.querySelectorAll("input, select, textarea, button").forEach(node => {
      // A copied radio must not join the live widget's native form group.
      node.removeAttribute("name");
      node.removeAttribute("form");
    });

    // Plotly clips refer to SVG IDs. Keep those references local to this inert copy.
    const prefix = `rp-frame-${++serial}-`;
    const ids = new Map();
    [copy, ...copy.querySelectorAll("[id]")].forEach(node => {
      if (!node.id) return;
      ids.set(node.id, prefix + node.id);
      node.id = prefix + node.id;
    });
    copy.querySelectorAll("*").forEach(node => {
      for (const attribute of [...node.attributes]) {
        const value = attribute.value.replace(/url\(["']?#([^\s)"']+)["']?\)/g,
          (match, id) => ids.has(id) ? `url(#${ids.get(id)})` : match);
        if (value !== attribute.value) node.setAttribute(attribute.name, value);
      }
    });
    const canvases = source.querySelectorAll("canvas");
    copy.querySelectorAll("canvas").forEach((canvas, index) => {
      try { canvas.getContext("2d")?.drawImage(canvases[index], 0, 0); }
      catch { /* A detached or WebGL canvas can retain its surrounding data well. */ }
    });
    return copy;
  }

  function position(box) {
    if (!flow) return;
    if (!(box instanceof DOMRect)) box = flow.main.getBoundingClientRect();
    if (flow.leaving && flow.bounds && ["left", "top", "width", "height"]
      .some(key => Math.abs(box[key] - flow.bounds[key]) > 0.5)) { clear(); return; }
    flow.bounds = box;
    Object.assign(flow.cover.style, {
      left: `${box.left}px`, top: `${box.top}px`, width: `${box.width}px`, height: `${box.height}px`,
    });
  }

  function origin(point) {
    const box = flow.bounds;
    const outside = !point || point.x < box.left || point.x > box.right;
    return {
      x: outside ? box.width * 0.38 : Math.max(48, Math.min(box.width - 48, point.x - box.left)),
      y: Math.max(100, Math.min(box.height * 0.45, (point?.y ?? box.top + 160) - box.top)),
      width: box.width,
    };
  }

  function ripple() {
    stopRipple();
    if (immediate()) return;
    const { x, y, width } = origin(flow.point);
    const radius = Math.min(520, Math.max(220, width * 0.55));
    const surface = document.createElement("div");
    surface.className = "rp-page-ripple";
    surface.style.cssText = flow.cover.style.cssText;
    surface.inert = true;
    surface.setAttribute("aria-hidden", "true");
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    surface.append(svg);
    const groups = [0, 24].map(delay => {
      const ring = document.createElementNS(svg.namespaceURI, "g");
      const circle = document.createElementNS(svg.namespaceURI, "circle");
      circle.setAttribute("r", "36");
      ring.append(circle);
      svg.append(ring);
      return { ring, delay };
    });
    flow.app.append(surface);
    const current = { surface, animations: [] };
    wave = current;
    current.animations = groups.map(({ ring, delay }, index) => ring.animate([
      { transform: `translate(${x}px, ${y}px) scale(0.35)`, opacity: 0 },
      { offset: 0.15, opacity: 0.65 - index * 0.12 },
      { offset: 0.7, opacity: 0.35 - index * 0.08 },
      { transform: `translate(${x}px, ${y}px) scale(${radius / 36})`, opacity: 0 },
    ], { duration: flow.waveDuration - index * 20, delay, fill: "both", easing: "linear" }));
    current.animations.at(-1).onfinish = () => { if (wave === current) stopRipple(); };
  }

  function begin(target, point) {
    const current = app();
    const source = main();
    if (!current || !source || !scene() || document.getElementById("rp-startup")) return;
    if (!flow && target === scene()) return;
    if (flow && !flow.leaving && flow.target === target && !point) return;
    const bounds = source.getBoundingClientRect();
    const scrollTop = source.scrollTop;
    const scrollLeft = source.scrollLeft;
    const tokens = getComputedStyle(root);
    const duration = parseFloat(tokens.getPropertyValue("--rp-page-fade"));
    const waveDuration = parseFloat(tokens.getPropertyValue("--rp-waterdrop"));
    let interrupted;
    let readyFrame;
    if (flow?.leaving) {
      const opacity = getComputedStyle(flow.cover).opacity;
      interrupted = document.createElement("div");
      interrupted.className = "rp-page-snapshot";
      const ready = readyFrame = snapshot(source);
      const previous = document.createElement("div");
      previous.className = "rp-page-snapshot";
      previous.style.opacity = opacity;
      previous.style.background = "var(--rp-canvas)";
      previous.append(flow.copy);
      interrupted.append(ready, previous);
      clear();
    }
    stopRipple();
    if (!flow) {
      const cover = document.createElement("div");
      cover.className = "rp-page-cover";
      cover.setAttribute("aria-hidden", "true");
      cover.inert = true;
      const copy = interrupted || snapshot(source);
      cover.append(copy);
      current.append(cover);
      if (readyFrame) {
        if (scrollTop) readyFrame.scrollTop = scrollTop;
        if (scrollLeft) readyFrame.scrollLeft = scrollLeft;
      }
      if (!interrupted) {
        if (scrollTop) copy.scrollTop = scrollTop;
        if (scrollLeft) copy.scrollLeft = scrollLeft;
      }
      flow = { app: current, main: source, cover, copy, wasInert: source.inert,
        busy: source.getAttribute("aria-busy"), sawRunning: current.getAttribute("data-test-script-state") === "running", settledAt: 0, paintFrames: 0,
        duration, waveDuration };
      position(bounds);
      viewportObserver.observe(source);
      current.setAttribute("data-rp-page-phase", "waiting");
      // The native click/change handler must receive the original event first.
      requestAnimationFrame(() => {
        if (!flow) return;
        flow.main.inert = true;
        flow.main.setAttribute("aria-busy", "true");
        flow.main.scrollTo({ top: 0, left: 0, behavior: "instant" });
      });
    }
    flow.target = target;
    if (point) flow.point = point;
    flow.settledAt = 0;
    flow.paintFrames = 0;
    flow.cover.dataset.message = `Opening ${target || "page"}…`;
    flow.cover.classList.add("rp-page-waiting");
    status.textContent = flow.cover.dataset.message;
    clearTimeout(flow.unconfirmed);
    flow.unconfirmed = setTimeout(() => {
      if (!flow || flow.sawRunning) return;
      const selected = document.querySelector('.st-key-navigation input:checked')?.closest('label')?.textContent.trim();
      if (selected === flow.target && scene() !== flow.target) {
        flow.unconfirmed = setTimeout(() => { if (flow && !flow.sawRunning) clear(); }, 3500);
      } else clear();
    }, 1500);
    schedule();
  }

  function visibleContentReady() {
    const visible = element => {
      const box = element.getBoundingClientRect();
      return box.height > 0 && box.top < innerHeight && box.bottom > 0;
    };
    if ([...flow.main.querySelectorAll('[data-testid="stMetricValue"]')]
      .some(metric => visible(metric) && !metric.textContent.trim())) return false;
    if ([...flow.main.querySelectorAll('[data-testid="stSkeleton"]')].some(visible)) return false;
    return [...flow.main.querySelectorAll('[data-testid="stPlotlyChart"]')].every(chart => {
      const box = chart.getBoundingClientRect();
      if (!box.height || box.top >= innerHeight || box.bottom <= 0) return true;
      return Boolean(chart.querySelector(".js-plotly-plot .main-svg"));
    });
  }

  function reveal() {
    if (!flow || flow.leaving) return;
    flow.bounds = flow.main.getBoundingClientRect();
    flow.leaving = true;
    flow.cover.classList.remove("rp-page-waiting");
    flow.main.inert = flow.wasInert;
    if (flow.busy === null) flow.main.removeAttribute("aria-busy");
    else flow.main.setAttribute("aria-busy", flow.busy);
    status.textContent = "";
    if (immediate()) { clear(); return; }
    const { duration } = flow;
    ripple();
    flow.app.setAttribute("data-rp-page-phase", "revealing");
    const currentFlow = flow;
    const complete = () => { if (flow === currentFlow) clear({ keepRipple: true }); };
    flow.cover.addEventListener("transitionend", event => {
      if (event.target === currentFlow.cover && event.propertyName === "opacity") complete();
    });
    flow.release = setTimeout(complete, duration + 60);
  }

  function check() {
    scheduled = false;
    if (!flow) return;
    if (flow.app !== app() || !flow.main.isConnected
        || flow.app.getAttribute("data-test-connection-state") !== "CONNECTED") {
      clear(); return;
    }
    if (flow.leaving) return;
    if (flow.app.getAttribute("data-test-script-state") === "running") {
      flow.sawRunning = true;
      flow.settledAt = 0;
      flow.paintFrames = 0;
      return;
    }
    if (!flow.sawRunning) return;
    const now = performance.now();
    if (!flow.settledAt) flow.settledAt = now;
    const targetReady = !flow.target || scene() === flow.target
      || flow.main.querySelector('[data-testid="stException"], [data-testid="stAlert"]');
    // A stopped rerun or a rejected action must also release the outgoing frame.
    if (!targetReady && now - flow.settledAt < 180) { schedule(); return; }
    // Streamlit finishes its script before Plotly completes the destination paint.
    flow.paintFrames = visibleContentReady() ? flow.paintFrames + 1 : 0;
    if ((targetReady && flow.paintFrames >= 2) || now - flow.settledAt >= 180) reveal();
    else schedule();
  }

  function schedule() {
    if (!scheduled && flow) {
      scheduled = true;
      requestAnimationFrame(check);
    }
  }

  function activate(target, point) {
    activation = { target, point: point || activation?.point };
    if (activationTimer !== undefined) return;
    // Let Streamlit receive the native event before building a presentation copy.
    activationTimer = setTimeout(() => {
      activationTimer = undefined;
      const next = activation;
      activation = undefined;
      begin(next.target, next.point);
    }, 0);
  }

  document.addEventListener("click", event => {
    const target = event.target instanceof Element ? event.target : event.target.parentElement;
    const label = target.closest('.st-key-navigation label');
    const point = event.detail ? { x: event.clientX, y: event.clientY } : undefined;
    if (label) {
      if (!label.querySelector("input")?.checked) activate(label.textContent.trim(), point);
      return;
    }
    const button = target.closest("button");
    if (!button || button.disabled) return;
    const destination = Object.keys(destinations).find(key => button.closest(`.st-key-${key}`));
    if (destination) activate(destinations[destination], point);
    else if (button.closest('.st-key-drilldown_back')) activate(button.textContent.replace(/^.*Back to /, "").trim(), point);
    else if (button.closest('[class*="st-key-inspect_"]')) activate("Data Explorer", point);
  }, { capture: true });

  document.addEventListener("change", event => {
    const input = event.target;
    if (input instanceof Element && input.matches('.st-key-navigation input:checked')) {
      activate(input.closest("label").textContent.trim());
    }
  }, { capture: true });

  const observer = new MutationObserver(records => {
    if (!flow) return;
    const relevant = records.some(record => !record.target.closest?.(".rp-page-cover, .rp-loading-status"));
    if (!relevant) return;
    if (records.some(record => record.attributeName === "data-test-script-state"
        && (record.oldValue === "running" || flow.app.getAttribute("data-test-script-state") === "running"))) {
      flow.sawRunning = true;
    }
    schedule();
  });
  observer.observe(document.body, { subtree: true, childList: true, attributes: true, attributeOldValue: true,
    attributeFilter: ["data-test-script-state", "data-test-connection-state"] });
  window.addEventListener("resize", () => { if (flow) clear(); }, { passive: true });
  document.addEventListener("scroll", event => {
    if (flow?.leaving && event.target === flow.main) clear();
    else if (wave && event.target === main()) stopRipple();
  }, { capture: true, passive: true });
  window.addEventListener("pagehide", clear);
  document.addEventListener("pointerdown", stopRipple, { capture: true, passive: true });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) { stopRipple(); if (flow?.leaving) clear(); }
  });
  function stopVisualMotion() {
    stopRipple();
    if (flow?.leaving) clear();
  }
  document.addEventListener("keydown", stopVisualMotion, { capture: true });
  reducedMotion.addEventListener("change", () => { if (reducedMotion.matches) stopVisualMotion(); });
})();
