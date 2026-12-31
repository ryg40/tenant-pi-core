# Maintain the architecture page

For the maintainer: how to change [the interactive page](architecture.md#open-the-interactive-page), check it, and build a private copy with values of one computer.

## Change the page

Run all commands on this page from the root of the clone. They need only the Python standard library.

1. Change the model `docs/architecture/model.json`, or the renderer in `scripts/architecture_build.py`. Do not change the built HTML: the next build replaces it.
2. Build the page and run the checks:

   ```sh
   python3 scripts/architecture_build.py
   python3 scripts/architecture_build.py --check
   PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_architecture_build -q
   python3 scripts/doc_check.py
   python3 scripts/publish_check.py
   python3 scripts/publish_check.py --public
   ```

`--check` writes nothing, and fails when the file on disk differs from the build. The tests also check that the build gives the same result each time, the manifest coverage, the file references, the rules for public text, and the routes of the connectors. A refused model gives one `rule: field` line on standard error and exit code 2, and the builder writes nothing.

The builder also reads `config/manifest.json`. It takes the edition from the marker files that `packages/servr/server/edition.py` reads. For a harness that the edition does not have, it leaves out the modules, their links, and each sentence about that harness.

## Browser checks

These optional checks need Python Playwright with its Chromium browser, and install nothing. When the browser is missing, they fail. They open the built files with the network blocked, draw both editions at a desktop and a narrow size, measure the real text, and test the navigation.

```sh
ARCHITECTURE_BROWSER_TESTS=1 PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_architecture_build -q
```

To keep the screenshots, put `ARCHITECTURE_SCREENSHOT_DIR=<folder>` in front of the command. The folder must exist and be outside the clone.

## Local edition

The local edition shows values of one computer that you write down yourself, for development only. The builder scans nothing.

Warning: the local edition holds host values. Never publish it. Put host values only into `docs/architecture/local-values.json`, never into the public model. `.gitignore` names that file and `docs/architecture-local.html`, and the publish check excludes both. Keep them untracked.

1. When you have no `docs/architecture/local-values.json`, create it with this text:

   ```json
   {"values": {}, "planned": [], "views": {}, "tour": []}
   ```

2. Add what you need:
   - `values`: what stands in place of a placeholder. The build fails for an unknown name, for a new placeholder that no added view or tour uses, and for a public placeholder that the public model does not use.
   - `planned`: the placeholders whose value is a plan. A node that uses one gets the tag `planned value, not a record`.
   - `views`: additions to a view. For a tab of its own, add a view with `id`, `label`, `summary`, `groups`, `nodes`, and `edges`.
   - `tour`: more steps.
3. Build and check. The build writes `docs/architecture-local.html`, and does not change your values:

   ```sh
   python3 scripts/architecture_build.py --local
   python3 scripts/architecture_build.py --local --check
   ```

## The fields of the model

| Field | Rule |
| --- | --- |
| Group `x`, `y`, `cols`, `nodeW`, `gapY` | Position and size of the grid. Groups must not overlap |
| View `boundaries` | Optional outer frames with their size. They show a scope, not a sandbox |
| Node `id`, `group`, `kind` | A unique name, the group, and the color of the legend |
| Node `label`, `sub`, `summary`, `tags` | The text of the card and of the details |
| Node `files`, `doc`, `script` | The proof. A path of the repository must be in the publish set |
| Node `drill` | The view that the details offer |
| Node `component` | The ID in the manifest. Each component of the manifest has exactly one node in the catalog |
| Edge `from`, `to`, `label`, `style` | The two ends, the call, and the style of the line |
| Edge `points`, `labelAt` | The corners of the route and the place of the label. A visible connection needs both. Its lines are horizontal or vertical |
| Edge `detailOnly` | The connection is in the details, the search, and the path finder, and is not drawn |

- Give a visible connection a lane of its own. It can cross the frame of its two groups at a right angle. It must not run along a frame, or go through another card, a title, or a label.
- A label must not touch a card, a frame, or another label.
- The browser checks measure the real text. A check of the cards alone does not prove these rules.
