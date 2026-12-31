# Watch the spaces

`commandr fleet` shows the spaces of the Herdr app as they are now, and `commandr watch` waits for the next event in them. Both need `python3` and `hc`. They send nothing to a pane, start no agent, ask no model and use no network beside `hc`.

A space has a key, its label `herdr.space`. `fleet` shows the key behind the name. Two spaces can have the same name or the same folder.

Without settings, both work for this machine, and their output names what is not configured. Add [the watch settings](reference.md#settings-of-watch-and-fleet) for other machines and your accounts.

| Command | Effect |
| --- | --- |
| `commandr fleet` | Shows the sizes of the live sessions, the spaces, the free disk space and what is left of each account. `--json` gives one JSON object. |
| `commandr fleet wait-size <pane or key> --at <tokens>` | Waits until a pane, or the coordinator of a space, has this size. For a pane it asks only its machine. For a space it asks each machine for its panes, and reads the sessions only on that of the coordinator. |
| `commandr fleet wait-quota <account> --at <percent>` | Waits until this much or less is left in the 7-day window, or in the window of `--window`. |
| `commandr watch` | Waits for the next event, prints it and ends. Start it again for the next one. |
| `commandr watch --moving <key>` | Also tells when no pane of this space works. Repeat it for more spaces. |
| `commandr watch --until 2026-01-31T23:30Z` | Also ends at this time. It needs the full date and the zone. |

`watch` and the two waits end after 6 hours, or after `--max` seconds, with [exit code 124](reference.md#exit-codes). A wait also stops its calls of `hc` then. `watch` first finishes the look that it began, and gives 0 if that look finds an event. Time in which this computer sleeps counts too: directly after it wakes, a question can be hours old, and other times of the events can be over.

## The events of watch

The names in code are settings, and the number is their default.

- **Coordinator.** A space has a coordinator for the first time, or had one and has none for `noCoordinator` (3) minutes.
- **Size.** The session of a coordinator reaches `size` (290000) tokens, and each `sizeStep` (40000) tokens after that. For Claude Code, no size is known for `noSize` (15) minutes.
- **Question.** A question is open for `question` (10) minutes, also in a task pane.
- **No work.** No pane of a `--moving` space works for `still` (25) minutes.
- **No answer.** A machine or a pane cannot be read for `unreadable` (3) minutes.
- **Disk.** A machine has less than `diskGB` (20) free at the home folder, or that cannot be read for `noDisk` (20) minutes.
- **Time.** The time of `--until` is there.

A coordinator that a machine had before each of its panes was read one time is no event, and neither is a handoff. The output lists both at the next end.

## Read the output

- **Unknown.** A value that cannot be read has a short cause, and its limit or time does not count then.
- **Last seen.** A machine or a pane that does not answer stays in the output as it was last seen, with that time. The output names a machine that never answered.
- **"At least" and "not certain".** `fleet` shows them for the number of panes and a missing coordinator while a pane or a machine that cannot be read could hold more of the space. In the JSON, `doubt` names these panes and machines with the cause.
- **`USE/H` and `LASTS/H`.** The percentage of a quota window that is used for each hour, and the one that lasts until the window ends. `?` means that [a reading or the end of the window is missing](reference.md#quota-readings-and-their-pace): only a running `commandr watch` collects the earlier ones that `USE/H` needs.
- **Sizes.** Only Claude Code sessions have a size, and only on Linux. For the others the cause is "not supported", and no event comes from it.

See also [how watch and fleet count](reference.md#how-watch-and-fleet-count).
