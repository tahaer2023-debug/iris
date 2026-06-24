import {
	App,
	Notice,
	Platform,
	Plugin,
	PluginSettingTab,
	Setting,
} from "obsidian";
import { DEFAULT_SETTINGS, IrisSettings } from "./src/settings";
import { ImportResult, Importer } from "./src/importer";

export default class IrisPlugin extends Plugin {
	settings: IrisSettings;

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

		this.addSettingTab(new IrisSettingTab(this.app, this));
	}

	private isSupported(): boolean {
		if (!Platform.isDesktopApp) {
			new Notice("Iris: Apple import only works in the desktop app.");
			return false;
		}
		if (Platform.isMacOS === false) {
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

	private async runImport(kind: "notes" | "reminders") {
		if (!this.isSupported()) return;
		const label = kind === "notes" ? "notes" : "reminders";
		const notice = new Notice(`Iris: importing Apple ${label}…`, 0);
		try {
			const importer = new Importer(this.app, this.settings);
			const result: ImportResult =
				kind === "notes"
					? await importer.importNotes()
					: await importer.importReminders();
			notice.hide();
			new Notice(
				`Iris: imported ${result.imported} ${label}` +
					(result.skipped
						? `, skipped ${result.skipped} existing`
						: "") +
					` → ${result.folder}`
			);
		} catch (e) {
			notice.hide();
			console.error("Iris import failed", e);
			new Notice(
				`Iris: failed to import ${label}. ${(e as Error).message}`,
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
			.setDesc(
				"Store the Apple id, folder and dates as YAML frontmatter."
			)
			.addToggle((t) =>
				t
					.setValue(this.plugin.settings.addFrontmatter)
					.onChange(async (value) => {
						this.plugin.settings.addFrontmatter = value;
						await this.plugin.saveSettings();
					})
			);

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
