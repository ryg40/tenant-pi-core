# Change the operations footer

This page has the settings and the commands of [the operations footer](ops-footer.md).

Warning: with a mistake in the JSON of [the settings file](#the-settings-file), Pi uses all defaults, and the next change in the menu or `/ops-footer save` replaces the whole file. Correct the file and run `/reload` first.

1. In Pi, run `/tenantext settings`.
2. Choose a setting, and choose or enter a value. The menu checks the value, saves it, and applies it without a restart.

The menu has the switches of the footer, the numbers and the health URLs. For another key, change the settings file.

## Hide or show a row

Read [the warning](#change-the-operations-footer) before you use the menu.

| Row | How to hide it |
| --- | --- |
| The whole footer | **Operations footer** in the menu, or `/ops-footer off` for this session only |
| Servr | **Servr row** in the menu. The footer then runs no `servr` command |
| OpenRouter | `"openrouterUsage": "off"` in the settings file. The footer then sends no request |
| Copilot, Anthropic | `mode: off` in the settings of [the Copilot meter](copilot-usage.md#settings) or [the Anthropic meter](anthropic-usage.md#settings) |
| Google | [Turn its meter off](google-ultra-usage.md#requests) |
| All Codex accounts, OpenViking, LLM Wiki | Turn the extension off with [`/resources`](../../../docs/resources.md#menu). That also stops its other functions |

OpenKnowledge has no switch. To show also the services that work, turn on **Show healthy services**. To show services that gave no state, such as `Hermes · n/a`, turn on **Show unavailable sources**.

**More accounts or rows.** **Maximum footer rows** is 8 at first. Three of these rows are the model, the folder and the bar, so five are left for the others. When `+2` or `/ops-footer report` shows on a row, take a larger number, up to 12.

**Another order.** No setting changes the order of the rows or accounts. `/ops-footer layout v3` puts the folder and the bar above the editor, for this session. The other rows stay below it. Another extension can then add a widget between the bar and the editor. `/ops-footer layout v4` brings the normal layout back.

## Commands

| Command | Effect |
| --- | --- |
| `/ops-footer`, `/ops-footer report` | Shows [the detailed report](ops-footer.md#detailed-report) |
| `/ops-footer on` | Shows the footer in this session and reads its sources |
| `/ops-footer off` | Brings back the default footer of Pi and stops the reads |
| `/ops-footer refresh` | Asks all sources now, while the footer is on. A few keep their shortest time between two requests |
| `/ops-footer settings` | Shows the settings and the path of the file, without the health URLs |
| `/ops-footer save` | Saves the settings of this session as your default, also an `on` or `off`. It keeps the health URLs of the file. Read [the warning](#change-the-operations-footer) first |
| `/ops-footer layout v4\|v3` | Changes the layout for this session. Another name changes nothing |
| `/ops-footer help` | Shows the commands |

## The settings file

The file is `~/.pi/agent/ops-footer/settings.json`. When `PI_CODING_AGENT_DIR` is set, as in the start command of a kit profile, it is `ops-footer/settings.json` in that folder. A leading `~` in the variable is your home folder.

[A mistake in the JSON](#change-the-operations-footer) can cost you the whole file.

1. Copy an option from `settings.example.jsonc` in the same folder, without its comment. That file explains each option.
2. Run `/reload` in Pi.

At its start, Pi writes the default values into a file that is missing or empty, and writes the example when it is missing. It changes no file that has content. A value outside the range becomes the nearest allowed one, and a value of a wrong type the default.

| Key | Default | Values |
| --- | --- | --- |
| `enabled` | `true` | `false` turns the footer off |
| `placement` | `"belowEditor"` | Only this value. It does not move the rows of layout v3 |
| `minimumRows` | `1` | 1 to 12, not more than `maximumRows`. A larger number adds empty rows when the content has fewer |
| `maximumRows` | `8` | 3 to 12 |
| `healthPollSeconds` | `60` | 10 to 3600. The time between two reads of the services and the quotas. A meter can wait longer |
| `healthTimeoutMs` | `2000` | 100 to 10000 |
| `gitCacheMs` | `1000` | 250 to 60000. The time between two reads of Git while the agent works |
| `gitIdlePollSeconds` | `15` | 2 to 3600. The same while the agent is idle |
| `showHealthyServices` | `false` | `true` |
| `showUnavailableOptionalSources` | `false` | `true` |
| `showServr` | `true` | `false` |
| `openrouterUsage` | `"auto"`, in `tenant-pi-core` `"off"` | `"auto"` shows the row when a key exists. `"off"` sends no request. A saved value stays, also when an earlier version wrote it |
| `timeZone` | None | A zone name such as `"America/New_York"`, for all dates and times of the footer and the local times of its report. The ISO times of the report stay in UTC. Without a name, or with an unknown one, it is the zone of the system |
| `healthUrls` | `{}` | [The health URLs](#check-the-health-of-a-service) |

## Check the health of a service

The footer can ask OpenKnowledge (`OK`) and OpenViking (`OV`) whether they answer. Enter **OpenKnowledge health URL** or **OpenViking health URL** in the menu (read [the warning](#change-the-operations-footer) first), or export a variable in the shell in which you then start Pi. The variable wins, and Pi never saves it. Replace the example addresses with the read-only health addresses of your services:

```bash
export OPS_FOOTER_OK_HEALTH_URL=http://127.0.0.1:4317/readyz
export OPS_FOOTER_OV_HEALTH_URL=http://127.0.0.1:1933/health
```

- The footer sends a GET request without a login. For a service that asks for a login, set up a safe local health address.
- It refuses a URL with a user name, a query or a fragment, and it follows no redirect.
- A good answer proves only that the address answers. A failure shows within one poll and the timeout.
- The footer never shows the URL, the answer or the error text. It reads no OAuth login for this check.

## Use the footer without the package

A kit profile loads the footer with the package `packages/tenantext`. Follow these steps only in a profile that does not load that package.

Warning: Powerline and this extension can replace each other's footer. Pi has room for one custom footer. `/ops-footer off` brings back the default footer of Pi, not the one of Powerline.

1. Turn off other extensions that set a footer.
2. Add `extensions/ops-footer/index.ts` as a Pi extension. The clone must also have `extensions/context-meter/service.ts`.
3. Run `/reload`.

The extension `context-meter` and the Codex provider are optional. Without the provider, the footer shows no Codex row. This extension does not replace the editor, the stash, the bash mode, the welcome or the queue of Powerline.
