import {
	App,
	Notice,
	Platform,
	Plugin,
	PluginSettingTab,
	Setting,
} from "obsidian";
import {
	DEFAULT_SETTINGS,
	IrisSettings,
	SyncTarget,
} from "./src/settings";
import { ImportResult, Importer } from "./src/importer";
import { BaseGenerator } from "./src/base";

export default class IrisPlugin extends Plugin {
	settings: IrisSettings;
	private busy = false;
	private syncIntervalId: number | null = null;

	async onload() {
		await this.loadSettings();

		this.addRibbonIcon("download", "Import Apple Notes & Reminders", () => {
			void this.importAll();
		});

		this.addCommand({
			id: "import-apple-notes",
			name: "Import Apple Notes",
			callback: () => void this.runImport("notes"),
		});

		this.addCommand({
			id: "import-apple-reminders",
			name: "Import Apple Reminders",
			callback: () => void this.runImport("reminders"),
		});

		this.addCommand({
			id: "import-apple-all",
			name: "Import Apple Notes and Reminders",
			callback: () => void this.importAll(),
		});

		this.addCommand({
			id: "rebuild-notes-database",
			name: "Rebuild notes database (.base)",
			callback: () => void this.rebuildDatabase(),
		});

		this.addSettingTab(new IrisSettingTab(this.app, this));

		if (this.settings.syncOnStartup) {
			this.app.workspace.onLayoutReady(() => {
				void this.autoSync();
			});
		}
		this.setupAutoSync();
	}

	onunload() {
		if (this.syncIntervalId !== null) {
			window.clearInterval(this.syncIntervalId);
			this.syncIntervalId = null;
		}
	}

	/** (Re)installs the recurring auto-sync timer from current settings. */
	setupAutoSync() {
		if (this.syncIntervalId !== null) {
			window.clearInterval(this.syncIntervalId);
			this.syncIntervalId = null;
		}
		const mins = this.settings.autoSyncIntervalMinutes;
		if (mins && mins > 0) {
			this.syncIntervalId = window.setInterval(
				() => void this.autoSync(),
				mins * 60 * 1000
			);
			this.registerInterval(this.syncIntervalId);
		}
	}

	private isSupported(notify = true): boolean {
		if (!Platform.isDesktopApp) {
			if (notify)
				new Notice("Iris: Apple import only works in the desktop app.");
			return false;
		}
		if (Platform.isMacOS === false) {
			if (notify)
				new Notice("Iris: Apple Notes/Reminders import requires macOS.");
			return false;
		}
		return true;
	}

	async importAll() {
		if (!this.isSupported()) return;
		await this.runImport("notes");
		await this.runImport("reminders");
	}

	/** Background import triggered by the timer or on startup. */
	private async autoSync() {
		if (!this.isSupported(false)) return;
		const target: SyncTarget = this.settings.autoSyncTargets;
		if (target === "both" || target === "notes") {
			await this.runImport("notes", { silent: true });
		}
		if (target === "both" || target === "reminders") {
			await this.runImport("reminders", { silent: true });
		}
	}

	private async runImport(
		kind: "notes" | "reminders",
		opts: { silent?: boolean } = {}
	) {
		if (!this.isSupported(!opts.silent)) return;
		if (this.busy) {
			if (!opts.silent)
				new Notice("Iris: an import is already running.");
			return;
		}
		this.busy = true;

		const label = kind === "notes" ? "notes" : "reminders";
		const progress = opts.silent
			? null
			: new Notice(`Iris: importing Apple ${label}…`, 0);
		try {
			const importer = new Importer(this.app, this.settings);
			const result: ImportResult =
				kind === "notes"
					? await importer.importNotes()
					: await importer.importReminders();
			progress?.hide();

			const summary =
				`Iris: imported ${result.imported} ${label}` +
				(result.skipped ? `, skipped ${result.skipped} existing` : "") +
				` → ${result.folder}`;
			// Stay quiet on a no-op background sync; always report otherwise.
			if (!opts.silent || result.imported > 0 || result.warning) {
				new Notice(summary);
			}
			if (result.warning) {
				new Notice(`Iris: ${result.warning}`, 10000);
			}
			// Make sure the database exists; never clobber user view tweaks.
			if (this.settings.generateBase) {
				await this.ensureDatabase();
			}
		} catch (e) {
			progress?.hide();
			console.error("Iris import failed", e);
			new Notice(
				`Iris: failed to import ${label}. ${(e as Error).message}`,
				10000
			);
		} finally {
			this.busy = false;
		}
	}

