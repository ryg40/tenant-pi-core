<script lang="ts">
	// One model field: a dropdown of its known values whose last choice opens the text field, or only the text field when
	// there is no list. A list that comes while the owner types leaves the text field as it is.
	import { tick } from 'svelte';
	import { isKnown, type Known } from './known.ts';

	let {
		known,
		value,
		label,
		placeholder = 'not set',
		disabled = false,
		onchange
	}: {
		known: Known | undefined;
		value: string;
		label: string;
		placeholder?: string;
		disabled?: boolean;
		onchange: (value: string) => void;
	} = $props();

	// No value can be this text: the server refuses a control character.
	const OTHER = '\n';
	let typing = $state(false);
	let input = $state<HTMLInputElement>();
	const listed = $derived(!!known?.groups.some(({ values }) => values.includes(value)));

	function choose(next: string) {
		typing = next === OTHER;
		if (typing) void tick().then(() => input?.focus());
		else onchange(next);
	}
</script>

{#snippet options(values: readonly string[])}
	{#each values as option (option)}<option value={option}>{option}</option>{/each}
{/snippet}

{#if known}
	<select class="cfm-known" aria-label={label} {disabled} value={typing ? OTHER : value} onchange={(event) => choose(event.currentTarget.value)}>
		{#if !value}
			<option value="" disabled>{placeholder}</option>
		{:else if !listed}
			<option {value}>{value}{isKnown(known, value) ? '' : ' (not in the list)'}</option>
		{/if}
		{#each known.groups as { title, values } (title)}
			{#if title}<optgroup label={title}>{@render options(values)}</optgroup>{:else}{@render options(values)}{/if}
		{/each}
		<option value={OTHER}>Other value</option>
	</select>
{/if}
{#if !known || typing}
	<input
		type="text"
		maxlength="200"
		autocomplete="off"
		spellcheck="false"
		aria-label={known ? `Other value of ${label}` : label}
		{placeholder}
		{disabled}
		{value}
		bind:this={input}
		oninput={(event) => {
			typing = true;
			onchange(event.currentTarget.value);
		}}
	/>
{/if}
{#if known?.hint}<p class="cfm-small">{known.hint}</p>{/if}
