import { App, FileSystemAdapter, normalizePath } from "obsidian";
import { copyFile, mkdir, readdir } from "fs/promises";
import { homedir } from "os";
import { join, basename, extname } from "path";

/**
 * Apple Notes stores attachment files inside its group container, outside
 * of what the Notes scripting interface exposes. We locate them on disk by
 * file name and copy them into the vault.
 *
 * Reading this container requires Obsidian to have **Full Disk Access**
 * (System Settings → Privacy & Security → Full Disk Access).
 */
const NOTES_CONTAINER = join(
	homedir(),
	"Library",
	"Group Containers",
	"group.com.apple.notes",
	"Accounts"
);

export class AttachmentExporter {
	/** lowercased basename -> absolute source paths */
	private index: Map<string, string[]> | null = null;
	/** absolute source path -> vault-relative target path (already copied) */
	private copied = new Map<string, string>();
	private usedTargets = new Set<string>();
	private indexError: string | null = null;

	constructor(
		private app: App,
		/** Vault-relative folder where attachments are written. */
		private targetFolder: string
	) {}

	get hadIndexError(): string | null {
		return this.indexError;
	}

	private getBasePath(): string | null {
		const adapter = this.app.vault.adapter;
		if (adapter instanceof FileSystemAdapter) {
			return adapter.getBasePath();
		}
		return null;
	}

	/** Walks the Notes container once and indexes every file by name. */
	private async buildIndex(): Promise<void> {
		if (this.index) return;
		const map = new Map<string, string[]>();
		try {
			await this.walk(NOTES_CONTAINER, map, 0);
		} catch (e) {
			this.indexError = (e as Error).message;
		}
		this.index = map;
	}

	private async walk(
		dir: string,
		map: Map<string, string[]>,
		depth: number
	): Promise<void> {
		// Guard against pathological depth; the Notes tree is shallow.
		if (depth > 8) return;
		let entries;
		try {
			entries = await readdir(dir, { withFileTypes: true });
		} catch (e) {
			// Permission denied here usually means Full Disk Access is missing.
			if (depth === 0) this.indexError = (e as Error).message;
			return;
		}
		for (const entry of entries) {
			const full = join(dir, entry.name);
			if (entry.isDirectory()) {
				await this.walk(full, map, depth + 1);
			} else if (entry.isFile()) {
				const key = entry.name.toLowerCase();
				const list = map.get(key);
				if (list) list.push(full);
				else map.set(key, [full]);
			}
		}
	}

	/**
	 * Copies the given attachments into the vault and returns the
	 * vault-relative paths that were successfully exported, in input order.
	 */
	async export(attachmentNames: string[]): Promise<string[]> {
		if (!attachmentNames.length) return [];
		await this.buildIndex();
		const base = this.getBasePath();
		if (!base || !this.index) return [];

		const targetDirAbs = join(base, normalizePath(this.targetFolder));
		const out: string[] = [];

		for (const name of attachmentNames) {
			const sources = this.index.get(name.toLowerCase());
			if (!sources || !sources.length) continue;
			const source = sources[0];

			let rel = this.copied.get(source);
			if (!rel) {
				const targetName = this.uniqueTargetName(name);
				try {
					await mkdir(targetDirAbs, { recursive: true });
					await copyFile(source, join(targetDirAbs, targetName));
				} catch (e) {
					if (!this.indexError) {
						this.indexError = (e as Error).message;
					}
					continue;
				}
				rel = normalizePath(`${this.targetFolder}/${targetName}`);
				this.copied.set(source, rel);
			}
			out.push(rel);
		}
		return out;
	}

	private uniqueTargetName(name: string): string {
		const safe = basename(name).replace(/[\\/:*?"<>|]/g, "_");
		if (!this.usedTargets.has(safe.toLowerCase())) {
			this.usedTargets.add(safe.toLowerCase());
			return safe;
		}
		const ext = extname(safe);
		const stem = safe.slice(0, safe.length - ext.length);
		let i = 1;
		let candidate = `${stem} (${i})${ext}`;
		while (this.usedTargets.has(candidate.toLowerCase())) {
			i++;
			candidate = `${stem} (${i})${ext}`;
		}
		this.usedTargets.add(candidate.toLowerCase());
		return candidate;
	}
}
