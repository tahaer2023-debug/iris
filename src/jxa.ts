/**
 * JavaScript for Automation (JXA) scripts executed through
 * `osascript -l JavaScript`. They talk to the macOS Notes and Reminders
 * apps and print a JSON document to stdout, which the plugin then parses.
 *
 * Property values are read in bulk (e.g. `collection.name()` returns an
 * array for every element in one Apple event) which is dramatically faster
 * than looping element-by-element when a vault holds hundreds of items.
 */

export interface RawNote {
	id: string;
	name: string;
	body: string; // HTML
	folder: string; // "/"-separated path, e.g. "Work/Projects"
	creationDate: string | null; // ISO 8601
	modificationDate: string | null; // ISO 8601
	/** Attachment file names (only populated when attachment export is on). */
	attachments?: string[];
}

export interface RawReminder {
	id: string;
	name: string;
	body: string | null;
	list: string;
	completed: boolean;
	completionDate: string | null;
	dueDate: string | null;
	priority: number; // 0 = none, 1 = high, 5 = medium, 9 = low (Apple scale)
	creationDate: string | null;
}

/**
 * Builds the JXA script that reads every note from the Notes app,
 * preserving the (possibly nested) folder hierarchy across all accounts.
 *
 * @param includeAttachments When true, each note also reports the file
 * names of its attachments. This adds one Apple event per note, so it is
 * only requested when attachment export is enabled.
 */
export function buildNotesJxa(includeAttachments: boolean): string {
	return NOTES_JXA_TEMPLATE.replace(
		"/*__INCLUDE_ATTACHMENTS__*/",
		includeAttachments ? "true" : "false"
	);
}

const NOTES_JXA_TEMPLATE = String.raw`
function run() {
	const Notes = Application('Notes');
	const INCLUDE_ATTACHMENTS = /*__INCLUDE_ATTACHMENTS__*/;

	function iso(d) {
		try { return d ? d.toISOString() : null; } catch (e) { return null; }
	}

	// Build a map of note id -> full folder path by walking every account
	// and folder (including nested sub-folders).
	const idToFolder = {};

	function walk(folderList, parentPath) {
		for (let i = 0; i < folderList.length; i++) {
			const folder = folderList[i];
			let name;
			try { name = folder.name(); } catch (e) { name = 'Untitled Folder'; }
			const path = parentPath ? parentPath + '/' + name : name;
			let ids = [];
			try { ids = folder.notes.id(); } catch (e) { ids = []; }
			for (let j = 0; j < ids.length; j++) {
				idToFolder[ids[j]] = path;
			}
			let sub = [];
			try { sub = folder.folders(); } catch (e) { sub = []; }
			if (sub.length) walk(sub, path);
		}
	}

	let accounts = [];
	try { accounts = Notes.accounts(); } catch (e) { accounts = []; }
	for (let a = 0; a < accounts.length; a++) {
		let folders = [];
		try { folders = accounts[a].folders(); } catch (e) { folders = []; }
		walk(folders, '');
	}
	// Fallback: top-level folders not attached to an enumerated account.
	try { walk(Notes.folders(), ''); } catch (e) {}

	// Bulk-read all note content.
	const all = Notes.notes;
	let ids = [], names = [], bodies = [], created = [], modified = [];
	try { ids = all.id(); } catch (e) {}
	try { names = all.name(); } catch (e) {}
	try { bodies = all.body(); } catch (e) {}
	try { created = all.creationDate(); } catch (e) {}
	try { modified = all.modificationDate(); } catch (e) {}

	const out = [];
	for (let i = 0; i < ids.length; i++) {
		const note = {
			id: ids[i],
			name: names[i] || 'Untitled',
			body: bodies[i] || '',
			folder: idToFolder[ids[i]] || '',
			creationDate: iso(created[i]),
			modificationDate: iso(modified[i])
		};
		if (INCLUDE_ATTACHMENTS) {
			let attNames = [];
			try { attNames = all[i].attachments.name(); } catch (e) { attNames = []; }
			note.attachments = (attNames || []).filter(function (n) { return !!n; });
		}
		out.push(note);
	}
	return JSON.stringify(out);
}
`;

/**
 * Reads every reminder from the Reminders app, grouped by list.
 */
export const REMINDERS_JXA = String.raw`
function run() {
	const Reminders = Application('Reminders');

	function iso(d) {
		try { return d ? d.toISOString() : null; } catch (e) { return null; }
	}

	const out = [];
	let lists = [];
	try { lists = Reminders.lists(); } catch (e) { lists = []; }

	for (let l = 0; l < lists.length; l++) {
		const list = lists[l];
		let listName;
		try { listName = list.name(); } catch (e) { listName = 'Reminders'; }

		const rs = list.reminders;
		let ids = [], names = [], bodies = [], completed = [],
			completionDates = [], dueDates = [], priorities = [], created = [];
		try { ids = rs.id(); } catch (e) {}
		try { names = rs.name(); } catch (e) {}
		try { bodies = rs.body(); } catch (e) {}
		try { completed = rs.completed(); } catch (e) {}
		try { completionDates = rs.completionDate(); } catch (e) {}
		try { dueDates = rs.dueDate(); } catch (e) {}
		try { priorities = rs.priority(); } catch (e) {}
		try { created = rs.creationDate(); } catch (e) {}

		for (let i = 0; i < ids.length; i++) {
			out.push({
				id: ids[i],
				name: names[i] || '',
				body: bodies[i] || null,
				list: listName,
				completed: completed[i] === true,
				completionDate: iso(completionDates[i]),
				dueDate: iso(dueDates[i]),
				priority: typeof priorities[i] === 'number' ? priorities[i] : 0,
				creationDate: iso(created[i])
			});
		}
	}
	return JSON.stringify(out);
}
`;
