import { execFile } from "child_process";
import { writeFile, unlink } from "fs/promises";
import { tmpdir } from "os";
import { join } from "path";

/**
 * Runs a JXA script through `osascript` and returns its stdout.
 *
 * The script is written to a temporary file rather than passed with `-e`
 * so we don't hit command-line length limits with large scripts, and so
 * multi-line source survives intact.
 */
export async function runJxa(script: string): Promise<string> {
	const file = join(
		tmpdir(),
		`iris-jxa-${Date.now()}-${Math.random().toString(36).slice(2)}.js`
	);
	await writeFile(file, script, "utf8");
	try {
		const stdout = await new Promise<string>((resolve, reject) => {
			execFile(
				"osascript",
				["-l", "JavaScript", file],
				// Apple Notes bodies can be large; give ourselves room.
				{ maxBuffer: 256 * 1024 * 1024, timeout: 10 * 60 * 1000 },
				(error, stdout, stderr) => {
					if (error) {
						reject(new Error(stderr?.trim() || error.message));
						return;
					}
					resolve(stdout);
				}
			);
		});
		return stdout;
	} finally {
		// Best-effort cleanup of the temp script.
		void unlink(file).catch(() => undefined);
	}
}

/**
 * Runs a JXA script and parses its stdout as JSON.
 */
export async function runJxaJson<T>(script: string): Promise<T> {
	const out = await runJxa(script);
	const trimmed = out.trim();
	if (!trimmed) {
		throw new Error("Apple app returned no data (empty output).");
	}
	try {
		return JSON.parse(trimmed) as T;
	} catch (e) {
		throw new Error(
			`Could not parse output from osascript: ${
				(e as Error).message
			}\n---\n${trimmed.slice(0, 500)}`
		);
	}
}
