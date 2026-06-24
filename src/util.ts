/**
 * Characters that are illegal in file names on common filesystems and/or
 * carry special meaning to Obsidian links.
 */
const ILLEGAL_FILENAME_CHARS = /[\\/:*?"<>|#^[\]]/g;

/**
 * Turns an arbitrary string (note title, list name, folder name) into a
 * safe file/folder name. Falls back to "Untitled" when empty.
 */
export function sanitizeName(name: string, fallback = "Untitled"): string {
	const cleaned = (name || "")
		.replace(ILLEGAL_FILENAME_CHARS, " ")
		.replace(/\s+/g, " ")
		.trim()
		// Avoid trailing dots which Windows dislikes.
		.replace(/\.+$/, "")
		.trim();
	return cleaned.length ? cleaned.slice(0, 200) : fallback;
}

/** Sanitizes each segment of a "/"-separated folder path. */
export function sanitizePath(path: string): string {
	return path
		.split("/")
		.map((seg) => sanitizeName(seg, ""))
		.filter((seg) => seg.length)
		.join("/");
}

/** Formats an ISO date string as YYYY-MM-DD, or "" if not parseable. */
export function isoToDate(iso: string | null): string {
	if (!iso) return "";
	const d = new Date(iso);
	if (isNaN(d.getTime())) return "";
	const y = d.getFullYear();
	const m = String(d.getMonth() + 1).padStart(2, "0");
	const day = String(d.getDate()).padStart(2, "0");
	return `${y}-${m}-${day}`;
}

/** Escapes a value for safe inclusion in single-line YAML frontmatter. */
export function yamlString(value: string): string {
	if (value === "") return '""';
	if (/[:#\[\]{}",&*!|>%@`]/.test(value) || /^\s|\s$/.test(value)) {
		return `"${value.replace(/\\/g, "\\\\").replace(/"/g, '\\"')}"`;
	}
	return value;
}
