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
}

export const DEFAULT_SETTINGS: IrisSettings = {
	notesFolder: "Apple Notes",
	remindersFolder: "Apple Reminders",
	preserveNoteFolders: true,
	includeCompletedReminders: true,
	remindersAsTaskList: true,
	overwriteExisting: true,
	addFrontmatter: true,
};
