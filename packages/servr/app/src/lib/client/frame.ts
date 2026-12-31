import { beforeNavigate } from '$app/navigation';

// Call this in each page that another origin may show in a frame (the config key frameParent). There
// server/web/frame-links.js opens the links to other pages in a new tab and gives the test servrFrameLeaves. Any other
// change to such a page, for example a goto, also leaves the frame here: with no load, no policy of the server counts.
// Not in +layout.svelte: the router would then run before the boot of 200.html (vite.config.ts, the boot order).
export function guardFrame(): void {
	beforeNavigate(({ to, cancel }) => {
		const { servrFrameLeaves } = window as { servrFrameLeaves?: (url: URL) => boolean };
		if (!to || !servrFrameLeaves?.(to.url)) return;
		cancel();
		window.open(to.url, '_blank', 'noopener');
	});
}
