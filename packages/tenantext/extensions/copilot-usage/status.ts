import { copilotProvider, detectCopilotCredentials, SOURCE_LABELS, withheldTokens, type CopilotCredential, type CopilotSourceId, type DetectOptions } from "./detect.ts";
import type { CopilotUsageSettings } from "./settings.ts";
import { fetchCopilotUsage, type CopilotUsageResult, type CopilotWindow } from "./usage.ts";

export const COPILOT_STATUS_EVENT = "tenantext:copilot:status";
export const COPILOT_REFRESH_EVENT = "tenantext:copilot:refresh";

/** Public bus shape. `absent`: the meter is off, Pi has no Copilot provider, or the settings cannot be read. Nothing is sent, and the footer shows nothing. */
export interface CopilotStatusSnapshot {
	checkedAt: number;
	staleAfter: number;
	state: "ok" | "error" | "absent";
	source?: CopilotSourceId;
	plan?: string;
	windows: CopilotWindow[];
	/** Each bucket that GitHub sent is unlimited. */
	unlimited?: boolean;
	error?: string;
	/** One line for each token variable that was not sent: why, and the setting that allows it. It holds no token. */
	withheld?: string[];
}
/** `credential`: only the accepted one. A refused token is not kept; `tried` names its source. */
export interface CopilotProbe { withheld?: string[]; credential?: CopilotCredential; result?: CopilotUsageResult; tried: { source: CopilotSourceId; detail: string; error?: string }[] }
export type Fetcher = (credential: CopilotCredential, signal: AbortSignal) => Promise<CopilotUsageResult>;

/** What turns the meter on: `mode on` or the Copilot provider of Pi. Undefined: the meter sends nothing. `auto` needs a provider, and each mode needs settings that can be read. */
export const meterProvider = (settings: CopilotUsageSettings, detect: DetectOptions): string | undefined =>
	settings.mode === "off" || settings.unreadable ? undefined : settings.mode === "on" ? "mode on" : copilotProvider(detect);
/** Everything that decides whether a token may go out, and to which host. A search ends when this is not the value of its start any more. */
export function sendRules(settings: CopilotUsageSettings, detect: DetectOptions): string | undefined {
	const provider = meterProvider(settings, detect);
	return provider && JSON.stringify([provider, settings.sources, settings.domain, settings.tokenHosts]);
}

/**
 * Try each detected credential until one is accepted. A network failure stops the walk: the next token would fail the same way.
 * `allowed` is asked directly before each request: `gh` and the requests take time, and the settings can change meanwhile.
 */
export async function probeCopilot(detect: DetectOptions, signal: AbortSignal, allowed: () => boolean, fetcher: Fetcher = fetchCopilotUsage, preferred?: CopilotCredential): Promise<CopilotProbe> {
	const tried: CopilotProbe["tried"] = [];
	const withheld = withheldTokens(detect);
	const found = await detectCopilotCredentials(detect);
	// The last good login goes first, but only when this search finds it again for the same host: a remembered token alone is never sent.
	const first = found.find(c => c.token === preferred?.token && c.domain === preferred.domain);
	const candidates = first ? [first, ...found.filter(c => c !== first)] : found;
	let last: CopilotProbe = { tried, withheld };
	for (const credential of candidates) {
		if (signal.aborted || !allowed()) break;
		const result = await fetcher(credential, signal);
		tried.push({ source: credential.source, detail: credential.detail, error: result.success ? undefined : result.error });
		if (result.success) return { credential, result, tried, withheld };
		last = { result, tried, withheld };
		if (!result.auth) break;
	}
	return last;
}

