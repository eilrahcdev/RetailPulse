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

  const pill = document.createElement("div");
  pill.className = "rp-page-waiting-pill";
  pill.setAttribute("aria-hidden", "true");
  pill.inert = true;
  document.body.append(pill);

  let flow;
  let scheduled = false;
  let activation;
  let activationTimer;
  let lastRunningAt = 0;

  const app = () => document.querySelector(".stApp");
  const main = () => app()?.querySelector('[data-testid="stMain"]');
  const content = () => main()?.querySelector('[data-testid="stMainBlockContainer"]') || main();
  const scene = () => main()?.querySelector("[data-rp-scene]")?.dataset.rpScene;
  const immediate = () => reducedMotion.matches || root.dataset.rpInput === "keyboard" || document.hidden;

  function clear() {
    if (!flow) return;
    clearTimeout(flow.unconfirmed);
    clearTimeout(flow.pillTimer);
    clearTimeout(flow.release);
    if (flow.entrance) {
      flow.entrance.onfinish = null;
      flow.entrance.oncancel = null;
      flow.entrance.cancel();
    }
    if (flow.busy === null) flow.main.removeAttribute("aria-busy");
    else flow.main.setAttribute("aria-busy", flow.busy);
    flow.app.removeAttribute("data-rp-page-phase");
    pill.classList.remove("rp-visible");
    pill.textContent = "";
    status.textContent = "";
    flow = undefined;
  }

  function showPillSoon(currentFlow, label) {
    clearTimeout(currentFlow.pillTimer);
    pill.classList.remove("rp-visible");
    currentFlow.pillTimer = setTimeout(() => {
      if (flow !== currentFlow || currentFlow.leaving) return;
      pill.textContent = label;
      pill.classList.add("rp-visible");
    }, 280);
  }

  function begin(target, startedAt) {
    const current = app();
    const source = main();
    const container = content();
    if (!current || !source || !container || !scene() || document.getElementById("rp-startup")) return;
    if (!flow && target === scene()) return;
    if (flow && !flow.leaving && flow.target === target) return;

    const tokens = getComputedStyle(root);
    const duration = parseFloat(tokens.getPropertyValue("--rp-page-fade")) || 150;
    const easeOut = tokens.getPropertyValue("--rp-ease-out").trim() || "cubic-bezier(0.23, 1, 0.32, 1)";

    if (flow?.leaving) {
      clear();
    }
    const isRunning = current.getAttribute("data-test-script-state") === "running";
    const sawRecentRun = isRunning || lastRunningAt >= startedAt;
    if (!flow) {
      flow = {
        app: current,
        main: source,
        container,
        busy: source.getAttribute("aria-busy"),
        sawRunning: sawRecentRun,
        settledAt: 0,
        leaving: false,
        duration,
        easeOut,
        target,
        startedAt,
      };
      current.setAttribute("data-rp-page-phase", "waiting");
      source.setAttribute("aria-busy", "true");
    } else {
      flow.target = target;
      flow.startedAt = startedAt;
      flow.sawRunning = flow.sawRunning || sawRecentRun;
      flow.settledAt = 0;
    }

    const label = `Opening ${target || "page"}…`;
    status.textContent = label;
    if (!immediate()) showPillSoon(flow, label);

    clearTimeout(flow.unconfirmed);
    const currentFlow = flow;
    flow.unconfirmed = setTimeout(() => {
      if (flow !== currentFlow || currentFlow.leaving) return;
      if (scene() === currentFlow.target) { reveal(); return; }
      if (currentFlow.sawRunning) return;
      const selected = document.querySelector(".st-key-navigation input:checked")?.closest("label")?.textContent.trim();
      if (selected === currentFlow.target && scene() !== currentFlow.target) {
        currentFlow.unconfirmed = setTimeout(() => {
          if (flow === currentFlow && !currentFlow.leaving && !currentFlow.sawRunning) clear();
        }, 1400);
      } else {
        clear();
      }
    }, 600);

    schedule();
  }

  function reveal() {
    if (!flow || flow.leaving) return;
    flow.leaving = true;
    clearTimeout(flow.unconfirmed);
    clearTimeout(flow.pillTimer);
    pill.classList.remove("rp-visible");
    pill.textContent = "";
    status.textContent = "";

    const currentFlow = flow;
    const target = content() || currentFlow.container;
    const startOpacity = parseFloat(getComputedStyle(target).opacity);
    const fromOpacity = Number.isFinite(startOpacity) ? Math.min(startOpacity, 0.85) : 0.55;

    if (currentFlow.busy === null) currentFlow.main.removeAttribute("aria-busy");
    else currentFlow.main.setAttribute("aria-busy", currentFlow.busy);

    if (currentFlow.main.scrollTop > 0 || currentFlow.main.scrollLeft > 0) {
      currentFlow.main.scrollTo({ top: 0, left: 0, behavior: "instant" });
    }

    if (immediate() || typeof target.animate !== "function") {
      clear();
      return;
    }

    currentFlow.app.setAttribute("data-rp-page-phase", "revealing");
    const complete = () => { if (flow === currentFlow) clear(); };
    currentFlow.entrance = target.animate(
      [
        { opacity: fromOpacity, transform: "translateY(6px)" },
        { opacity: 1, transform: "translateY(0)" },
      ],
      { duration: currentFlow.duration, easing: currentFlow.easeOut, fill: "none" },
    );
    currentFlow.entrance.onfinish = complete;
    currentFlow.release = setTimeout(complete, currentFlow.duration + 60);
  }

  function check() {
    scheduled = false;
    if (!flow) return;
    if (flow.app !== app() || !flow.main.isConnected
        || flow.app.getAttribute("data-test-connection-state") !== "CONNECTED") {
      clear();
      return;
    }
    if (flow.leaving) return;

    const scriptState = flow.app.getAttribute("data-test-script-state");
    if (scriptState === "running") {
      flow.sawRunning = true;
      flow.settledAt = 0;
      return;
    }

    const currentScene = scene();
    const hasError = Boolean(flow.main.querySelector('[data-testid="stException"]'));
    const targetReady = !flow.target || currentScene === flow.target || hasError;

    if (targetReady && (flow.sawRunning || currentScene === flow.target || hasError)) {
      reveal();
      return;
    }
    if (flow.sawRunning) {
      // Allow a brief window for React to commit the new scene before falling back on a rejected rerun.
      const now = performance.now();
      if (!flow.settledAt) flow.settledAt = now;
      if (now - flow.settledAt >= 60) reveal();
      else schedule();
    }
  }

  function schedule() {
    if (!scheduled && flow) {
      scheduled = true;
      requestAnimationFrame(check);
    }
  }

  function activate(target) {
    if (!target) return;
    const startedAt = performance.now();
    activation = { target, startedAt };
    if (activationTimer !== undefined) return;
    activationTimer = setTimeout(() => {
      activationTimer = undefined;
      const next = activation;
      activation = undefined;
      begin(next.target, next.startedAt);
    }, 0);
  }

  document.addEventListener("click", event => {
    const target = event.target instanceof Element ? event.target : event.target.parentElement;
    if (!target) return;
    const label = target.closest(".st-key-navigation label");
    if (label) {
      if (!label.querySelector("input")?.checked) activate(label.textContent.trim());
      return;
    }
    const button = target.closest("button");
    if (!button || button.disabled) return;
    const destination = Object.keys(destinations).find(key => button.closest(`.st-key-${key}`));
    if (destination) activate(destinations[destination]);
    else if (button.closest(".st-key-drilldown_back")) activate(button.textContent.replace(/^.*Back to /, "").trim());
    else if (button.closest('[class*="st-key-inspect_"]')) activate("Data Explorer");
  }, { capture: true });

  document.addEventListener("change", event => {
    const input = event.target;
    if (input instanceof Element && input.matches(".st-key-navigation input:checked")) {
      activate(input.closest("label")?.textContent.trim());
    }
  }, { capture: true });

  const observer = new MutationObserver(records => {
    for (const record of records) {
      if (record.attributeName === "data-test-script-state") {
        const current = app();
        if (record.oldValue === "running" || current?.getAttribute("data-test-script-state") === "running") {
          lastRunningAt = performance.now();
          if (flow) flow.sawRunning = true;
        }
      }
    }
    if (!flow) return;
    const relevant = records.some(record => !record.target.closest?.(".rp-loading-status, .rp-page-waiting-pill"));
    if (relevant) schedule();
  });
  observer.observe(document.body, {
    subtree: true,
    childList: true,
    attributes: true,
    attributeOldValue: true,
    attributeFilter: ["data-test-script-state", "data-test-connection-state"],
  });

  window.addEventListener("pagehide", clear);
  document.addEventListener("visibilitychange", () => {
    if (document.hidden && flow?.leaving) clear();
  });
  function stopVisualMotion() {
    if (flow?.leaving) clear();
  }
  document.addEventListener("keydown", stopVisualMotion, { capture: true });
  reducedMotion.addEventListener("change", () => { if (reducedMotion.matches) stopVisualMotion(); });
})();
