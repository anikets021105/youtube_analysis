(() => {
  const EXIT_MS = 220;

  function isInternalNavigation(link) {
    if (!link || !link.href) return false;
    if (link.target && link.target !== "_self") return false;
    if (link.hasAttribute("download")) return false;
    const href = link.getAttribute("href") || "";
    if (!href || href.startsWith("#") || href.startsWith("javascript:")) return false;

    try {
      const url = new URL(link.href, window.location.href);
      return url.origin === window.location.origin;
    } catch {
      return false;
    }
  }

  function setup() {
    document.body.classList.add("transition-enabled");

    requestAnimationFrame(() => {
      document.body.classList.add("page-ready");
    });

    document.addEventListener("click", (event) => {
      const link = event.target.closest("a");
      if (!isInternalNavigation(link)) return;
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;

      const current = new URL(window.location.href);
      const target = new URL(link.href, window.location.href);
      if (current.pathname === target.pathname && current.search === target.search && current.hash === target.hash) return;

      event.preventDefault();
      document.body.classList.remove("page-ready");
      document.body.classList.add("page-exit");

      window.setTimeout(() => {
        window.location.href = target.href;
      }, EXIT_MS);
    });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", setup);
  } else {
    setup();
  }
})();
