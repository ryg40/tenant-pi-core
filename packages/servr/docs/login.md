# Log in and change the login key

The pages of servr need a login: the user `admin` and a key. On the local address, no setting turns the login off. The first `servr start` makes the key and writes it into a password system of your computer. [The login reference](login-reference.md) has the files, the stores, and the rules of the browser session.

## Choose where the key is stored

Do this before the first `servr start`. Without a choice, servr takes the first system that works, in this order:

1. The macOS Keychain, on macOS.
2. Bitwarden, when an unlocked session exists.
3. Vault, when `VAULT_ADDR` is set and `vault token lookup` works.

When none of them works, `servr start` exits with code 6 and starts no server. Then use one of these ways:

- **Unlock Bitwarden.** Sign in to `bw` first. With shell tracing off, run `export BW_SESSION="$(bw unlock --raw)"`, then run `servr start` in the same shell.
- **Name a system.** `file` writes the key as plain text into `~/.config/tenant-servr/admin-key` with mode 0600. It is for a computer with no password system, and servr takes it only when you choose it. Run `servr setup --key-store keychain|bitwarden|vault|file`. When that system fails, `servr start` exits with code 6 and names the fix.

`servr setup --key-store auto` goes back to the order above.

To move the key to another system later, run `servr setup --key-store` with its name and then [make a new key](#make-a-new-key).

## Find the key

Run `servr login status`. It names the store, the item, the creation time, and the file with the hash of the key, and it says whether the running server uses this key. It never prints the key. Open the item in your password system, or open the file `admin-key` when you chose `file`.

`servr --json login status` prints the same facts as one JSON object.

## Make a new key

Warning: a new key ends each browser session. Each browser must log in again.

When an HTTPS proxy in front of servr filters cookies, read [the cookie name after a new key](proxy.md#change-the-cookie-name-after-a-new-key) first. Else the login through the proxy stops working.

Run `servr login rotate`, or `/servr rotate` in an agent session. It writes the new key into the store of your setting and prints the store and the item. The server needs no restart.

When a store does not work, the command exits with code 6:

- When it could not read the present key, nothing changed. Open the password system as [above](#choose-where-the-key-is-stored) and run the command again.
- When it failed later, the message says so. The key that the store holds then works, the old one or the new one. `servr login status` names the entry `pending`. Run `servr login rotate` again.

## Recover when the old item cannot be read

Warning: this command also ends each browser session, and it needs the same care with [a proxy that filters cookies](proxy.md#change-the-cookie-name-after-a-new-key).

Do this only when the item is gone or cannot be repaired, not when the password system is locked.

Run `servr login rotate --fresh`. It reads no old item and writes a new key into a new item, as the first start does. It works when one password system works.

An old Bitwarden item stays there. The Keychain, Vault, and the file have one item each, and that item gets the new key. A failed first start or a failed `--fresh` can leave an extra Bitwarden item of the same name. `servr login status` names the one in use.

## Log out

Choose **Log out** in the band at the top of a page. A session also ends 7 days after its last request.
