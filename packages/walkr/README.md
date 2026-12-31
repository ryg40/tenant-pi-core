# Walkr

Walkr has two modes: Compare and Feedback.

- **Compare** shows 2 to 4 prepared options of one change in your browser, side by side (4 in a 2 x 2 grid). The options are versions of a code change or of a short text.
- **Feedback** shows smaller pieces of work: one component preview, a tree of decisions, or a grill-me session.
  In a grill-me session, Option 1 starts with a full explanation and a small HTML overview. When you click **Expand**, a worker agent fills Options 2 and 3.
  A next round shows in the same session below the earlier rounds, so the session list keeps one row for each thread.

You pick or comment, and submit or ask for another round. By default, Walkr runs on your computer only. Walkr needs no account, cloud service or database.

The earlier modes are retired since 2026-11-23: Core (the page editor), Double, Coinflip, Trainer, the shared GUI and hosted mode. The release tag `portable/20261122-548259a` is the last release with their code. See the [changelog](CHANGELOG.md).

## Install

You need Node.js 20.19.0 or newer and Git. The package has no runtime dependency.
The optional app page needs one build with Node.js 24: `walkr build`. See [The app page](docs/server.md#turn-the-app-page-on-or-off).

Walkr is the package `packages/walkr` of the tenant-pi kit. `install.sh --with walkr` of the kit installs it for a Pi profile.
To install Walkr by itself, clone the kit with the command in the `README.md` at its top. Then run, with the folder of your clone:

```sh
cd <kit clone>/packages/walkr && ./install.sh
```

The script links the three commands `walkr`, `walkr-compare` and `walkr-feedback` into `~/.local/bin` and installs the agent skills.
The [install guide](INSTALL.md) explains each option, the manual steps and the uninstall.

## Quick start

1. Ask your agent for a comparison, for example `/walkr compare cfn options` or `/walkr simplify ticket`.
2. The agent prepares the options and runs `walkr-compare create`. It gives you the private URL of the page.
3. Read the options in the page, pick one, and select Submit (done) or Next round.
4. The agent gets your result from `walkr-compare wait`, and the page shows that the agent received it.

You seldom type these commands yourself. The agent skills tell the agent to run them.
`walkr setup` installs five skills: `walkr`, `walkr-compare`, `walkr-feedback`, `walkr-wayfinder` and `walkr-grill-me`. `walkr setup --global` installs them for your user. The installer runs setup for you.

## Commands, page and data

| Part | Where |
| --- | --- |
| The Compare page, request format, commands and HTTP interface | [Compare](docs/compare.md) |
| The Feedback mode: component previews, decision trees, grill-me sessions and the contract of the worker agent | [Feedback](docs/feedback.md) |
| One review for the designs of several builders: the Splice layout and the command `walkr-feedback relay` | [The renderer queue](docs/splice.md#the-renderer-queue) |
| The commands and the skills, and what setup writes | [Commands and skills](docs/modes.md) |
| A read-only page for the sessions of several computers | [Mirror](mirror/README.md) |
| The words | [Glossary](GLOSSARY.md) |

servr, the local server of the kit, shows the Compare page in its section Walkr, on its own port. See `packages/servr/README.md` of the kit.

## Credits

Walkr is a fork of [Human Review](https://github.com/petergyang/human-review) 0.8.2 by Peter Yang, from upstream commit `f9a5581`, under the MIT license.

## License

MIT. See [LICENSE](LICENSE).
