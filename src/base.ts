import { App, normalizePath } from "obsidian";
import { IrisSettings } from "./settings";
import { sanitizePath } from "./util";

/**
 * Generates an Obsidian Bases (.base) file that turns the imported notes and
 * reminders into a database: sortable/filterable table views built on the
 * YAML frontmatter the importer writes (source, apple_folder, created,
 * modified, apple_list, due, completed…).
 *
 * Requires Obsidian 1.9+ with the core "Bases" plugin enabled.
 */
export class BaseGenerator {
	constructor(private app: App, private settings: IrisSettings) {}

	/** Vault path of the .base file, always with a .base extension. */
	basePath(): string {
		let path =
			sanitizePath(this.settings.baseFilePath) ||
			"Apple Notes database.base";
		if (!path.toLowerCase().endsWith(".base")) path += ".base";
		return normalizePath(path);
	}

	/**
	 * Writes the .base file. When `overwrite` is false an existing file is
	 * left untouched, so view tweaks made in Obsidian's Bases UI survive
	 * automatic syncs; the explicit rebuild command passes true.
	 */
	async write(
		overwrite: boolean
	): Promise<{ path: string; wrote: boolean }> {
		const path = this.basePath();
		const parent = path.split("/").slice(0, -1).join("/");
		if (parent) await this.ensureFolder(parent);

		const exists = await this.app.vault.adapter.exists(path);
		if (exists && !overwrite) return { path, wrote: false };

		const content = this.render();
		if (exists) {
			await this.app.vault.adapter.write(path, content);
		} else {
			await this.app.vault.create(path, content);
		}
		return { path, wrote: true };
	}

	private render(): string {
		// With frontmatter enabled the `source` property is the most robust
		// selector (it follows notes wherever they are moved); without it we
		// fall back to matching the import folders.
		const withFm = this.settings.addFrontmatter;
		const notesFolder =
			sanitizePath(this.settings.notesFolder) || "Apple Notes";
		const remindersFolder =
			sanitizePath(this.settings.remindersFolder) || "Apple Reminders";

		const notesFilter = withFm
			? 'source == "apple-notes"'
			: `file.inFolder("${notesFolder}")`;
		const remindersFilter = withFm
			? 'source == "apple-reminders"'
			: `file.inFolder("${remindersFolder}")`;

		const lines = [
			"properties:",
			"  title:",
			"    displayName: Title",
			"  apple_folder:",
			"    displayName: Folder",
			"  created:",
			"    displayName: Created",
			"  modified:",
			"    displayName: Modified",
			"  apple_list:",
			"    displayName: List",
			"  due:",
			"    displayName: Due",
			"  completed:",
			"    displayName: Done",
			"views:",
			"  - type: table",
			"    name: All notes",
			"    filters:",
			"      and:",
			`        - ${notesFilter}`,
			"    order:",
			"      - file.name",
			"      - apple_folder",
			"      - created",
			"      - modified",
			"    sort:",
			"      - property: modified",
			"        direction: DESC",
			"  - type: table",
			"    name: Recent notes",
			"    filters:",
			"      and:",
			`        - ${notesFilter}`,
			"    limit: 25",
			"    order:",
			"      - file.name",
			"      - apple_folder",
			"      - modified",
			"    sort:",
			"      - property: modified",
			"        direction: DESC",
			"  - type: table",
			"    name: Reminders",
			"    filters:",
			"      and:",
			`        - ${remindersFilter}`,
			"    order:",
			"      - file.name",
			"      - apple_list",
			"      - due",
			"      - completed",
			"    sort:",
			"      - property: due",
			"        direction: ASC",
			"",
		];
		return lines.join("\n");
	}

	private async ensureFolder(path: string): Promise<void> {
		const normalized = normalizePath(path);
		if (await this.app.vault.adapter.exists(normalized)) return;
		try {
			await this.app.vault.createFolder(normalized);
		} catch (e) {
			if (!/exist/i.test((e as Error).message)) throw e;
		}
	}
}
