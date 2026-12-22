/**
 * UroVivia 1-Line Floating Urology Clinic Chat Widget
 * Usage:
 *   <script src="https://urovivia.com/static/widget.js"
 *           data-clinic="Your Urology Clinic"
 *           data-color="#1e4d6b"
 *           data-book="https://yourclinic.com/book"></script>
 */
(function () {
  if (window.__uroViviaWidgetLoaded) return;
  window.__uroViviaWidgetLoaded = true;

  var scriptEl =
    document.currentScript ||
    document.querySelector('script[src*="widget.js"]');

  var origin = "https://urovivia.com";
  if (scriptEl && scriptEl.src) {
    try {
      origin = new URL(scriptEl.src).origin;
    } catch (_) {}
  }

  var clinic = (scriptEl && scriptEl.getAttribute("data-clinic")) || "";
  var color = (scriptEl && scriptEl.getAttribute("data-color")) || "#1e4d6b";
  if (!/^#[0-9a-fA-F]{6}$/.test(color)) color = "#1e4d6b";
  var bookUrl = (scriptEl && scriptEl.getAttribute("data-book")) || "";
  var ctaLabel = (scriptEl && scriptEl.getAttribute("data-cta")) || "";
  var position =
    (scriptEl && scriptEl.getAttribute("data-position")) === "left"
      ? "left"
      : "right";
  var label =
    (scriptEl && scriptEl.getAttribute("data-label")) ||
    (clinic ? clinic + " Assistant" : "UroVivia");

  var params = new URLSearchParams();
  params.set("embed", "1");
  if (clinic) params.set("clinic", clinic);
  if (color !== "#1e4d6b") params.set("color", color);
  if (bookUrl) params.set("book", bookUrl);
  if (ctaLabel) params.set("cta", ctaLabel);

  var iframeSrc = origin + "/?" + params.toString();

  var style = document.createElement("style");
  style.textContent = [
    ".uv-launcher{position:fixed;bottom:22px;" +
      position +
      ":22px;z-index:2147483000;display:flex;align-items:center;gap:10px;background:" +
      color +
      ";color:#fff;border:none;border-radius:999px;padding:12px 18px;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;font-size:14px;font-weight:600;cursor:pointer;box-shadow:0 10px 28px rgba(15,35,52,0.24);transition:transform .15s ease,box-shadow .15s ease;}",
    ".uv-launcher:hover{transform:translateY(-2px);box-shadow:0 14px 32px rgba(15,35,52,0.3);}",
    ".uv-launcher-icon{font-size:16px;line-height:1;}",
    ".uv-drawer{position:fixed;bottom:84px;" +
      position +
      ":22px;z-index:2147483001;width:420px;max-width:calc(100vw - 24px);height:660px;max-height:calc(100vh - 110px);background:#fff;border-radius:18px;box-shadow:0 22px 60px rgba(15,35,52,0.28);border:1px solid #d7e3ec;overflow:hidden;display:none;flex-direction:column;}",
    ".uv-drawer.uv-open{display:flex;}",
    ".uv-drawer-bar{display:flex;align-items:center;justify-content:space-between;padding:10px 14px;background:" +
      color +
      ";color:#fff;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;font-size:13px;font-weight:600;}",
    ".uv-close{background:rgba(255,255,255,0.2);color:#fff;border:none;border-radius:8px;width:28px;height:28px;cursor:pointer;font-size:14px;line-height:1;}",
    ".uv-close:hover{background:rgba(255,255,255,0.32);}",
    ".uv-iframe{flex:1;width:100%;border:none;background:#f5f8fa;}",
    "@media(max-width:520px){.uv-drawer{bottom:0;left:0;right:0;width:100vw;max-width:100vw;height:90vh;max-height:90vh;border-radius:16px 16px 0 0;}}",
  ].join("");
  document.head.appendChild(style);

  var drawer = document.createElement("div");
  drawer.className = "uv-drawer";
  drawer.setAttribute("role", "dialog");
  drawer.setAttribute("aria-label", label);

  var bar = document.createElement("div");
  bar.className = "uv-drawer-bar";
  var titleSpan = document.createElement("span");
  titleSpan.textContent = "✦ " + label;
  var closeBtn = document.createElement("button");
  closeBtn.type = "button";
  closeBtn.className = "uv-close";
  closeBtn.setAttribute("aria-label", "Close chat");
  closeBtn.textContent = "✕";
  bar.appendChild(titleSpan);
  bar.appendChild(closeBtn);

  var iframe = document.createElement("iframe");
  iframe.className = "uv-iframe";
  iframe.setAttribute("title", label);
  iframe.setAttribute("allow", "microphone");
  var loaded = false;

  drawer.appendChild(bar);
  drawer.appendChild(iframe);

  var launcher = document.createElement("button");
  launcher.type = "button";
  launcher.className = "uv-launcher";
  launcher.setAttribute("aria-label", "Open " + label);
  launcher.innerHTML =
    '<span class="uv-launcher-icon" aria-hidden="true">✦</span><span></span>';
  launcher.querySelector("span:last-child").textContent = label;

  function toggleDrawer(forceOpen) {
    var shouldOpen =
      typeof forceOpen === "boolean"
        ? forceOpen
        : !drawer.classList.contains("uv-open");
    if (shouldOpen && !loaded) {
      iframe.src = iframeSrc;
      loaded = true;
    }
    drawer.classList.toggle("uv-open", shouldOpen);
  }

  launcher.addEventListener("click", function () {
    toggleDrawer();
  });
  closeBtn.addEventListener("click", function () {
    toggleDrawer(false);
  });

  document.body.appendChild(drawer);
  document.body.appendChild(launcher);
})();
