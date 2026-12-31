// The tenant-pi kit added this file: One pending queue folder for each destination. See ../README.md.
/**
 * Which folder of the pending queue belongs to a connection.
 *
 * An entry of the shared queue does not say which server it was made for. The
 * kit therefore gives each destination (server address, account, user and auth
 * mode) a folder of its own below the queue folder and hands that folder to
 * `shared/pending-queue.mjs` as `pendingDir`. Files directly in the queue folder
 * have no known destination: they come from an earlier version of the kit or from
 * another OpenViking plugin, and the kit does not send them. Every harness of the
 * kit uses this module, so they share the entries of one destination.
 */
import { createHash } from "node:crypto";
import { readdir, readFile } from "node:fs/promises";
import { basename, dirname, join } from "node:path";
import { userOvDir } from "../shared/home.mjs";
import { cleanStale } from "../shared/pending-queue.mjs";

/** The name of a destination folder. The prefix keeps the kit away from folders of other programs. */
export const DESTINATION_NAME = /^to-[0-9a-f]{16}$/;

/** The queue folder that all destinations share, by the rule of pending-queue.mjs. */
export function pendingBase() {
  return process.env.OPENVIKING_PENDING_DIR || join(userOvDir(), "pending");
}

/**
 * The address without the parts that can hold a password or a token (user
 * info, query). "" for an address that no request can reach.
 */
function serverAddress(value) {
  try {
    const url = new URL(String(value || "").trim());
    if (!/^https?:$/.test(url.protocol)) return "";
    return url.origin + url.pathname.replace(/\/+$/, "");
  } catch {
    return "";
  }
}

/**
 * The queue folder of the connection in `cfg`. The API key is no part of it.
 * The auth mode is: without the identity headers the server takes the user of
 * the key, not the account and user named here. `accountId` and `userId` are the
 * older spellings of the shared loader.
 */
export function destinationPendingDir(cfg, base = pendingBase()) {
  const destination = [
    serverAddress(cfg.baseUrl || cfg.endpoint),
    String(cfg.account || cfg.accountId || ""),
    String(cfg.user || cfg.userId || ""),
    Boolean(cfg.sendIdentityHeaders),
  ];
  return join(base, `to-${createHash("sha256").update(JSON.stringify(destination)).digest("hex").slice(0, 16)}`);
}

/**
 * The queue folder itself and the folders of the other destinations: real
 * folders with a name that only the kit uses, no links. Empty when `ownDir` is no
 * destination folder: its parent is then not the queue folder. A queue folder
 * that cannot be read throws, unless it does not exist.
 */
export async function otherPendingDirs(ownDir) {
  if (!DESTINATION_NAME.test(basename(ownDir))) return [];
  const base = dirname(ownDir);
  let items;
  try {
    items = await readdir(base, { withFileTypes: true });
  } catch (error) {
    if (error?.code === "ENOENT") return [];
    throw error;
  }
  return [base, ...items
    .filter((item) => item.isDirectory() && DESTINATION_NAME.test(item.name) && item.name !== basename(ownDir))
    .map((item) => join(base, item.name))];
}

/**
 * Remove the entries over the age limit that no replay of this connection
 * reaches. The own folder is left out: its replay sends first and cleans after.
 * An error in one folder goes to `onError` and does not stop the others.
 */
export async function cleanOtherDestinations(ownDir, onError = () => {}) {
  for (const pendingDir of await otherPendingDirs(ownDir)) {
    try {
      await cleanStale({ pendingDir });
    } catch (error) {
      onError(error);
    }
  }
}

/**
 * Whether a message of this session is in the own folder, claimed or not, or
 * waits in another one: it did not reach the server. A folder that cannot be
 * read, or a file that is gone between the list and the read (another process
 * claimed, retried or sent it), counts as waiting; the next turn looks again.
 */
export async function hasHiddenMessage(sessionId, ownDir) {
  try {
    for (const dir of [ownDir, ...await otherPendingDirs(ownDir)]) {
      const names = await readdir(dir).catch((error) => {
        if (error?.code === "ENOENT") return [];
        throw error;
      });
      for (const name of names) {
        if (!/\.(json|processing)$/.test(name)) continue;
        const text = await readFile(join(dir, name), "utf8");
        let entry;
        try {
          entry = JSON.parse(text);
        } catch {
          continue; // Unattributable, and no replay ever sends it.
        }
        if (entry?.type === "addMessage" && entry.sessionId === sessionId) return true;
      }
    }
    return false;
  } catch {
    return true;
  }
}
