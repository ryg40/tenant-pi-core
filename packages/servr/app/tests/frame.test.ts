// The links of a framed page: server/web/frame-links.js, which the server loads in the pages that the origin of the
// config key frameParent may frame. The defect that this test catches: a click on a link to another section, the archive
// or the viewer changes the page inside the frame, or a page with no frame gets other links than before.
import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import { describe, expect, it } from 'vitest';

const SCRIPT = readFileSync(new URL('../../server/web/frame-links.js', import.meta.url), 'utf8');
const ORIGIN = 'https://servr.example.org';

class Anchor {
	target = '';
	rel: string[] = [];
	relList = { add: (word: string) => this.rel.push(word) };
	constructor(readonly href: string, readonly download = false) {}
	hasAttribute = (name: string) => name === 'download' && this.download;
}

// Where a click on a link opens, in a page with the script: '_self' is the frame, '_blank' a new tab. A script can set
// the target of the link, or stop the click and call window.open.
function clicked(path: string, { framed = true, download = false } = {}): string {
	const link = new Anchor(new URL(path, ORIGIN).href, download);
	const listeners: Record<string, ((event: unknown) => void)[]> = {};
	const opened: string[] = [];
	const page: Record<string, unknown> = {
		URL,
		HTMLAnchorElement: Anchor,
		location: { origin: ORIGIN },
		addEventListener: (name: string, listener: (event: unknown) => void) => (listeners[name] ??= []).push(listener),
		open: (_: unknown, target = '_blank') => opened.push(target)
	};
	page.window = page;
	page.parent = framed ? {} : page;
	runInNewContext(SCRIPT, page);
	let stopped = false;
	const click = { target: link, composedPath: () => [link, {}], preventDefault: () => (stopped = true) };
	for (const listener of listeners.click ?? []) listener(click);
	return [...opened, ...(stopped ? [] : [link.target || '_self'])].join(' and ');
}

describe('links of a framed page', () => {
	it('opens a page that the frame may not show in a new tab, and keeps the others in the frame', () => {
		for (const path of ['/', '/artifactr/archive', '/v/abc', '/configuratr', '/travelr', '/memory/', '/walkr', '/login', '/logout', '/chat/s/t1', '//other.example.org/chat']) {
			expect(clicked(path), path).toBe('_blank');
		}
		for (const path of ['/artifactr', '/artifactr?page=2#main', '/chat', '/chat/t/t1']) {
			expect(clicked(path), path).toBe('_self');
		}
		expect(clicked('/d/abc', { download: true })).toBe('_self');
	});

	it('changes no link without a frame', () => {
		expect(clicked('/configuratr', { framed: false })).toBe('_self');
	});
});
