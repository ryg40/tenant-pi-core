# Walkr

The `walkr` module shows choices on a page in your browser. It has two modes:

- **Compare** (`walkr-compare`) shows 2 to 4 full options side by side.
- **Feedback** (`walkr-feedback`) shows smaller pieces of work: a component preview, a decision tree, or a grill-me session. In a grill-me session, Option 1 starts with a full explanation and a small HTML overview, and **Expand** fills Options 2 and 3 on demand.

[The package README](../../packages/walkr/README.md), [the Compare guide](../../packages/walkr/docs/compare.md) and [the Feedback guide](../../packages/walkr/docs/feedback.md) have the details. `<clone>` is the folder of the kit repository. `<profile>` is the folder of your Pi profile.

## What you need

- The `node` command must be on the `PATH`. The commands themselves need no npm package.
- The setup writes skills to `~/.codex/skills` and `~/.agents/skills`, and makes `~/.codex` and `~/.agents` when they are absent.
- A skill folder of the same name with other files stops the setup. Only you decide whether to move it outside the skill roots.
- A browser on the same computer or a reviewed network setting.

## Add walkr

Do [add a module](modules.md#add-a-module) with `walkr` in the `--with` list. The installer does this:

1. It checks that the `node` command is on the `PATH`.
2. It links the three commands `walkr`, `walkr-compare` and `walkr-feedback` into `~/.local/bin`. The step replaces a link only when its target belongs to a package named `walkr` in `package.json`. It keeps each unidentified link or other file of these names, then ends with an error that names the file. A failed link creation also makes the install fail and skips the Walkr setup. The profile launcher adds `~/.local/bin` at the end of `PATH`.
3. It removes the links `walkr-core`, `walkr-double`, `walkr-coinflip` and `walkr-trainer` of an earlier install, each one only when its target belongs to a package named `walkr`. A file or a link of another owner with such a name stays.
4. It runs the setup of Walkr for your account. The setup writes the skills `walkr`, `walkr-compare`, `walkr-feedback`, `walkr-wayfinder` and `walkr-grill-me`, and their prompts to `<profile>/prompts`. Each Pi prompt names its skill file in `~/.agents/skills`.
   - It prints one line for each written or removed file. A changed Walkr skill or prompt stops the setup; the line names the file.
   - It removes the skills and the prompts of the [retired modes](#retired-modes-of-walkr) that an earlier setup wrote and that are unchanged. A retired file that you changed stays, and the setup prints its path.
5. It builds the optional [app page](#turn-the-app-page-of-compare-on-or-off) of Compare.

The setup writes the absolute path of this clone into each skill, so the package is not an entry of `settings.packages`. After you move the clone, install the module again from its new place, as in [add a module](modules.md#add-a-module).

`walkr setup --help` prints help without writing files.

## Use walkr

In Pi, type `/walkr` with a request, for example `/walkr compare cfn options` or `/walkr simplify ticket`. Each Compare workflow asks its questions before it prepares the options, with `ask_user_question` of the `questions` component.

The Walkr server listens on `127.0.0.1`. It serves Compare and Feedback routes, the two theme files and a local health check (`/health`). With a remote store saved by `artifactr setup --remote HOST`, `walkr-compare` works on HOST; `walkr-compare --here` works on this computer.

- **With the `servr` module**, the page is also on the port of servr; see [the Walkr page on servr](servr-reference.md#the-walkr-page-on-servr). When no address comes, `/walkr` is a text page that names `servr walkr-url`. `servr off` also stops the live Walkr server.
- **Without `servr`**, Walkr works on its own port, and nothing listens on port 6790.
- The kit no longer tests Sheprd. The optional Sheprd link is still in the code and is off by default: leave `WALKR_SHEPRD_CONNECT` unset, and open the page URL that the command prints in a browser. For an old setup, see [the Sheprd link](../../packages/walkr/docs/server.md#sheprd-link-optional).

### Open the page from another computer

Warning: with `HUMAN_REVIEW_BIND=0.0.0.0`, each device of your networks can reach the server over plain HTTP. On the direct Walkr port, an allowed host serves the shared page without the servr login. Keep the secret page URL private.

[Open Walkr from another computer](../../packages/walkr/docs/remote.md) has the steps for each way: remote mode, your network, and a public origin.

The package also holds an optional [Compare mirror](../../packages/walkr/mirror/README.md): a persistent, read-only page for the session records of more than one computer. Only you start it, by hand.

## Turn the app page of Compare on or off

The app page is optional and off by default. The build alone does not change the page. See [the app page](../../packages/walkr/docs/server.md#turn-the-app-page-on-or-off) for the build, its Node 24 search and the fallback to the classic page.

1. Turn it on with one of these:
   - With servr, add `walkr` to the key `appPages` of `~/.config/tenant-servr/config.json`, for example `"appPages": ["travelr", "walkr"]`. To turn it off, remove it.
   - Without servr, set the variable `HUMAN_REVIEW_APP` of the Walkr server: `1` is on, `0` is off. The variable overrides the key, so unset it when the key shall decide.
2. Restart the live Walkr server, because it reads the switch at its start. When none runs, the next `walkr-compare` or `/walkr` starts one.

**The build.** The installer runs `walkr build --if-needed`. It needs Node 24 and npm, and the network when the dependencies do not match the lock. Without Node 24 or npm, the step prints one line that ends with `keeping the classic page`. A failed build prints its output and a warning. In both cases the install goes on. `INSTALL_SKIP_PACKAGES=1` skips the step, and `--dry-run` names it.

## Retired modes of Walkr

Core, Double, Coinflip, Trainer, the shared GUI and hosted mode are retired since 2026-11-23. The release tag `portable/20261122-548259a` is the last release with their code. A saved record of a retired mode stays on disk untouched. A retired command name of an earlier install (`walkr-core`, `walkr-double`, `walkr-coinflip`, `walkr-trainer`) prints one line that names `walkr-compare` and the tag, and exits with code 2.

## Remove walkr

No step of the kit removes it.

Warning: the skills, their manifests and the command links serve every profile, and the prompts of the other profiles name those skill files.

1. In this profile, delete the unchanged prompts that `<profile>/.walkr-setup.json` names, then that manifest.
2. Only when no other profile and no other agent of your account uses Walkr:
   - Delete the links `walkr`, `walkr-compare` and `walkr-feedback` in `~/.local/bin` that `readlink` shows to point to the Walkr package.
   - In `~/.codex` and `~/.agents`, delete the unchanged skill files that `.walkr-setup.json` names, then that manifest. Keep user-owned skill folders and their contents.

Not verified: a Walkr workflow in a Pi session from this package. The [macOS trial](macos-maintenance.md#trial-with-a-temporary-home-directory) opened Compare and Feedback through servr, without the app build.
