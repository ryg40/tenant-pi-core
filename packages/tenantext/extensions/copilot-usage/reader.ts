import { SOURCE_LABELS, type CopilotSourceId, type DetectOptions } from "./detect.ts";
import { copilotSettingsPath, loadCopilotSettings, type CopilotUsageSettings } from "./settings.ts";
import { meterProvider, probeCopilot, sendRules } from "./status.ts";
import { fetchCopilotUsage, type CopilotWindow } from "./usage.ts";

/** One reading of the Copilot meter for the doctor. The doctor imports only this module of the meter. */
export interface CopilotReading {
	path: string;
	settings: CopilotUsageSettings;
	/** `mode on` or the Pi provider. Undefined when the mode is off, the settings cannot be read or Pi has no Copilot provider; then nothing is probed. */
	provider?: string;
	/** The source that got a reading. Undefined when no credential got one. */
	source?: { id: CopilotSourceId; label: string; domain: string };
	plan?: string;
	windows: CopilotWindow[];
	/** Each bucket that GitHub sent is unlimited. */
	unlimited?: boolean;
	/** Each tried source as `<label>: <error or accepted>`. */
	tried: string[];
	/** Which token variables were not sent, why, and the setting that allows them. */
	withheld?: string[];
}
export interface CopilotReaderOptions {
	dir: string;
	env: NodeJS.ProcessEnv;
	readCredential: () => unknown;
	readPiSettings: () => unknown;
	fetcher?: typeof fetch;
	signal?: AbortSignal;
}

/** Read the settings and probe each local source read-only, as the meter does. No Pi import, no write. */
export async function readCopilotMeter(options: CopilotReaderOptions, previous?: CopilotUsageSettings): Promise<CopilotReading> {
	const path = copilotSettingsPath(options.dir);
	const settings = loadCopilotSettings(path, options.env, previous);
	let latest = settings;
	const reading: CopilotReading = { path, settings, windows: [], tried: [] };
	const detect = (s: CopilotUsageSettings): DetectOptions => ({ env: options.env, sources: s.sources, domain: s.domain, tokenHosts: s.tokenHosts, readPiCredential: options.readCredential, readPiSettings: options.readPiSettings });
	reading.provider = meterProvider(settings, detect(settings));
	if (!reading.provider) return reading;
	const rules = sendRules(settings, detect(settings));
	const allowed = () => { latest = loadCopilotSettings(path, options.env, latest); return sendRules(latest, detect(latest)) === rules; };
	const probe = await probeCopilot(detect(settings), options.signal ?? AbortSignal.timeout(20_000), allowed,
		(credential, signal) => fetchCopilotUsage(credential, signal, options.fetcher));
	if (!allowed()) return readCopilotMeter(options, latest);
	reading.tried = probe.tried.map(t => `${SOURCE_LABELS[t.source]}: ${t.error ?? "accepted"}`);
	reading.withheld = probe.withheld;
	if (probe.result?.success && probe.credential) {
		reading.source = { id: probe.credential.source, label: SOURCE_LABELS[probe.credential.source], domain: probe.credential.domain };
		reading.plan = probe.result.usage.plan;
		reading.windows = probe.result.usage.windows;
		reading.unlimited = probe.result.usage.unlimited;
	}
	return reading;
}
