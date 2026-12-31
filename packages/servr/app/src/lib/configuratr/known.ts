// The known values of the model fields: what a dropdown offers, and whether a saved value is one of them. The lists come
// from the programs and the model table of this computer (server/configuratr_known.py). They limit no save: each field
// also takes another text. A harness can take a name that its list leaves out, so a mark says only that it is not there.
import type { ConfiguratrKnownList } from '../client/configuratr.ts';

export type Known = {
	// An empty title: options with no heading.
	groups: readonly { title: string; values: readonly string[] }[];
	// Whether the reader of the value also takes this other form of a listed name. The dropdown does not offer it.
	takes: (value: string) => boolean;
	// What to do first when there is nothing to choose.
	hint: string;
};

const known = (groups: Known['groups'], more: Partial<Known> = {}): Known => ({ groups, takes: () => false, hint: '', ...more });

export const providers = (list: ConfiguratrKnownList): Known => known([{ title: '', values: list.groups.map(({ provider }) => provider) }]);

// `provider`: the value of defaultProvider in the file.
export function providerModels(list: ConfiguratrKnownList, provider: unknown): Known {
	const group = list.groups.find((one) => one.provider === provider);
	if (group) return known([{ title: '', values: group.models }]);
	const hint = typeof provider === 'string' && provider
		? `The list of Pi has no provider "${provider}". It has only the providers whose key this server can see, so the name can be right.`
		: 'No provider is set. Choose defaultProvider first: this list shows its models.';
	return known([], { hint });
}

// Each full model name: provider/model below its provider, or the bare name for a harness that names no provider.
const fullNames = ({ groups }: ConfiguratrKnownList): Known['groups'] =>
	groups.map(({ provider, models }) => ({
		title: provider || 'Model names',
		values: provider ? models.map((model) => `${provider}/${model}`) : models
	}));

export const providerPairs = (list: ConfiguratrKnownList): Known => known(fullNames(list));

const shortNames = (title: string, values: readonly string[]) => (values.length ? [{ title, values }] : []);

// Claude Code takes each of its names with this ending too, for the long context.
const LONG = '[1m]';
const takesLong = ({ harness, short, groups }: ConfiguratrKnownList, value: string) =>
	harness === 'claude' && value.endsWith(LONG) && [short, ...groups.map(({ models }) => models)].some((names) => names.includes(value.slice(0, -LONG.length)));

export const modelNames = (list: ConfiguratrKnownList): Known =>
	known([...shortNames('Short names', list.short), ...fullNames(list)], { takes: (value) => takesLong(list, value) });

// A name of the model table, in any case and with a level at its end (split_name of model_table.py). No name of the
// table holds a "/" or spells a full model name, so a full name is never split here. `levels`: those of the harness. A row
// can have fewer, which spawn.py checks.
function isTableName(names: readonly string[], levels: readonly string[], value: string): boolean {
	const text = value.trim().replace(/\s+/g, ' ').toLowerCase();
	const has = (name: string) => names.some((one) => one.trim().toLowerCase() === name);
	return has(text) || levels.some((level) => text.endsWith(level) && has(text.slice(0, -level.length).replace(/[-_\s]+$/, '')));
}

// The names without those that differ only in case: spawn.py refuses each of them for Pi.
const distinct = (groups: Known['groups'], lower = groups.flatMap(({ values }) => values.map((value) => value.toLowerCase()))): Known['groups'] =>
	groups.map((group) => ({ ...group, values: group.values.filter((value) => lower.indexOf(value.toLowerCase()) === lower.lastIndexOf(value.toLowerCase())) }));

// The model of a Herdr role: spawn.py takes a table name, a full name, and for Pi also a model without its provider.
export const roleModels = (list: ConfiguratrKnownList, levels: readonly string[]): Known =>
	known([...shortNames('Model table', list.herdr), ...(list.harness === 'pi' ? distinct(fullNames(list)) : fullNames(list))], {
		takes: (value) =>
			isTableName(list.herdr, levels, value) ||
			list.short.includes(value) ||
			takesLong(list, value) ||
			isPiName(list, value)
	});

// As resolve_pi_model of spawn.py, in any case: with the provider, else without it or only the last part of the model.
// It refuses a name that fits more than one row.
function isPiName({ groups }: ConfiguratrKnownList, value: string): boolean {
	const text = value.toLowerCase();
	const rows = groups.filter(({ provider }) => provider).flatMap(({ provider, models }) =>
		models.map((model) => ({ full: `${provider}/${model}`.toLowerCase(), name: model.toLowerCase() })));
	const full = rows.filter((row) => row.full === text);
	return (full.length ? full : rows.filter(({ name }) => name === text || name.split('/').at(-1) === text)).length === 1;
}

export function isKnown({ groups, takes }: Known, value: string): boolean {
	return groups.some(({ values }) => values.includes(value)) || takes(value);
}
