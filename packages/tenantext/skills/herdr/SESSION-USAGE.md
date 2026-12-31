# The session file of a machine

`scripts/session_usage.py` writes one JSON file with the agent sessions of a Linux machine, their memory and the number of worktrees. This page is a reference for the author of a program that reads this file, for example a page that shows how much room a machine has. An agent does not need it for its work.

## Install

[The page of the timer](SESSION-USAGE-TIMER.md) has the steps to install, check, update and remove it.

## Example

All values are invented.

```json
{
  "schema": 1,
  "checked_at": "2026-01-31T12:00:00Z",
  "start_mark": "0f1e2d3c4b5a6978",
  "agent_groups": [
    {
      "id": "hc-hold-0a1b2c3d",
      "current_bytes": 6442450944,
      "high_bytes": "max",
      "max_bytes": 17179869184,
      "anon_bytes": 4294967296,
      "shmem_bytes": 1048576,
      "kernel_bytes": 536870912,
      "slab_reclaimable_bytes": 268435456,
      "dirty_bytes": 4096,
      "writeback_bytes": 0
    }
  ],
  "sessions": [
    {
      "id": "a1b2c3d4e5f60718",
      "started_at": "2026-01-31T09:30:00Z",
      "project": "example-shop",
      "memory_bytes": 734003200,
      "agent_group": "hc-hold-0a1b2c3d",
      "group_memory_bytes": 702545920,
      "request": null
    }
  ],
  "worktrees": [
    {"project": "example-shop", "worktrees": 3}
  ],
  "full_check": null
}
```

## Fields

`null` means "not known", never zero, none or healthy. Only `project` is also `null` when there is no project. An empty list means that the program looked everywhere and found nothing. When a whole step fails, the program writes `null`, and one line to stderr with the step and the kind of error. Amounts are bytes. Times are UTC, always in this form.

