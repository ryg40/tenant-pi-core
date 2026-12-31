import assert from "node:assert/strict";
import { chmodSync, mkdtempSync, mkdirSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import { stripTerminalSequences } from "@earendil-works/pi-tui";
import { presentAccounts } from "../extensions/codex-accounts/status.ts";
import { copilotProvider, detectCopilotCredentials, isGitHubToken } from "../extensions/copilot-usage/detect.ts";
import { copilotSettingsPath, loadCopilotSettings, parseCopilotSettings } from "../extensions/copilot-usage/settings.ts";
import { createCopilotStatus, probeCopilot, type CopilotStatusSnapshot } from "../extensions/copilot-usage/status.ts";
import { fetchCopilotUsage, parseCopilotUsage } from "../extensions/copilot-usage/usage.ts";
import { copilotStatus } from "../extensions/ops-footer/adapters.ts";
import { dashboardRows, dashboardSections, detailedReport } from "../extensions/ops-footer/render.ts";
import { defaults } from "../extensions/ops-footer/settings.ts";
import { buildView } from "../extensions/ops-footer/view.ts";
import { accountText, contextStub, healthy, NOW } from "./footer-fixtures.ts";

const TOKEN_A = `gho_${"a".repeat(36)}`, TOKEN_B = `ghu_${"b".repeat(36)}`;
const PAID = {
	copilot_plan: "individual", quota_reset_date_utc: "2026-10-01T00:00:00.000Z",
	quota_snapshots: {
		chat: { unlimited: true, entitlement: 0, remaining: 0, percent_remaining: 100 },
		completions: { unlimited: true, entitlement: 0, remaining: 0, percent_remaining: 100 },
		premium_interactions: { unlimited: false, entitlement: 300, remaining: 250, quota_remaining: 250.5, percent_remaining: 83.5, overage_permitted: false },
	},
};
const FREE = { access_type_sku: "free_limited_copilot", limited_user_reset_date: "2026-10-05", limited_user_quotas: { chat: 10, completions: 1500 }, monthly_quotas: { chat: 50, completions: 2000 } };

test("parses paid quota snapshots and drops unlimited buckets", () => {
	const usage = parseCopilotUsage(PAID);
	assert.equal(usage.plan, "individual");
	assert.deepEqual(usage.windows.map(w => w.label), ["premium"]);
	assert.equal(usage.windows[0].remainingPercent, 83.5);
	assert.equal(usage.windows[0].entitlement, 300);
	assert.equal(usage.windows[0].resetsAt, "2026-10-01T00:00:00.000Z");
});

test("parses the free plan from limited and monthly quotas", () => {
	const usage = parseCopilotUsage(FREE);
	assert.equal(usage.plan, "free");
	assert.deepEqual(usage.windows.map(w => [w.label, w.remainingPercent]), [["chat", 20], ["compl", 75]]);
	assert.equal(usage.windows[0].resetsAt, "2026-10-05T00:00:00.000Z");
});

test("detects credentials in priority order without duplicates", async () => {
	const home = mkdtempSync(join(tmpdir(), "copilot-home-"));
	try {
		mkdirSync(join(home, ".config", "github-copilot"), { recursive: true });
		writeFileSync(join(home, ".config", "github-copilot", "apps.json"), JSON.stringify({ "github.com:Iv1.x": { user: "someone", oauth_token: TOKEN_B } }));
		const found = await detectCopilotCredentials({
			home, env: { GH_TOKEN: TOKEN_A }, platform: "darwin",
			readPiCredential: () => ({ type: "oauth", refresh: TOKEN_A, access: "tid=x;exp=1", expires: 0 }),
			ghToken: async () => TOKEN_B,
		});
		assert.deepEqual(found.map(c => c.source), ["pi", "editor"]);
		assert.equal(found[0].domain, "github.com");
		const none = await detectCopilotCredentials({ home: join(home, "missing"), env: {}, readPiCredential: () => undefined, ghToken: async () => undefined });
		assert.deepEqual(none, []);
	} finally { rmSync(home, { recursive: true, force: true }); }
});

test("enterprise Pi logins use the enterprise API host", async () => {
	const [credential] = await detectCopilotCredentials({ env: {}, sources: ["pi"], readPiCredential: () => ({ type: "oauth", refresh: TOKEN_A, enterpriseUrl: "https://acme.ghe.com" }) });
	let url = "";
	const fetcher = (async (input: string | URL) => { url = String(input); return new Response(JSON.stringify(PAID)); }) as typeof fetch;
	const result = await fetchCopilotUsage(credential, undefined, fetcher);
	assert.equal(url, "https://api.acme.ghe.com/copilot_internal/user");
	assert.equal(result.success, true);
});

test("token shape check rejects prose and accepts GitHub token prefixes", () => {
	assert.equal(isGitHubToken(TOKEN_A), true);
	assert.equal(isGitHubToken("not a token"), false);
	assert.equal(isGitHubToken(`sk-${"a".repeat(40)}`), false);
});

test("probe falls through rejected tokens and stops on a network failure", async () => {
	const detect = { env: { COPILOT_GITHUB_TOKEN: TOKEN_A, GH_TOKEN: TOKEN_B }, sources: ["env" as const] };
	const calls: string[] = [];
	const ok = await probeCopilot(detect, new AbortController().signal, () => true, async c => {
		calls.push(c.detail);
		return c.token === TOKEN_A ? { success: false, error: "HTTP 404", auth: true } : { success: true, usage: parseCopilotUsage(PAID) };
	});
	assert.deepEqual(calls, ["COPILOT_GITHUB_TOKEN", "GH_TOKEN"]);
	assert.equal(ok.credential?.detail, "GH_TOKEN");
	const down = await probeCopilot(detect, new AbortController().signal, () => true, async () => ({ success: false, error: "Network request failed", auth: false }));
	assert.equal(down.tried.length, 1);
});

test("a GitHub token alone never turns the meter on", async () => {
	let calls = 0;
	const fetcher = async () => { calls++; return { success: true as const, usage: parseCopilotUsage(PAID) }; };
	const status = createCopilotStatus({ settings: () => parseCopilotSettings({}), emit: () => {}, fetcher,
		detect: () => ({ env: { GITHUB_TOKEN: TOKEN_A, GH_TOKEN: TOKEN_B }, readPiCredential: () => undefined, readPiSettings: () => ({ defaultProvider: "openai-codex" }), ghToken: async () => TOKEN_A }) });
	assert.equal((await status.refresh(true)).state, "absent");
	assert.equal(calls, 0, "no request without a configured Copilot provider");
	assert.match(status.report(), /not configured in Pi/);
});

test("Copilot provider signals: Pi login, COPILOT_GITHUB_TOKEN, default provider, enabled models", () => {
	assert.equal(copilotProvider({ env: {}, readPiCredential: () => ({ type: "oauth", refresh: TOKEN_A }) }), "Pi github-copilot login");
	assert.equal(copilotProvider({ env: { COPILOT_GITHUB_TOKEN: TOKEN_A } }), "COPILOT_GITHUB_TOKEN");
	assert.equal(copilotProvider({ env: {}, readPiSettings: () => ({ defaultProvider: "github-copilot" }) }), "Pi default provider");
	assert.equal(copilotProvider({ env: {}, readPiSettings: () => ({ enabledModels: ["github-copilot/claude-sonnet-5"] }) }), "Pi enabled models");
	assert.equal(copilotProvider({ env: { GITHUB_TOKEN: TOKEN_A, GH_TOKEN: TOKEN_A }, readPiSettings: () => ({ defaultProvider: "openai-codex", enabledModels: ["openai-codex/gpt-6-sol"] }) }), undefined);
});

test("a configured provider that yields no quota shows an error; off and absent stay silent", async () => {
	const events: CopilotStatusSnapshot[] = [];
	const reject = async () => ({ success: false as const, error: "HTTP 401", auth: true });
	const loud = createCopilotStatus({ settings: () => parseCopilotSettings({}), detect: () => ({ env: {}, sources: ["pi"], readPiCredential: () => ({ type: "oauth", refresh: TOKEN_A }) }), emit: (_e, v) => events.push(v as CopilotStatusSnapshot), fetcher: reject });
	assert.equal((await loud.refresh(true)).state, "error");
	const forced = createCopilotStatus({ settings: () => parseCopilotSettings({ mode: "on" }), detect: () => ({ env: { GH_TOKEN: TOKEN_A }, sources: ["env"] }), emit: () => {}, fetcher: reject });
	assert.equal((await forced.refresh(true)).state, "error", "mode on probes generic GitHub tokens too");
	const off = createCopilotStatus({ settings: () => parseCopilotSettings({ mode: "off" }), detect: () => ({ env: { COPILOT_GITHUB_TOKEN: TOKEN_A } }), emit: () => {}, fetcher: reject });
	assert.equal((await off.refresh(true)).state, "absent");
	assert.ok(!JSON.stringify(events).includes(TOKEN_A), "tokens never cross the event bus");
});

test("footer shows a Copilot chip after the Codex accounts and hides it when absent", async () => {
	const status = createCopilotStatus({ settings: () => parseCopilotSettings({}), detect: () => ({ env: { COPILOT_GITHUB_TOKEN: TOKEN_A }, sources: ["env"] }), emit: () => {}, clock: () => NOW,
		fetcher: async () => ({ success: true, usage: parseCopilotUsage(PAID) }) });
	const snapshot = await status.refresh(true);
	const data = healthy();
	data.copilot = copilotStatus(snapshot, NOW);
	assert.ok(data.copilot);
	const view = buildView(data, contextStub().state(), defaults, NOW);
	assert.deepEqual(view.quota?.accounts.map(a => a.label), ["Codex1", "Codex2", "Copilot"]);
	const rows = dashboardRows(data, contextStub(), defaults, 200, undefined, NOW).map(stripTerminalSequences).join("\n");
	assert.match(rows, /Copilot \[premium 84%\]/);
	assert.match(accountText(rows.split("\n"), "Codex2"), /◂ routed$/, "the route follows the Codex account it names");
	assert.doesNotMatch(rows, /^Copilot .*(routed|→)/m, "the Copilot row never carries the Codex route");
	assert.match(detailedReport(data, contextStub(), NOW), /Copilot: ok; premium 84% \(50\/300 used\)/);
	assert.equal(copilotStatus({ ...snapshot, state: "absent", windows: [] }, NOW), undefined);
	// A Copilot-only machine: no Codex group at all.
	data.limits = undefined;
	const alone = dashboardRows(data, contextStub(), defaults, 120, undefined, NOW).map(stripTerminalSequences).join("\n");
	assert.match(alone, /Copilot \[premium 84%\]/);
	assert.doesNotMatch(alone, /Codex/);
	const { below } = dashboardSections(data, contextStub(), defaults, 120, undefined, NOW);
	assert.equal(below.length, 2, "location row and one Copilot row");
	assert.match(stripTerminalSequences(below[1]), /^Copilot \[premium 84%\]/);
});

test("a used-up allowance shows 0% and its used count, and is never called unlimited", async () => {
	const open = { unlimited: true, has_quota: true, entitlement: 0 };
	const usedUp = { unlimited: false, has_quota: false, entitlement: 7000, remaining: -134, quota_remaining: -133.7, percent_remaining: 0, credits_used: 7133, overage_permitted: false };
	const read = async (premium: object) => {
		const usage = parseCopilotUsage({ copilot_plan: "individual_pro", access_type_sku: "plus_monthly_subscriber_quota", token_based_billing: true, quota_reset_date_utc: "2027-01-01T00:00:00.000Z",
			quota_snapshots: { premium_interactions: premium, chat: open, completions: open } });
		const status = createCopilotStatus({ settings: () => parseCopilotSettings({}), detect: () => ({ env: { COPILOT_GITHUB_TOKEN: TOKEN_A }, sources: ["env"] }), emit: () => {}, clock: () => NOW,
			fetcher: async () => ({ success: true, usage }) });
		return { snapshot: await status.refresh(true), report: status.report() };
	};
	const USED = /\b7134\s*\/\s*7000\b/;
	const { snapshot, report } = await read(usedUp);
	assert.deepEqual(snapshot.windows.map(w => [w.label, w.remainingPercent, w.resetsAt]), [["premium", 0, "2027-01-01T00:00:00.000Z"]]);
	assert.match(report, USED);
	assert.doesNotMatch(report, /unlimited/i);
	const data = healthy();
	data.copilot = copilotStatus(snapshot, NOW);
	const view = buildView(data, contextStub().state(), defaults, NOW);
	assert.ok(view.alerts.some(a => a.kind === "error" && /copilot/i.test(a.text) && /premium/i.test(a.text)));
	assert.match(detailedReport(data, contextStub(), NOW), USED);
	// No entitlement: the bucket stays hidden, but the plan is not unlimited.
	const none = await read({ ...usedUp, entitlement: 0 });
	assert.deepEqual(none.snapshot.windows, []);
	assert.doesNotMatch(none.report, /unlimited/i);
	assert.match((await read(open)).report, /unlimited/i);
});

test("low Copilot premium quota raises a quota alert", () => {
	const data = healthy();
	data.copilot = copilotStatus({ checkedAt: NOW, staleAfter: 600_000, state: "ok", windows: [{ label: "premium", remainingPercent: 5, remaining: 15, entitlement: 300 }] }, NOW);
	const view = buildView(data, contextStub().state(), defaults, NOW);
	assert.ok(view.alerts.some(a => a.key === "quota:Copilot:premium:exhausted"));
});

test("Codex accounts without a stored login are omitted", () => {
	const accounts = [{ provider: "openai-codex", label: "Codex 1" }, { provider: "openai-codex-2", label: "Codex 2" }];
	assert.deepEqual(presentAccounts(accounts, p => p === "openai-codex-2" ? { type: "oauth" } : undefined).map(a => a.provider), ["openai-codex-2"]);
	assert.deepEqual(presentAccounts(accounts, () => undefined), []);
});

test("a token of a variable goes to another host only when the settings name the variable for it", async t => {
	const home = mkdtempSync(join(tmpdir(), "copilot-host-"));
	t.after(() => rmSync(home, { recursive: true, force: true }));
	// As the real gh: a variable wins over the login of the host.
	const gh = join(home, "gh");
	writeFileSync(gh, `#!/bin/sh\necho "\${GH_TOKEN:-\${GITHUB_TOKEN:-${TOKEN_B}}}"\n`);
	chmodSync(gh, 0o755);
	const path = process.env.PATH;
	process.env.PATH = `${home}:${path}`;
	t.after(() => { process.env.PATH = path; });
	const names = ["COPILOT_GITHUB_TOKEN", "GH_TOKEN", "GITHUB_TOKEN"];
	/** Each request as `<host> <token>`, with every login refused, so that each candidate gets its turn. */
	const probe = async (name: string, settings: object, env: object, pi?: object) => {
		const parsed = parseCopilotSettings({ mode: "on", ...settings }), sent: string[] = [];
		const fetcher = (async (url: string | URL, init?: RequestInit) => {
			sent.push(`${new URL(String(url)).hostname} ${new Headers(init!.headers).get("authorization")!.slice("token ".length)}`);
			return new Response("{}", { status: 401 });
		}) as typeof fetch;
		const status = createCopilotStatus({ settings: () => parsed, emit: () => {}, fetcher: (credential, signal) => fetchCopilotUsage(credential, signal, fetcher),
			detect: () => ({ home, env: { PATH: process.env.PATH, [name]: TOKEN_A, ...env }, sources: parsed.sources, domain: parsed.domain, tokenHosts: parsed.tokenHosts, readPiCredential: () => pi }) });
		const snapshot = await status.refresh(true);
		return { sent, report: status.report(), snapshot };
	};
	const acme = "api.acme.ghe.com", github = "api.github.com";
	for (const name of names) {
		for (const [settings, env] of [[{}, { GH_HOST: "acme.ghe.com" }], [{ domain: "acme.ghe.com" }, {}], [{ tokenHosts: { [name]: "other.ghe.com" } }, { GH_HOST: "acme.ghe.com" }],
			[{ tokenHosts: { [names.find(other => other !== name)!]: "acme.ghe.com" } }, { GH_HOST: "acme.ghe.com" }]] as [object, object][]) {
			const { sent, report, snapshot } = await probe(name, settings, env);
			assert.deepEqual(sent.filter(line => line.split(" ")[1] === TOKEN_A), [], `${name} ${JSON.stringify([settings, env])}`);
			assert.equal(snapshot.withheld?.length, 1);
			const [line] = snapshot.withheld;
			assert.ok(line.includes(name));
			assert.ok(!report.includes(TOKEN_A));
			const data = healthy();
			data.copilot = copilotStatus(snapshot);
			assert.ok(report.includes(line) && detailedReport(data, contextStub(), NOW).includes(line), "both reports say it");
			// The setting that the line asks for takes effect: this variable goes to this host, and only there.
			const named = await probe(name, { ...settings, tokenHosts: { [name]: "acme.ghe.com" } }, env);
			assert.deepEqual(named.sent.filter(request => request.split(" ")[1] === TOKEN_A), [`${acme} ${TOKEN_A}`]);
			assert.equal(named.snapshot.withheld, undefined);
		}
		assert.equal((await probe(name, {}, {})).sent[0], `${github} ${TOKEN_A}`, "without another host, as before");
	}
	// A login that belongs to the host by its own record.
	const own = await probe("GH_TOKEN", { domain: "acme.ghe.com" }, {}, { type: "oauth", refresh: `gho_${"c".repeat(36)}`, enterpriseUrl: "acme.ghe.com" });
	assert.deepEqual(own.sent, [`${acme} gho_${"c".repeat(36)}`, `${acme} ${TOKEN_B}`]);
});

test("a setting that no longer names the variable stops its token in a running session", async () => {
	const hosts: string[] = [];
	let settings = parseCopilotSettings({ mode: "on", sources: ["env"], tokenHosts: { GH_TOKEN: "acme.ghe.com" } });
	const status = createCopilotStatus({ settings: () => settings, emit: () => {}, detect: () => ({ env: { GH_TOKEN: TOKEN_A, GH_HOST: "acme.ghe.com" }, sources: settings.sources, tokenHosts: settings.tokenHosts }),
		fetcher: async credential => { hosts.push(credential.domain); return { success: true, usage: parseCopilotUsage(PAID) }; } });
	assert.equal((await status.refresh(true)).state, "ok");
	settings = parseCopilotSettings({ mode: "on", sources: ["env"] });
	assert.equal((await status.refresh(true)).state, "error");
	assert.deepEqual(hosts, ["acme.ghe.com"]);
});

test("a first start with a settings file that is cut off, or a link with no target, sends no login; without a file the defaults hold", async t => {
	const dir = mkdtempSync(join(tmpdir(), "copilot-cold-"));
	t.after(() => rmSync(dir, { recursive: true, force: true }));
	const path = copilotSettingsPath(dir), text = JSON.stringify({ tokenHosts: { COPILOT_GITHUB_TOKEN: "acme.ghe.com" } });
	mkdirSync(join(dir, "copilot-usage"));
	const start = async (content?: string, target?: string) => {
		rmSync(path, { force: true });
		if (content !== undefined) writeFileSync(path, content);
		if (target) symlinkSync(target, path);
		const hosts: string[] = [];
		let settings: ReturnType<typeof loadCopilotSettings> | undefined;
		await createCopilotStatus({ settings: () => settings = loadCopilotSettings(path, {}, settings), emit: () => {},
			detect: ({ sources, domain, tokenHosts }) => ({ home: dir, env: { COPILOT_GITHUB_TOKEN: TOKEN_A }, sources, domain, tokenHosts, ghToken: async () => undefined }),
			fetcher: async credential => { hosts.push(credential.domain); return { success: true, usage: parseCopilotUsage(PAID) }; } }).refresh(true);
		return hosts;
	};
	assert.deepEqual(await start(text.slice(0, -4)), []);
	assert.deepEqual(await start(undefined, join(dir, "gone.json")), []);
	assert.deepEqual(await start(text), ["acme.ghe.com"]);
	assert.deepEqual(await start(), ["github.com"]);
});

test("a search that began before a change of the settings sends nothing more, and its answer does not win", async () => {
	const before = parseCopilotSettings({ mode: "on", sources: ["env", "gh"], tokenHosts: { GH_TOKEN: "acme.ghe.com" } });
	const start = () => {
		const requests: { domain: string; token: string }[] = [], gh: (() => void)[] = [], answers: (() => void)[] = [];
		const run = { requests, gh, answers, settings: before, slowGh: true };
		const status = createCopilotStatus({ settings: () => run.settings, emit: () => {},
			detect: () => ({ env: { GH_TOKEN: TOKEN_A, GH_HOST: "acme.ghe.com" }, sources: run.settings.sources, tokenHosts: run.settings.tokenHosts,
				ghToken: () => new Promise(resolve => { const done = () => resolve(TOKEN_B); if (run.slowGh) gh.push(done); else done(); }) }),
			fetcher: ({ domain, token }) => new Promise(resolve => {
				requests.push({ domain, token });
				const done = () => resolve({ success: true, usage: { ...parseCopilotUsage(PAID), plan: token === TOKEN_A ? "old" : "new" } });
				if (token === TOKEN_A) answers.push(done); else done();
			}) });
		return Object.assign(run, { status });
	};
	const settle = () => new Promise(resolve => setTimeout(resolve, 10));
	const sentA = (run: ReturnType<typeof start>) => run.requests.filter(request => request.token === TOKEN_A).length;
	for (const after of [{ mode: "on", sources: ["env", "gh"] }, { mode: "off" }]) {
		// The change comes while `gh` still works.
		const search = start(), first = search.status.refresh(true);
		search.settings = parseCopilotSettings(after); search.slowGh = false;
		const second = search.status.refresh(true);
		for (const done of search.gh) done();
		await settle();
		for (const done of search.answers) done();
		await Promise.all([first, second]);
		assert.equal(sentA(search), 0, `${after.mode}: no request with the variable`);
		assert.equal(search.status.snapshot().plan, after.mode === "off" ? undefined : "new");
		// The change comes while a request is open, and the old answer comes last.
		const open = start(), old = open.status.refresh(true);
		for (const done of open.gh) done();
		await settle();
		assert.equal(sentA(open), 1);
		open.settings = parseCopilotSettings(after); open.slowGh = false;
		const fresh = open.status.refresh(true);
		await settle();
		for (const done of open.answers) done();
		await Promise.all([old, fresh]);
		assert.equal(sentA(open), 1, `${after.mode}: nothing after the change`);
		assert.equal(open.status.snapshot().plan, after.mode === "off" ? undefined : "new");
	}
});

test("a variable that came back through gh is not sent again when the setting is gone", async () => {
	const hosts: string[] = [];
	const read = (tokenHosts?: object) => parseCopilotSettings({ mode: "on", sources: ["gh"], domain: "acme.ghe.com", tokenHosts });
	let settings = read({ GH_TOKEN: "acme.ghe.com" });
	const status = createCopilotStatus({ settings: () => settings, emit: () => {},
		detect: () => ({ env: { GH_TOKEN: TOKEN_A }, sources: settings.sources, domain: settings.domain, tokenHosts: settings.tokenHosts, ghToken: async (_domain, env) => env.GH_TOKEN }),
		fetcher: async credential => { hosts.push(credential.domain); return { success: true, usage: parseCopilotUsage(PAID) }; } });
	assert.equal((await status.refresh(true)).state, "ok");
	settings = read();
	assert.equal((await status.refresh(true)).state, "error");
	assert.deepEqual(hosts, ["acme.ghe.com"]);
});
