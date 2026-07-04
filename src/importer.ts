import { App, normalizePath, TFolder } from "obsidian";
import TurndownService from "turndown";
import { IrisSettings } from "./settings";
import { buildNotesJxa, REMINDERS_JXA, RawNote, RawReminder } from "./jxa";
import { runJxaJson } from "./osascript";
import { AttachmentExporter } from "./attachments";
import {
	isoToDate,
	sanitizeName,
	sanitizePath,
	yamlString,
} from "./util";

export interface ImportResult {
	imported: number;
	skipped: number;
	folder: string;
	/** Non-fatal warning (e.g. attachments could not be read). */
	warning?: string;
}

export class Importer {
	private turndown: TurndownService;

	constructor(private app: App, private settings: IrisSettings) {
		this.turndown = new TurndownService({
			headingStyle: "atx",
			bulletListMarker: "-",
			codeBlockStyle: "fenced",
			emDelimiter: "*",
		});
		// Apple Notes encodes checklists as <ul>/<li>; keep them as Markdown
		// list items (Turndown handles <ul> natively, so nothing extra needed),
		// but strip empty <div> wrappers it emits for blank lines.
	}

	/* ----------------------------- Notes ----------------------------- */

	async importNotes(): Promise<ImportResult> {
		const includeAttachments = this.settings.exportAttachments;
		const notes = await runJxaJson<RawNote[]>(
			buildNotesJxa(includeAttachments)
		);
		const base = sanitizePath(this.settings.notesFolder) || "Apple Notes";
		await this.ensureFolder(base);

		const exporter = includeAttachments
			? new AttachmentExporter(
					this.app,
					sanitizePath(this.settings.attachmentsFolder) ||
						`${base}/_attachments`
			  )
			: null;

		const usedPaths = new Set<string>();
		let imported = 0;
		let skipped = 0;

		for (const note of notes) {
			const subPath =
				this.settings.preserveNoteFolders && note.folder
					? sanitizePath(note.folder)
					: "";
			const dir = subPath ? `${base}/${subPath}` : base;
			await this.ensureFolder(dir);

			const fileName = this.uniqueFileName(
				dir,
				sanitizeName(note.name),
				note.id,
				usedPaths
			);
			const path = normalizePath(`${dir}/${fileName}.md`);

			let embeds: string[] = [];
			if (exporter && note.attachments && note.attachments.length) {
				embeds = await exporter.export(note.attachments);
			}

			const wrote = await this.writeFile(
				path,
				this.noteToMarkdown(note, embeds)
			);
			if (wrote) imported++;
			else skipped++;
		}

		const warning =
			exporter && exporter.hadIndexError
				? "Some attachments could not be read — grant Obsidian Full Disk Access."
				: undefined;
		return { imported, skipped, folder: base, warning };
	}

	private noteToMarkdown(note: RawNote, embeds: string[] = []): string {
		let body = "";
		try {
			body = this.turndown.turndown(note.body || "");
		} catch (e) {
			// Fall back to a naive strip if Turndown chokes on weird markup.
			body = (note.body || "").replace(/<[^>]+>/g, "");
		}
		body = body.replace(/\n{3,}/g, "\n\n").trim();

		if (embeds.length) {
			const attachmentBlock = embeds
				.map((p) => `![[${p}]]`)
				.join("\n");
			body = body
				? `${body}\n\n## Attachments\n\n${attachmentBlock}`
				: `## Attachments\n\n${attachmentBlock}`;
		}

		if (!this.settings.addFrontmatter) {
			return body ? `${body}\n` : "";
		}

		const fm: string[] = ["---", "source: apple-notes"];
		if (note.name) fm.push(`title: ${yamlString(note.name)}`);
		fm.push(`apple_id: ${yamlString(note.id)}`);
		if (note.folder) fm.push(`apple_folder: ${yamlString(note.folder)}`);
		const created = isoToDate(note.creationDate);
		const modified = isoToDate(note.modificationDate);
		if (created) fm.push(`created: ${created}`);
		if (modified) fm.push(`modified: ${modified}`);
		fm.push("---", "");

		return `${fm.join("\n")}\n${body}\n`;
	}

	/* --------------------------- Reminders --------------------------- */

	async importReminders(): Promise<ImportResult> {
		let reminders = await runJxaJson<RawReminder[]>(REMINDERS_JXA);
		if (!this.settings.includeCompletedReminders) {
			reminders = reminders.filter((r) => !r.completed);
		}
		const base =
			sanitizePath(this.settings.remindersFolder) || "Apple Reminders";
		await this.ensureFolder(base);

		if (this.settings.remindersAsTaskList) {
			return this.importRemindersAsLists(reminders, base);
		}
		return this.importRemindersAsFiles(reminders, base);
	}