export interface CopilotStatusOptions {
	settings: () => CopilotUsageSettings;
	detect: (settings: CopilotUsageSettings) => DetectOptions;
	emit: (event: string, value: unknown) => void;
	fetcher?: Fetcher;
	clock?: () => number;
}
export function createCopilotStatus(options: CopilotStatusOptions) {
	const clock = options.clock ?? Date.now;
	let snapshot: CopilotStatusSnapshot = { checkedAt: 0, staleAfter: 300_000, state: "absent", windows: [] };
	let credential: CopilotCredential | undefined;
	let probe: CopilotProbe | undefined;
	let pending: Promise<CopilotStatusSnapshot> | undefined;
	let controller: AbortController | undefined;
	let stopped = false;
	/** The `sendRules` of the last search. */
	let asked: string | undefined;
	const publish = () => { if (!stopped) options.emit(COPILOT_STATUS_EVENT, structuredClone(snapshot)); };
	const currentRules = () => { const settings = options.settings(); return sendRules(settings, options.detect(settings)); };
	const refresh = (force = false, minimumMs?: number): Promise<CopilotStatusSnapshot> => {
		const settings = options.settings(), detect = options.detect(settings);
		const rules = stopped ? undefined : sendRules(settings, detect);
		// A search under other rules sends nothing more, and its answer replaces nothing.
		if (rules !== asked) { controller?.abort(); controller = undefined; pending = undefined; }
		if (!rules) {
			asked = undefined; probe = undefined; credential = undefined;
			snapshot = { checkedAt: clock(), staleAfter: 300_000, state: "absent", windows: [], error: settings.mode === "off" ? "Meter off" : settings.unreadable ? "The settings file cannot be read or parsed. No login is sent until it is repaired" : "No Copilot provider configured in Pi" };
			publish(); return Promise.resolve(snapshot);
		}
		if (pending) return pending;
		const age = clock() - snapshot.checkedAt;
		if (!force && rules === asked && snapshot.checkedAt && age < (minimumMs ?? settings.pollSeconds * 1000)) { publish(); return Promise.resolve(snapshot); }
		asked = rules;
		const own = controller = new AbortController();
		const allowed = () => !own.signal.aborted && currentRules() === rules;
		return pending = (async () => {
			try {
				const found = await probeCopilot(detect, own.signal, allowed, options.fetcher, credential);
				if (stopped) return snapshot;
				if (allowed()) {
					probe = found;
					const staleAfter = settings.pollSeconds * 2000;
					if (found.result?.success) {
						credential = found.credential;
						const usage = found.result.usage;
						snapshot = { checkedAt: clock(), staleAfter, state: "ok", source: credential!.source, plan: usage.plan, windows: usage.windows, unlimited: usage.unlimited, withheld: found.withheld };
					} else {
						credential = undefined;
						// A configured provider that yields no quota is worth a chip: the user expects the meter.
						snapshot = { checkedAt: clock(), staleAfter, state: "error", windows: [],
							error: found.result && !found.result.success ? found.result.error : found.withheld ? "No Copilot credential for this host" : "No Copilot credential found", withheld: found.withheld };
					}
					publish();
					return snapshot;
				}
			} catch { return snapshot; }
			finally { if (controller === own) { pending = undefined; controller = undefined; } }
			return refresh(); // The rules changed: the caller gets the answer of the new ones.
		})();
	};
	return {
		refresh,
		snapshot: () => snapshot,
		stop() { stopped = true; controller?.abort(); },
		report(): string {
			const settings = options.settings();
			const lines = [`## Copilot usage`, ""];
			if (!settings.unreadable) lines.push(`- Mode: ${settings.mode}. Provider: ${meterProvider(settings, options.detect(settings)) ?? "not configured in Pi"}. Sources: ${settings.sources.join(", ")}.${settings.domain ? ` Domain: ${settings.domain}.` : ""}`);
			if (snapshot.state === "ok" && snapshot.source) lines.push(`- Source: ${SOURCE_LABELS[snapshot.source]}.${snapshot.plan ? ` Plan: ${snapshot.plan}.` : ""}`);
			else lines.push(`- State: ${snapshot.state}${snapshot.error ? ` (${snapshot.error})` : ""}.`);
			for (const t of probe?.tried ?? []) lines.push(`- Tried ${SOURCE_LABELS[t.source]} (${t.detail}): ${t.error ?? "accepted"}.`);
			for (const line of snapshot.withheld ?? []) lines.push(`- ${line}`);
			if (snapshot.windows.length) {
				lines.push("", "| Quota | Remaining | Used / entitlement | Reset |", "| --- | ---: | --- | --- |");
				for (const w of snapshot.windows) {
					const counts = w.entitlement !== undefined && w.remaining !== undefined ? `${Math.round(w.entitlement - w.remaining)} / ${Math.round(w.entitlement)}${w.overagePermitted ? " (overage on)" : ""}` : "—";
					lines.push(`| ${w.label} | ${w.remainingPercent.toFixed(0)}% | ${counts} | ${w.resetsAt ?? "not reported"} |`);
				}
			} else if (snapshot.state === "ok") lines.push(snapshot.unlimited ? "- Every quota on this plan is unlimited." : "- GitHub reported no quota to show.");
			return lines.join("\n");
		},
	};
}