| Field | Meaning |
| --- | --- |
| `schema` | The format version. A new field, a removed field or a new meaning gets a new number. A reader refuses a number that it does not know. |
| `checked_at` | The time directly before the reading. The values are from between this time and a few seconds later. The writer does not mark an old file, so the reader must check the age. |
| `start_mark` | A text that changes when the machine or the container starts again. It has no other meaning. |
| `agent_groups` | The groups of the agent terminals: the units `hc-hold-*.service` of `herdr-core`. `[]` means no group. [`null`](#when-agent_groups-is-null) means that a group can be missing. |
| `agent_groups[].high_bytes`, `max_bytes` | The limits of the group itself, or `"max"` for no limit. A limit of a group above it is not in the file. |
| other fields of `agent_groups[]` | `memory.current`, and from `memory.stat`: `anon`, `shmem`, `kernel`, `slab_reclaimable`, `file_dirty` (`dirty_bytes`) and `file_writeback` (`writeback_bytes`). |
| `sessions` | The live agent sessions. `null` when the processes cannot be read, or when they changed during each of three readings. A session that starts during the reading can be missing. See [What a session is](#what-a-session-is). |
| `sessions[].id` | Stays the same while the session lives, and does not come back after a restart. |
| `sessions[].started_at` | The start of the agent program. It can move by one second between two files; the `id` is the identity. |
| `sessions[].project` | The name of the project, also for a session in a worktree. See [The name of a project](#the-name-of-a-project). `null` when the agent program works in no repository (as in Git, the search ends where another file system starts), when its folder or the repository cannot be read, or when the name is not allowed. |
| `sessions[].memory_bytes` | The anonymous and shared memory in RAM of all processes of the session, or `null` when one part is not known. See [Memory](#memory). |
| `sessions[].agent_group` | The `id` of the group that holds the agent program, `"none"` when it is in no group, or `null` when this is not known. |
| `sessions[].group_memory_bytes` | The part of `memory_bytes` of the processes that are in `agent_group`. `null` when this is not known, or when `agent_group` is `"none"` or `null`. |
| `sessions[].request` | Always `null` in schema 1: no program gives a session its request number yet. |
| `worktrees` | The linked worktrees for each project, or `null` for the whole list. See [Worktrees](#worktrees). |
| `full_check` | Always `null` in schema 1: the program does not know whether a full check runs. A reader must not end a slot because of this `null`. |

### When agent_groups is null

- A folder could not be read.
- One `id` stands for more than one group.
- No group was found, and the group of a session is not known.

A group that a session names but that has no folder is in the list, with `null` for each amount.

## What a session is

A session is a process with the name `claude`, `claude.exe`, `codex`, `agy` or `pi` that has no such process above it. All processes below it belong to it. So each process counts in one session at most, and the rule is the same for a session in the Herdr app, in `tmux`, over SSH or in a plain terminal. An agent program that runs in a container of Docker, Podman or Kubernetes is no session. An agent program that has ended is no session either, also when its parent has not collected it yet.

What the rule misses:

- A program that left its session (a server that an agent started in the background and that now belongs to the service manager) counts in the group, not in the session.
- An agent that another agent starts as its child counts in the outer session. An agent that starts in a new terminal is a session of its own.
- A short command of an agent program, for example a login, looks like a session while it runs.
- An agent that runs inside another program, for example a chat server that uses Pi as a library, is no session.
- Another agent program, or a changed process name, is not known. Any program with one of these names counts.
- The project is that of the folder in which the agent program works. A session that changes files in another repository keeps its project.

## The name of a project

| Repository | Name |
| --- | --- |
| A checkout with its own `.git` folder | The name of the folder of the main checkout. |
| A checkout with a separate Git folder (`git init --separate-git-dir`), or a submodule | The name of that Git folder, not of the checkout. For a submodule this is its folder in `.git/modules` of the outer repository. |
| A repository without a checkout (bare) | The name of its own folder. |

An ending `.git` is left out. A name starts with a letter or a digit, and has at most 64 characters: letters, digits, `.`, `_` and `-`. Each other name gives `null`, for example `.dotfiles` or `_scratch`. The home folder of a user also gives `null`, because its name is the name of the user. `worktrees` leaves such a project out.

## Worktrees

The program counts the linked worktrees of repositories with a `.git` folder directly in a folder of `--clones`, and of those in which a session works. Another project is not in the list: it is not known, and does not have zero worktrees. Clones with the same folder name count together.

A worktree counts when its `.git` file leads back to its entry in the repository. The main checkout does not count, and neither does a worktree whose folder is gone. A folder that is still there without its `.git` file is not gone.

| State | What the file has |
| --- | --- |
| The common folder of a clone cannot be found, Git would refuse the clone although it still has entries for worktrees, Git would refuse one of its worktrees, an entry of Git cannot be read or names no `.git` file, or something else is now in the place of the worktree, for example another repository | The number of this project is `null`. |
| The repository of one session is not known, for example because its working folder is deleted or belongs to another user | The whole list is `null`, also with clone folders. The unknown repository can be one more clone of any project, so each number could be too small. |
| `sessions` is `null` | Only the clones in the folders of `--clones` count. Without such a folder the list is `null`. |
| A folder of `--clones` cannot be read | The whole list is `null`. |
| There is no folder in `--clones`, and no session shows a repository | The list is `null`, not `[]`: the program had no place to look. |

A file of a repository that is no regular file, or is larger than 64 KiB, counts as a file that cannot be read. A folder on a drive that does not answer can still stop a run. The unit ends that run after 30 seconds, and the old file stays.

## Memory

`memory_bytes` is the sum of `Pss_Anon` and `Pss_Shmem` of `/proc/<pid>/smaps_rollup`. The kernel divides a page between the processes that use it. So shared pages count once, and a session gets only its share of pages that it shares with a process outside it. File pages, swap and reserved huge pages are not in the value, and neither is the memory of the kernel for these processes (`kernel_bytes` of the group has it). When the memory of one process cannot be read, the value of its session is `null`.

A command of a session can run in another group, for example after `systemd-run --scope`. Its memory is in `memory_bytes`, but not in the group. Compare only `group_memory_bytes` with the values of the group.

**The sum is not exact.** The groups and the sessions are read one after the other. The kernel also keeps memory in the group that used it first, when a process moves later. So the sum of `group_memory_bytes` is only close to a part of the group.

**A value can be wrong without a mark.** The processes of one session are also read one after the other, and the kernel divides a shared page by the number of processes at that moment. When a process starts or ends during the reading, `memory_bytes` and `group_memory_bytes` can both be too small or too large, and are not `null`. Measured with invented programs:

| What happened | Real memory | Shown |
| --- | --- | --- |
| A large process started a copy of itself that lived 20 ms | 206 MiB | 103 to 133 MiB in 25 of 40 readings |
| Two processes shared 32 MiB, and the first ended after its reading | 39 MiB | 58 MiB |
| A new process still used the memory of its parent, before it started its own program | 206 MiB | 411 MiB |

The age of the file does not help here. Neither sum proves that another reading, for example one of the whole guest, contains this memory. [Rule 7](#rules-for-a-reader) says when a reader may still subtract an amount, as an estimate.

## Rules for a reader

1. Refuse a file that is not valid JSON, is larger than 1 MiB, or has another `schema`.
2. The age is the larger of two times: the time since `checked_at`, and the reader's own time since it last saw a new `checked_at`. Reading or fetching the same file again does not start the second time again. Treat all values as not known when the age is more than 90 seconds, or when `checked_at` is more than 5 seconds in the future.
3. A file that is missing, invalid or old, and a value that is not known, ends no promise and no slot, and does not justify a start.
4. Treat the text as data of another machine: check each type, and escape a project name before it goes into a page.
5. Mount the folder, not the file: each write replaces the file, and a mount of the file would keep the old one.
6. After a restart the old file stays until the first run, about 30 seconds later. Its `start_mark` is the old one. Take the start of the guest from another source, and treat the file as not known when its `checked_at` is before that start.
7. Do not use one memory value of a session alone. Keep the last few readings of the same `id`. The full amount of the session is the promised amount, or the highest of these values when that is larger.
   - Subtract the lowest of these values from the full amount only when at least one of these readings is from before the reading of the guest, at least one is from after it, and this order is proven. In every other case subtract nothing.
   - `checked_at` is the start of a reading, not its end. So a `checked_at` before the reading of the guest does not prove that the values are from before it.
   - The lowest value is only the upper limit of what you may subtract. It does not prove that the reading of the guest contains this memory. The result stays an estimate, because a short dip between two readings is not visible.

## A copy from another machine

The age of a copy grows up to the sum of three times: the interval of the writer, the interval of the fetch, and the time that both runs need. Keep this sum below 80 seconds. With a fetch each 30 seconds, [the writer must also run each 30 seconds](SESSION-USAGE-TIMER.md#run-it-more-often).

The fetch checks the copy by rule 1 and keeps its `checked_at`. It writes a temporary file in the same folder, gives it the mode 0640 and renames it, so that a reader never sees a half file. When the fetch fails, the old copy stays.
