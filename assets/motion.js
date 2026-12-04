(() => {
  const root = document.documentElement;
  if (root.dataset.rpMotionReady) return;

  root.dataset.rpMotionReady = "true";
  root.dataset.rpInput = "pointer";

  function placeTheme() {
    if (!document.querySelector('.stApp')) return;
    // Keep the one shared stylesheet after Emotion's initial insertion point.
    const stylesheet = document.querySelector('link[href*="/retailpulse-assets/styles.css"]');
    if (stylesheet) document.head.append(stylesheet);
    themeObserver.disconnect();
  }
  const themeObserver = new MutationObserver(placeTheme);
  themeObserver.observe(document.body, { childList: true, subtree: true });
  placeTheme();

  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
  const scenes = new Set();
  const mountedMarks = new WeakSet();
  const animations = new Set();
  const tokens = getComputedStyle(root);
  const easing = tokens.getPropertyValue("--rp-ease-settle").trim();
  const signalDuration = parseFloat(tokens.getPropertyValue("--rp-signal"));
  const stagger = parseFloat(tokens.getPropertyValue("--rp-stagger"));
  let scheduled = false;

  function stopMotion() {
    animations.forEach(animation => animation.cancel());
    animations.clear();
  }

  function animate(element, frames, delay = 0) {
    if (!element || typeof element.animate !== "function") return;
    const animation = element.animate(frames, { duration: signalDuration, delay, easing, fill: "backwards" });
    animations.add(animation);
    animation.onfinish = animation.oncancel = () => animations.delete(animation);
  }

  function revealMark(mark) {
    if (mountedMarks.has(mark)) return;
    mountedMarks.add(mark);
    const scene = mark.dataset.rpScene;
    const seen = scenes.has(scene);
    scenes.add(scene);
    if (seen || reducedMotion.matches || root.dataset.rpInput === "keyboard" || document.hidden
        || mark.closest(".rp-page-cover, .rp-page-ripple") || document.querySelector('.stApp[data-rp-page-phase]')) return;

    mark.querySelectorAll(".rp-signal-bars span").forEach((bar, index) => {
      animate(bar, [
        { transform: "scaleY(0.85)", opacity: 0.65 },
        { transform: "scaleY(1)", opacity: 1 },
      ], index * stagger);
    });
    animate(mark.querySelector(".rp-signal-sweep"), [
      { transform: "scaleX(0.65)", opacity: 0.3 },
      { transform: "scaleX(1)", opacity: 0.65 },
    ], stagger);
    animate(mark.querySelector(".rp-signal-point"), [
      { transform: "scale(0.9)", opacity: 0 },
      { transform: "scale(1)", opacity: 1 },
    ], 2 * stagger);
  }

  function schedule() {
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(() => {
      scheduled = false;
      document.querySelectorAll(".rp-motion-mark").forEach(revealMark);
    });
  }

  const observer = new MutationObserver(records => {
    const relevant = records.some(record => [...record.addedNodes].some(node => node.nodeType === Node.ELEMENT_NODE
      && !node.matches('.rp-page-cover, .rp-page-ripple')
      && (node.matches(".rp-motion-mark") || node.querySelector(".rp-motion-mark"))));
    if (relevant) schedule();
  });
  observer.observe(document.body, {
    childList: true, subtree: true,
  });

  document.addEventListener("pointerdown", () => {
    if (root.dataset.rpInput !== "pointer") root.dataset.rpInput = "pointer";
  }, { capture: true, passive: true });

  document.addEventListener("keydown", event => {
    if (!event.metaKey && !event.ctrlKey && !event.altKey && root.dataset.rpInput !== "keyboard") {
      root.dataset.rpInput = "keyboard";
      stopMotion();
    }
  }, { capture: true });

  reducedMotion.addEventListener("change", () => {
    if (reducedMotion.matches) stopMotion();
  });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) stopMotion();
  });
  schedule();
})();
