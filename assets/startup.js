(() => {
  const skeleton = document.getElementById("rp-startup");
  if (!skeleton) return;
  let scheduled = false;

  function finish() {
    observer.disconnect();
    window.removeEventListener("pagehide", finish);
    skeleton.remove();
  }

  function check() {
    scheduled = false;
    const app = document.querySelector(".stApp");
    const loading = document.querySelector('.st-key-workbook_loading [data-rp-skeleton-complete="true"]');
    const pageReady = document.querySelector("h1")
      && app?.getAttribute("data-test-script-state") === "notRunning";
    const loadingReady = loading && app?.getAttribute("data-rp-loading") === "true"
      && getComputedStyle(loading).visibility === "visible";
    const errorVisible = document.querySelector('[data-testid="stException"], [role="dialog"], [role="alertdialog"]');
    if (pageReady || loadingReady || errorVisible) finish();
  }

  function schedule() {
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(check);
  }

  const observer = new MutationObserver(schedule);
  observer.observe(document.body, {
    childList: true, subtree: true, attributes: true,
    attributeFilter: ["data-test-script-state", "data-rp-loading"],
  });
  window.addEventListener("pagehide", finish, { once: true });
  schedule();
})();
