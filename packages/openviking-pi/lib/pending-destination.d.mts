// The tenant-pi kit added this file: Types of pending-destination.mjs. See ../README.md.
type Connection = {
  baseUrl?: string; endpoint?: string; account?: string; accountId?: string; user?: string; userId?: string; sendIdentityHeaders?: boolean;
};
export declare const DESTINATION_NAME: RegExp;
export declare function pendingBase(): string;
export declare function destinationPendingDir(cfg: Connection, base?: string): string;
export declare function otherPendingDirs(ownDir: string): Promise<string[]>;
export declare function cleanOtherDestinations(ownDir: string, onError?: (error: unknown) => void): Promise<void>;
export declare function hasHiddenMessage(sessionId: string, ownDir: string): Promise<boolean>;
