export interface IrisSettings {
	/** Vault folder where imported notes are written. */
	notesFolder: string;
	/** Vault folder where imported reminders are written. */
	remindersFolder: string;
	/** Recreate the Apple Notes folder hierarchy as sub-folders. */
	preserveNoteFolders: boolean;
	/** Include reminders that are already completed. */
	includeCompletedReminders: boolean;
	/** One Markdown file per Reminders list (true) or per reminder (false). */
	remindersAsTaskList: boolean;
	/** Overwrite existing files on re-import instead of skipping them. */
	overwriteExisting: boolean;
	/** Add YAML frontmatter (id, dates, source) to imported notes. */
	addFrontmatter: boolean;

	/** Export Apple Notes attachments (needs Full Disk Access). */
	exportAttachments: boolean;
	/** Vault folder where exported attachments are written. */
	attachmentsFolder: string;

	/** Generate an Obsidian Bases (.base) database of the imported items. */
	generateBase: boolean;
	/** Vault path of the generated .base file. */
	baseFilePath: string;

	/** Run an import automatically when Obsidian starts. */
	syncOnStartup: boolean;
	/** Auto-import interval in minutes; 0 disables the timer. */
	autoSyncIntervalMinutes: number;
	/** What the automatic sync imports. */
	autoSyncTargets: SyncTarget;
}

export type SyncTarget = "both" | "notes" | "reminders";

export const DEFAULT_SETTINGS: IrisSettings = {
	notesFolder: "Apple Notes",
	remindersFolder: "Apple Reminders",
	preserveNoteFolders: true,
	includeCompletedReminders: true,
	remindersAsTaskList: true,
	overwriteExisting: true,
	addFrontmatter: true,
	exportAttachments: false,
	attachmentsFolder: "Apple Notes/_attachments",
	generateBase: true,
	baseFilePath: "Apple Notes database.base",
	syncOnStartup: false,
	autoSyncIntervalMinutes: 0,
	autoSyncTargets: "both",
};
