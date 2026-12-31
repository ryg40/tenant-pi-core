// The links of a page that another origin shows in a frame (the config key frameParent). The server loads this classic
// script only in the pages that the origin may frame (FRAME_ROUTES in servr_server.py). In the frame, a link to any other
// page opens in a new tab. Without a frame the script does nothing.
"use strict";

(() => {
  if (window.parent === window) return;
  const stays = (url) => url.origin === location.origin
    && (url.pathname === "/artifactr" || url.pathname === "/chat" || url.pathname.startsWith("/chat/t/"));
  const leaves = (url) => /^https?:$/.test(url.protocol) && !stays(url);
  // The app asks this before it changes the page without a load (lib/client/frame.ts): no policy of the server counts then.
  window.servrFrameLeaves = leaves;
  // In the capture phase of the window, so the new target counts before the router of the app sees the click.
  addEventListener("click", (event) => {
    const link = event.composedPath().find((node) => node instanceof HTMLAnchorElement && node.href);
    if (!link || link.hasAttribute("download") || !leaves(new URL(link.href))) return;
    link.target = "_blank";
    link.relList.add("noopener");
  }, true);
})();
