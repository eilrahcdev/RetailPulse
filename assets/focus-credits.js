(() => {
  let scheduled = false;
  function finish() {
    observer.disconnect();
    window.removeEventListener("pagehide", finish);
  }
  function check() {
    scheduled = false;
    const app = document.querySelector(".stApp");
    if (document.querySelector('[data-testid="stException"]')) return finish();
    if (app?.getAttribute("data-test-script-state") !== "notRunning") return;
    if (app?.getAttribute("data-rp-page-phase") === "waiting") return;
    if (document.querySelector("h1")?.textContent !== "Sales Analysis") return finish();
    const panel = document.querySelector(".st-key-panel_returns");
    const heading = panel?.querySelector("h2");
    if (!heading) return;
    heading.setAttribute("tabindex", "-1");
    heading.focus({ preventScroll: true });
    panel.scrollIntoView({ behavior: "instant", block: "start" });
    finish();
  }
  function schedule() {
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(check);
  }
  const observer = new MutationObserver(schedule);
  observer.observe(document.body, { childList: true, subtree: true, attributes: true,
    attributeFilter: ["data-test-script-state", "data-rp-page-phase"] });
  window.addEventListener("pagehide", finish, { once: true });
  schedule();
})();
