import { lstatSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { agentDir } from "../../src/agent-dir.ts";
import { normalizeDomain, SOURCE_ORDER, TOKEN_VARIABLES, type CopilotSourceId, type TokenHosts } from "./detect.ts";

/**
 * `auto` (default): probe only when Pi has a Copilot provider. `on`: probe always. `off`: never probe.
 */
export type CopilotMode = "auto" | "on" | "off";
export interface CopilotUsageSettings { mode: CopilotMode; sources: CopilotSourceId[]; domain?: string; tokenHosts?: TokenHosts; pollSeconds: number;
	/** The file is there, but it gives no settings, and there are no earlier ones: the other fields are defaults, and no login may go out. */
	unreadable?: true }
export const defaults: CopilotUsageSettings = { mode: "auto", sources: [...SOURCE_ORDER], pollSeconds: 300 };

export const copilotSettingsPath = (dir = agentDir()): string => join(dir, "copilot-usage", "settings.json");

export function parseCopilotSettings(value: unknown): CopilotUsageSettings {
	const out: CopilotUsageSettings = { ...defaults, sources: [...defaults.sources] };
	if (!value || typeof value !== "object") return out;
	const v = value as Record<string, unknown>;
	if (v.mode === "auto" || v.mode === "on" || v.mode === "off") out.mode = v.mode;
	if (Array.isArray(v.sources)) {
		const sources = SOURCE_ORDER.filter(s => (v.sources as unknown[]).includes(s));
		if (sources.length) out.sources = sources;
	}
	const domain = normalizeDomain(v.domain);
	if (domain) out.domain = domain;
	if (v.tokenHosts && typeof v.tokenHosts === "object") for (const name of TOKEN_VARIABLES) {
		const host = normalizeDomain((v.tokenHosts as Record<string, unknown>)[name]);
		if (host) (out.tokenHosts ??= {})[name] = host;
	}
	if (typeof v.pollSeconds === "number" && Number.isFinite(v.pollSeconds)) out.pollSeconds = Math.max(60, Math.min(3600, Math.floor(v.pollSeconds)));
	return out;
}
/**
 * After ENOENT: true only when no entry has this name. A link with no target, here or in place of a parent folder, is an entry.
 * Throws when an entry cannot be looked at.
 */
function isAbsent(path: string): boolean {
	if (lstatSync(path, { throwIfNoEntry: false })) return false;
	const parent = dirname(path);
	return Boolean(statSync(parent, { throwIfNoEntry: false })) || (parent !== path && isAbsent(parent));
}
/**
 * No file: the defaults. A file that cannot be read or parsed, for example half written or a link with no target: `previous`,
 * the last settings that the caller got, so that a repeated read never allows more. Without them the result is `unreadable`.
 */
export function loadCopilotSettings(path = copilotSettingsPath(), env: NodeJS.ProcessEnv = process.env, previous?: CopilotUsageSettings): CopilotUsageSettings {
	let settings: CopilotUsageSettings;
	try {
		let text: string;
		try { text = readFileSync(path, "utf8"); }
		catch (error) {
			if ((error as NodeJS.ErrnoException).code !== "ENOENT" || !isAbsent(path)) throw error;
			text = "{}";
		}
		const value: unknown = JSON.parse(text);
		if (!value || typeof value !== "object" || Array.isArray(value)) throw new Error("no settings object");
		settings = parseCopilotSettings(value);
	} catch {
		settings = previous ? { ...previous } : { ...parseCopilotSettings({}), unreadable: true };
	}
	const mode = env.TENANTEXT_COPILOT_USAGE;
	if (mode === "auto" || mode === "on" || mode === "off") settings.mode = mode;
	return settings;
}
