# The Configuratr page

`/configuratr` shows the tenant-pi kit of the computer that runs servr: its modules, the settings of the agent programs, the skills, and the models. On the local address you can change a fixed set of settings. On the public origin the page only reads.
It shows only the agent programs of your edition of the kit. The core edition has only Pi, also when files of another program exist.

## What the page shows

1. **Modules**: each optional part of the kit with its state, one for the whole computer. The reading takes some seconds, and servr keeps it for 60 seconds. The band names the computer and the time of the reading.
2. **Settings**: the settings file of the Pi profile, `<profile>/settings.json`, with these keys: `defaultProvider`, `defaultModel`, `defaultThinkingLevel`, `enabledModels`, `modelThinkingLevels`, `packages`, `extensions`, `skills`, `defaultTools`, `theme`.
   The page says when a file is missing or is no JSON object.
3. **Skills**: each skill of the kit, with a mark for each agent program that can load it. The mark means that a skill folder of the program links to this skill of the kit, or holds the copy that the setup of Walkr wrote. The page does not follow links inside such a folder. Another skill of the same name gives no mark. For Pi, the page looks in `<profile>/skills`, `~/.agents/skills`, and the lists of the profile settings.
4. **Models**: the default model and thinking level, then the roles of the Herdr skill from `~/.config/herdr-skill/models.json` (below `XDG_CONFIG_HOME` when it is set), with the reviewer slots 1 to 4.
5. **Explanations**: a text for each part of the kit. Each entry above links to its text.

The page and its reads never show the keys `env`, `hooks`, and `permissions`. It also hides each key whose name holds `key`, `token`, `secret`, `password`, `auth`, or `header`, also inside another value. The user name and password in an address show as `***@`.

## Change a setting

You can change a setting only on the local address. `packages`, `extensions`, and `skills` stay read-only as settings, because they load code at the next start. In the role table, you can change the model and the thinking level of the roles `coordinator`, `researcher`, `scout`, `worker`, and `reviewer`, and the four reviewer slots.

1. On the classic page, change the value and press **Review**. On the app page, choose a cell and change the value in the small dialog. The page shows the old and the new value.
2. Press **Save** on the classic page, or **Save now** on the app page. servr first writes a copy of the file, `<name>.bak-<UTC time>` with mode 0600, beside it. It then changes only that one entry.
3. Start a new session of the agent program, because it reads its settings at the start.

To undo a change, copy the `.bak-` file over the settings file.

When the file changed after the review, servr saves nothing and makes no copy. On the app page, choose **Reload** to read the files again. It names each change that it had to drop.

servr refuses these values:

- A value of the wrong type, or a text with a control character.
- A thinking level other than `off`, `minimal`, `low`, `medium`, `high`, `xhigh`, and `max`.
- In `defaultTools`, a name that the file does not hold already and that is no tool of Pi, because Pi drops such a name without an error. The tools are `read`, `bash`, `powershell`, `edit`, `write`, `grep`, `find`, `ls`, `codemode`, and `tool_search`, also as `+name` or `-name`.

It also refuses a missing file, a link, and a file that it cannot write back unchanged, for example one with another indent. It creates no file.

### The app page

[The app page](app-pages.md) shows the same values in one table: a row for each function and a column for each agent program. The rows that differ come first.

- A model field is a list of the names that this computer knows now. Choose the provider first. **Other value** takes a name that is not in the list.
- The words `not in the list` and the state `!` mark a saved name that the list does not have. The name can be wrong, or the list can leave it out. The list of Pi has only the providers whose key the servr process can see, not one whose key is only in your shell. Entries of `enabledModels` get no mark.
- When the list cannot be read, the field takes any text.
- A dashed cell with a lock cannot change here. Its dialog says why. On the public origin, each cell has a lock.
- Choose the name of a row to see all its values, the raw JSON, and the guide.
- `Escape` drops a change only while the small dialog has the focus.
- The address can open one place: `#skills` a group, and `#x-<name>` the guide of an entry.

## Turn a skill off or on

On the local address, each skill has a box for each agent program. Clear or check the box, press **Review**, then **Save**. The choice stays after an install of the kit.

- For Pi, servr writes `+` and `-` entries in the list `skills` of the profile settings.

## Settings

The key `configuratr` of [the configuration file](settings.md) is an object with these keys. servr reads it at each request, so a change needs no restart. The page says when it does not use a value.

| Key | Value |
| --- | --- |
| `kit` | The absolute path of the kit to show. Default: the clone that servr runs from |
| `profile` | The absolute path of the Pi profile. Default: the profile that `~/.local/bin/pi` starts, else `PI_CODING_AGENT_DIR` of the server, else `~/.pi/profiles/tenant-pi` |
| `hosts`, `snapshot` | [The kit of another computer](configuratr-snapshot.md) |

## The reads and writes

The reads follow [the rules of the reads](routes.md#the-data):

| Read | Answer |
| --- | --- |
| `GET /api/v1/configuratr/inventory` | The data of the page. Only the local address gets `edit: true` and the facts of the controls. |
| `GET /api/v1/configuratr/known` | The lists of the model fields, up to 60 seconds old. For Pi, they come from `pi --list-models`, and for the Herdr roles from the table of the Herdr skill. A list is left out when its program is missing, fails, needs more than 20 seconds, prints more than 1 MiB, or leaves a process behind. On the public origin there is no list, and no program runs. |
| `GET /api/v1/configuratr/explanations/<id>` | One explanation. An unknown ID gets 404. |

The writes are `POST /api/configuratr/preview` and `/save` for one setting, `POST /api/configuratr/skills/preview` and `/skills/save` for the boxes of the skills, and `POST /api/configuratr/snapshot` with the body `{}`:

- They work only on the local address. A public request gets 404.
- They need an admin session. The local token of the command line gets 401.
- They need exactly one `Origin` equal to the origin of the server, and `Sec-Fetch-Site` as `same-origin` or absent. Else they get 403.
- The body is JSON with `Content-Type: application/json`, exactly one `Content-Length`, and at most 16384 bytes, or 65536 for the skills. A body with `Transfer-Encoding` gets 411. On Linux, the connection must belong to the user of the server.
- The answer of `preview` has a version of the file. `save` sends it back, and servr answers 409 when the file is another one or has changed. An unknown key or value gets 400.
