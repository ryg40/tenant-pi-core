# Set up Hermes

Hermes (`hermes`) stores an index of your sessions and memory files under `<profile>`, the folder of your Pi profile. It sends nothing itself, but its background reviews make model calls.

## The Hermes config file

Warning: with Hermes installed, it always captures your sessions on this computer. No config switch disables all capture. You can turn the background reviews off.

For a new profile, do step 2 first, then step 1 before the first start of Pi: `--new` refuses a profile folder that exists.

1. Before Pi starts with the module, write `<profile>/hermes-memory-config.json` with mode 600. This file keeps local capture only:

   ```json
   {"reviewEnabled": false, "correctionDetection": false, "flushOnCompact": false, "flushOnShutdown": false, "memoryOverflowStrategy": "reject", "autoConsolidate": false}
   ```

   Without the file, the package defaults turn on review every 10 turns or 15 tool calls, correction detection, the flush on compaction and on shutdown, and auto-consolidation. Each of them makes model calls.
2. Do [add a module](modules.md#add-a-module) with `hermes` in the `--with` list.

With these switches off, no review runs by itself. The commands `/memory-consolidate`, `/memory-interview`, `/learn-memory-tool` and `/memory-index-sessions` stay registered. They can still call a model when you run them.

## Turn the reviews on

Set a switch to `true` only when you accept the model calls.

Warning: in a profile that is not the default of `pi`, a review can write its memory into the default profile. See [the subprocess review](memory-reference.md#the-subprocess-review-of-hermes) first.

- **The cost.** Each review trigger, detected correction, compaction or shutdown flush, and consolidation run costs one completion. A subprocess adds a separate Pi start each time.
- **The model.** Choose it with `llmModelOverride` (an exact `provider/id`) and `llmThinkingOverride`. When the registry cannot resolve it, review goes on with the active session model and its cost.

## Other settings

The file leaves these settings at their defaults:

- `usageHitTrackingEnabled` is on. It counts in the SQLite store how often the `memory_search` tool of the model recalled each entry.
- `skillsEnabled` is on. With `false`, the package registers no `skill_manage` tool, contributes no skill directories and drops the skill guidance from the memory policy.
- `sessionIndexExclude` is `[]`. It excludes first-level session directories by exact name or `*` pattern during bulk discovery, and ignores invalid entries with a warning. It is not a privacy boundary: it does not exclude explicit-project scans, active-session indexing or rows that are indexed already.

Unknown keys are ignored, and absent keys take the defaults (`loadConfig()`).

To remove Hermes, see [Remove a memory](../memory-modules.md#remove-a-memory). The stored memory stays in `<profile>/pi-hermes-memory/`.
