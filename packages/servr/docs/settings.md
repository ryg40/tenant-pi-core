# The settings of servr

servr and artifactr share one configuration file, `~/.config/tenant-servr/config.json`, or `$XDG_CONFIG_HOME/tenant-servr/config.json` when that variable holds an absolute path. It is one JSON object with mode 0600. The file is optional.

"By hand" means that you edit the file and keep its other keys. The `setup` commands keep each key that they do not change.

A change that counts after a restart needs `servr off` and `servr start`. With the [user service](user-service.md), use `systemctl --user start tenant-servr` in place of `servr start`.

| Key | What it sets | Who writes it | A change counts |
| --- | --- | --- | --- |
| `port` | The port of the server | `servr setup --port N`, after `servr off` | At the next start |
| `keyStore` | [Where the login key is stored](login.md#choose-where-the-key-is-stored) | `servr setup --key-store` | At the first start, or at the next `servr login rotate` |
| `remote` | [The computer that keeps the pages](remote-store.md) | `artifactr setup --remote HOST`, `--local` | At once |
| `retentionDays` | [The age at which pages are deleted](pages.md#delete-old-pages-by-age) | `artifactr retention` | At the next check, within one hour |
| `artifactrBrowser` | [The browser for the pictures](pictures.md#what-the-computer-needs), or `false` | By hand | At the next picture |
| `appPages` | [The sections with an app page](app-pages.md) | By hand | After a restart |
| `publicOrigin` | [The address of a reverse proxy](proxy.md) | `servr setup --public-origin` | After a restart of servr and of the live Walkr server |
| `walkrPublicOrigin` | [The old form of that key](proxy-reference.md#the-value-of-the-key) | An earlier version | After a restart, as above |
| `publicAuthentikUsers` | [The Authentik users that need no key](proxy.md#use-the-authentik-login-of-the-proxy) | By hand | At the next request |
| `frameParent` | [The site that may frame a few pages](proxy.md#show-a-page-in-a-frame-of-another-site) | By hand | After a restart |
| `configuratr` | [The kit, the profile, and the other hosts](configuratr.md#settings) of the Configuratr page | By hand | At the next request |
| `travelr` | [The runner and the trackers of Travelr](travelr-records.md) | By hand | At the next run |

The keys `origin`, `tokenFile`, and `clone` of an earlier design stay in the file and have no effect. `artifactr doctor` names them.

The memory viewer has a settings file of its own. See [the Memory section](web-app.md#the-memory-section).