	/** One Markdown file per Reminders list, with checkbox task lines. */
	private async importRemindersAsLists(
		reminders: RawReminder[],
		base: string
	): Promise<ImportResult> {
		const byList = new Map<string, RawReminder[]>();
		for (const r of reminders) {
			const list = r.list || "Reminders";
			if (!byList.has(list)) byList.set(list, []);
			byList.get(list)!.push(r);
		}

		let imported = 0;
		let skipped = 0;
		for (const [list, items] of byList) {
			const fileName = sanitizeName(list, "Reminders");
			const path = normalizePath(`${base}/${fileName}.md`);

			const lines: string[] = [];
			if (this.settings.addFrontmatter) {
				lines.push("---", "source: apple-reminders");
				lines.push(`apple_list: ${yamlString(list)}`);
				lines.push("---", "");
			}
			lines.push(`# ${list}`, "");

			// Open tasks first, then completed, each sorted by due date.
			const open = items.filter((r) => !r.completed).sort(byDue);
			const done = items.filter((r) => r.completed).sort(byDue);
			for (const r of [...open, ...done]) {
				lines.push(this.reminderToTaskLine(r));
			}
			lines.push("");

			const wrote = await this.writeFile(path, lines.join("\n"));
			if (wrote) imported++;
			else skipped++;
		}
		return { imported, skipped, folder: base };
	}

	/** One Markdown file per reminder. */
	private async importRemindersAsFiles(
		reminders: RawReminder[],
		base: string
	): Promise<ImportResult> {
		const usedPaths = new Set<string>();
		let imported = 0;
		let skipped = 0;
		for (const r of reminders) {
			const dir = `${base}/${sanitizeName(r.list, "Reminders")}`;
			await this.ensureFolder(dir);
			const fileName = this.uniqueFileName(
				dir,
				sanitizeName(r.name),
				r.id,
				usedPaths
			);
			const path = normalizePath(`${dir}/${fileName}.md`);

			const lines: string[] = [];
			if (this.settings.addFrontmatter) {
				lines.push("---", "source: apple-reminders");
				lines.push(`apple_list: ${yamlString(r.list)}`);
				lines.push(`completed: ${r.completed}`);
				const due = isoToDate(r.dueDate);
				if (due) lines.push(`due: ${due}`);
				lines.push("---", "");
			}
			lines.push(this.reminderToTaskLine(r), "");
			if (r.body) lines.push(r.body.trim(), "");

			const wrote = await this.writeFile(path, lines.join("\n"));
			if (wrote) imported++;
			else skipped++;
		}
		return { imported, skipped, folder: base };
	}

	/**
	 * Renders a reminder as an Obsidian Tasks-compatible checkbox line:
	 *   - [ ] Buy milk ⏫ 📅 2026-06-24
	 *   - [x] Old task ✅ 2026-06-01
	 */
	private reminderToTaskLine(r: RawReminder): string {
		const box = r.completed ? "- [x]" : "- [ ]";
		const parts = [box, r.name || "(untitled)"];

		const prio = applePriorityEmoji(r.priority);
		if (prio) parts.push(prio);

		const due = isoToDate(r.dueDate);
		if (due) parts.push(`📅 ${due}`);

		if (r.completed) {
			const done = isoToDate(r.completionDate);
			if (done) parts.push(`✅ ${done}`);
		}

		let line = parts.join(" ");
		// Inline a single-line note body; multi-line bodies become a sub-bullet.
		if (r.body) {
			const body = r.body.trim();
			if (body && !body.includes("\n")) {
				line += `\n\t- ${body}`;
			} else if (body) {
				line +=
					"\n" +
					body
						.split("\n")
						.map((l) => `\t- ${l}`)
						.join("\n");
			}
		}
		return line;
	}

	/* ------------------------- File helpers -------------------------- */

	private uniqueFileName(
		dir: string,
		base: string,
		id: string,
		used: Set<string>
	): string {
		let name = base;
		let key = normalizePath(`${dir}/${name}.md`).toLowerCase();
		if (used.has(key)) {
			// Disambiguate same-titled notes with a short stable id suffix.
			const suffix = shortId(id);
			name = `${base} (${suffix})`;
			key = normalizePath(`${dir}/${name}.md`).toLowerCase();
		}
		used.add(key);
		return name;
	}

	/** Returns true if a file was written, false if skipped. */
	private async writeFile(path: string, content: string): Promise<boolean> {
		const exists = await this.app.vault.adapter.exists(path);
		if (exists && !this.settings.overwriteExisting) {
			return false;
		}
		if (exists) {
			await this.app.vault.adapter.write(path, content);
		} else {
			await this.app.vault.create(path, content);
		}
		return true;
	}

	private async ensureFolder(path: string): Promise<void> {
		const normalized = normalizePath(path);
		const existing = this.app.vault.getAbstractFileByPath(normalized);
		if (existing instanceof TFolder) return;
		try {
			await this.app.vault.createFolder(normalized);
		} catch (e) {
			// Folder may have been created concurrently; ignore "already exists".
			if (!/exist/i.test((e as Error).message)) throw e;
		}
	}
}

function byDue(a: RawReminder, b: RawReminder): number {
	const da = a.dueDate ? new Date(a.dueDate).getTime() : Infinity;
	const db = b.dueDate ? new Date(b.dueDate).getTime() : Infinity;
	return da - db;
}

/** Maps Apple's priority scale to Obsidian Tasks priority emoji. */
function applePriorityEmoji(priority: number): string {
	if (priority >= 1 && priority <= 4) return "⏫"; // high
	if (priority === 5) return "🔼"; // medium
	if (priority >= 6 && priority <= 9) return "🔽"; // low
	return "";
}

function shortId(id: string): string {
	const match = id.match(/[A-Za-z0-9]+$/);
	const tail = match ? match[0] : id;
	return tail.slice(-6);
}
