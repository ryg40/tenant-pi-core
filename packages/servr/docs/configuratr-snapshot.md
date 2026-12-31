# Show the kit of another computer

The Configuratr page shows only the kit of its own computer. A public request never reaches another one. This page has the steps to link two computers: A is the one that you cannot always reach, and its servr stores a read-only copy of its page, a snapshot, on B. B links to that snapshot.

## Link two computers

Both computers run servr and the kit. Computer A stores its pages on B, as [a remote store](remote-store.md) (`artifactr setup --remote <host B>`).

1. On A, open `/configuratr` on the local address and press **Save snapshot**. The answer names the slug of the new page.
2. On A, add that slug and the link to B to `~/.config/tenant-servr/config.json`. Keep the other keys, and use your own names and address:

   ```json
   {"configuratr": {"snapshot": "<slug>", "hosts": [{"name": "<host B>", "url": "https://<servr of host B>/configuratr"}]}}
   ```

3. On B, add the same slug to its configuration file:

   ```json
   {"configuratr": {"hosts": [{"name": "<host A>", "snapshot": "<slug>"}]}}
   ```

4. Load `/configuratr` on B. The band links to the snapshot of A and shows its time.

No restart is needed. To undo the link, remove `hosts` and `snapshot`. The snapshot stays in the store until you archive and delete it.

## When a new snapshot is made

- With the key `snapshot`, each Save on the page replaces that snapshot, and its link stays. **Save snapshot** does the same.
- Without the key, only the button makes a snapshot, as a new page each time. Its answer shows the line for the configuration file.
- After you edit a settings file by hand, press the button.

A failed snapshot does not undo a Save. The answer says that it failed, and why. An upload takes at most 120 seconds, and the secret scan runs first. servr writes one line to its log for each upload and keeps the last result in `~/.local/state/tenant-servr/configuratr-snapshot.json`.

When the store on B has a [retention](pages.md#delete-old-pages-by-age), it deletes the snapshot when A makes no new one in that time.

## The keys

| Key | Value |
| --- | --- |
| `hosts` | Up to 4 objects. Each has a `name` of 1 to 40 characters and one of these two: `url`, the absolute `https:` or `http:` address of the Configuratr page of another servr, or `snapshot`, the slug of a snapshot in the store of this servr |
| `snapshot` | The slug of the page that each new snapshot replaces |

servr does not use a bad value, and the page says why. The server still starts. To show the links, servr runs no command and makes no network call.

A snapshot is one HTML file with no script and no control. It holds the name of the computer and the time of the snapshot.