	/**
	 * Creates the .base database file if it doesn't exist yet. Silent and
	 * non-fatal: an import must never fail because of the database.
	 */
	private async ensureDatabase() {
		try {
			await new BaseGenerator(this.app, this.settings).write(false);
		} catch (e) {
			console.error("Iris: could not create the .base database", e);
		}
	}

	/** Explicitly (re)writes the .base database, overwriting an existing one. */
	private async rebuildDatabase() {
		try {
			const { path } = await new BaseGenerator(
				this.app,
				this.settings
			).write(true);
			new Notice(`Iris: notes database written to ${path}`);
		} catch (e) {
			console.error("Iris: rebuilding the .base database failed", e);
			new Notice(
				`Iris: failed to write the database. ${(e as Error).message}`,
				10000
			);
		}
	}

	async loadSettings() {
		this.settings = Object.assign(
			{},
			DEFAULT_SETTINGS,
			await this.loadData()
		);
	}

	async saveSettings() {
		await this.saveData(this.settings);
	}
}

class IrisSettingTab extends PluginSettingTab {
	constructor(app: App, private plugin: IrisPlugin) {
		super(app, plugin);
	}

	display(): void {
		const { containerEl } = this;
		containerEl.empty();

		/* ----------------------------- Notes ----------------------------- */
		new Setting(containerEl).setName("Apple Notes").setHeading();

		new Setting(containerEl)
			.setName("Notes folder")
			.setDesc("Vault folder where imported notes are written.")
			.addText((text) =>
				text
					.setPlaceholder("Apple Notes")
					.setValue(this.plugin.settings.notesFolder)
					.onChange(async (value) => {
						this.plugin.settings.notesFolder =
							value.trim() || "Apple Notes";
						await this.plugin.saveSettings();
					})
			);

		new Setting(containerEl)
			.setName("Preserve folder hierarchy")
			.setDesc(
				"Recreate your Apple Notes folders as sub-folders in the vault."
			)
			.addToggle((t) =>
				t
					.setValue(this.plugin.settings.preserveNoteFolders)
					.onChange(async (value) => {
						this.plugin.settings.preserveNoteFolders = value;
						await this.plugin.saveSettings();
					})
			);

		new Setting(containerEl)
			.setName("Add frontmatter")
			.setDesc("Store the Apple id, folder and dates as YAML frontmatter.")
			.addToggle((t) =>
				t
					.setValue(this.plugin.settings.addFrontmatter)
					.onChange(async (value) => {
						this.plugin.settings.addFrontmatter = value;
						await this.plugin.saveSettings();
					})
			);

		/* -------------------------- Attachments -------------------------- */
		new Setting(containerEl).setName("Attachments").setHeading();

		new Setting(containerEl)
			.setName("Export note attachments")
			.setDesc(
				"Copy images/files from Apple Notes and embed them. " +
					"Requires Obsidian to have Full Disk Access. Slower."
			)
			.addToggle((t) =>
				t
					.setValue(this.plugin.settings.exportAttachments)
					.onChange(async (value) => {
						this.plugin.settings.exportAttachments = value;
						await this.plugin.saveSettings();
					})
			);

		new Setting(containerEl)
			.setName("Attachments folder")
			.setDesc("Vault folder where exported attachments are written.")
			.addText((text) =>
				text
					.setPlaceholder("Apple Notes/_attachments")
					.setValue(this.plugin.settings.attachmentsFolder)
					.onChange(async (value) => {
						this.plugin.settings.attachmentsFolder =
							value.trim() || "Apple Notes/_attachments";
						await this.plugin.saveSettings();
					})
			);

		/* --------------------------- Reminders --------------------------- */
		new Setting(containerEl).setName("Apple Reminders").setHeading();

		new Setting(containerEl)
			.setName("Reminders folder")
			.setDesc("Vault folder where imported reminders are written.")
			.addText((text) =>
				text
					.setPlaceholder("Apple Reminders")
					.setValue(this.plugin.settings.remindersFolder)
					.onChange(async (value) => {
						this.plugin.settings.remindersFolder =
							value.trim() || "Apple Reminders";
						await this.plugin.saveSettings();
					})
			);

		new Setting(containerEl)
			.setName("One file per list")
			.setDesc(
				"On: each Reminders list becomes one note of checkbox tasks " +
					"(Tasks-plugin compatible). Off: one note per reminder."
			)
			.addToggle((t) =>
				t
					.setValue(this.plugin.settings.remindersAsTaskList)
					.onChange(async (value) => {
						this.plugin.settings.remindersAsTaskList = value;
						await this.plugin.saveSettings();
					})
			);

		new Setting(containerEl)
			.setName("Include completed reminders")
			.addToggle((t) =>
				t
					.setValue(this.plugin.settings.includeCompletedReminders)
					.onChange(async (value) => {
						this.plugin.settings.includeCompletedReminders = value;
						await this.plugin.saveSettings();
					})
			);

		/* ------------------------- Notes database ------------------------ */
		new Setting(containerEl).setName("Notes database").setHeading();

		new Setting(containerEl)
			.setName("Generate a database (.base) file")
			.setDesc(
				"Create an Obsidian Bases database with table views of all " +
					"imported notes and reminders (Obsidian 1.9+, core Bases " +
					"plugin). Created after an import if missing; use the " +
					"'Rebuild notes database' command to overwrite it."
			)
			.addToggle((t) =>
				t
					.setValue(this.plugin.settings.generateBase)
					.onChange(async (value) => {
						this.plugin.settings.generateBase = value;
						await this.plugin.saveSettings();
					})
			);

		new Setting(containerEl)
			.setName("Database file path")
			.setDesc("Vault path of the generated .base file.")
			.addText((text) =>
				text
					.setPlaceholder("Apple Notes database.base")
					.setValue(this.plugin.settings.baseFilePath)
					.onChange(async (value) => {
						this.plugin.settings.baseFilePath =
							value.trim() || "Apple Notes database.base";
						await this.plugin.saveSettings();
					})
			);

		/* ------------------------- Automatic sync ------------------------ */
		new Setting(containerEl).setName("Automatic sync").setHeading();

		new Setting(containerEl)
			.setName("Sync on startup")
			.setDesc("Run an import automatically when Obsidian launches.")
			.addToggle((t) =>
				t
					.setValue(this.plugin.settings.syncOnStartup)
					.onChange(async (value) => {
						this.plugin.settings.syncOnStartup = value;
						await this.plugin.saveSettings();
					})
			);

		new Setting(containerEl)
			.setName("Sync interval (minutes)")
			.setDesc("Re-import automatically on this interval. 0 disables it.")
			.addText((text) =>
				text
					.setPlaceholder("0")
					.setValue(
						String(this.plugin.settings.autoSyncIntervalMinutes)
					)
					.onChange(async (value) => {
						const n = Math.max(0, Math.floor(Number(value) || 0));
						this.plugin.settings.autoSyncIntervalMinutes = n;
						await this.plugin.saveSettings();
						this.plugin.setupAutoSync();
					})
			);

		new Setting(containerEl)
			.setName("What to auto-sync")
			.addDropdown((d) =>
				d
					.addOption("both", "Notes and reminders")
					.addOption("notes", "Notes only")
					.addOption("reminders", "Reminders only")
					.setValue(this.plugin.settings.autoSyncTargets)
					.onChange(async (value) => {
						this.plugin.settings.autoSyncTargets =
							value as SyncTarget;
						await this.plugin.saveSettings();
					})
			);

		/* ----------------------------- General --------------------------- */
		new Setting(containerEl).setName("General").setHeading();

		new Setting(containerEl)
			.setName("Overwrite existing files")
			.setDesc(
				"On: re-importing refreshes files from Apple (their edits win). " +
					"Off: existing files are left untouched."
			)
			.addToggle((t) =>
				t
					.setValue(this.plugin.settings.overwriteExisting)
					.onChange(async (value) => {
						this.plugin.settings.overwriteExisting = value;
						await this.plugin.saveSettings();
					})
			);
	}
}
