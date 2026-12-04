(() => {
  const icon = document.querySelector('link[rel="shortcut icon"]');
  if (!icon) return;
  const brandedHref = icon.getAttribute("href");
  const observer = new MutationObserver(() => {
    const url = new URL(icon.href, document.baseURI);
    if (url.origin === location.origin && url.pathname.endsWith("/favicon.png")) {
      icon.setAttribute("href", brandedHref);
    }
  });
  observer.observe(icon, { attributes: true, attributeFilter: ["href"] });
  window.addEventListener("pagehide", () => observer.disconnect(), { once: true });
})();
