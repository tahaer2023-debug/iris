# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Iris is an Obsidian plugin (desktop, **macOS only**) that imports Apple Notes and Apple Reminders into a vault as Markdown files. Sync is one-way: Apple → Obsidian. It works by running JXA scripts (`osascript -l JavaScript`) that query the Notes/Reminders apps and print JSON, which the plugin parses and converts to Markdown files in the vault.

## Commands

```bash
npm install
npm run dev     # esbuild watch mode, rebuilds main.js on change (inline sourcemaps)
npm run build   # tsc -noEmit type check, then minified production bundle
npm run version # bumps manifest.json/versions.json from package.json version (version-bump.mjs)
```

There are no tests and no linter. `npm run build` (which includes the `tsc -noEmit` type check) is the verification step.

The build bundles `main.ts` into a single CommonJS `main.js` (esbuild, target es2018) with `obsidian`, `electron`, CodeMirror packages, and Node builtins marked external. To install into a vault, copy `main.js` + `manifest.json` into `<Vault>/.obsidian/plugins/iris-apple-import/`.

Note: the plugin's runtime behavior can only be exercised on macOS with Obsidian, since it shells out to `osascript` and the Apple apps. In other environments you can only type-check and bundle.

## Architecture

Data flow for an import: **JXA script → osascript → JSON → Markdown files in vault**.

- `main.ts` — plugin entry point. `IrisPlugin` registers the ribbon icon, three commands (import notes / reminders / both), and the settings tab (`IrisSettingTab`, also in this file). Owns the auto-sync machinery: startup sync via `onLayoutReady`, recurring timer via `setupAutoSync()` (call this after changing the interval setting), a `busy` flag so imports never overlap, and platform guards (`Platform.isDesktopApp` / `isMacOS`). Auto-sync runs silent: notices only appear when something was imported or a warning occurred.
- `src/jxa.ts` — the JXA source code as template strings (`NOTES_JXA_TEMPLATE` via `buildNotesJxa(includeAttachments)`, and `REMINDERS_JXA`), plus the `RawNote`/`RawReminder` interfaces describing the JSON they emit. The scripts read properties **in bulk** (`collection.name()` returns an array in one Apple event) — preserve this pattern; per-element loops are dramatically slower. Attachment names cost one extra Apple event per note, so they're only fetched when attachment export is enabled.
- `src/osascript.ts` — `runJxa()` writes the script to a temp file (avoids `-e` length limits) and runs `osascript -l JavaScript` with a large `maxBuffer` and 10-minute timeout; `runJxaJson<T>()` parses the stdout as JSON.
- `src/importer.ts` — `Importer` orchestrates a run: calls the JXA layer, converts note HTML to Markdown with Turndown, builds YAML frontmatter (`source`, `apple_id`, dates), renders reminders as Obsidian **Tasks-plugin-compatible** checkbox lines (`- [ ] name ⏫ 📅 YYYY-MM-DD`, `✅` completion date), and writes files. Reminders import has two modes: one file per list (default) or one file per reminder. Same-titled notes are disambiguated with a short id suffix. `overwriteExisting` controls whether re-imports refresh or skip existing files.
- `src/attachments.ts` — `AttachmentExporter`. Apple Notes attachments aren't exposed by scripting, so it walks the Notes group container (`~/Library/Group Containers/group.com.apple.notes/Accounts`) once, indexes files **by name** (first match wins), and copies them into the vault. Reading the container requires Full Disk Access; a permission failure is surfaced as a non-fatal `warning` on `ImportResult`, never as an import failure.
- `src/settings.ts` — `IrisSettings` interface, `SyncTarget` type, and `DEFAULT_SETTINGS`. A new setting needs: field + default here, a `Setting` control in `IrisSettingTab.display()` (main.ts), and consumption in the importer.
- `src/util.ts` — filename/path sanitization (Obsidian- and Windows-safe), `isoToDate` (YYYY-MM-DD), and `yamlString` escaping for frontmatter.

## Conventions

- Errors from Apple apps are expected (permissions, missing accounts): JXA code wraps every scripting call in `try/catch` with a safe fallback, and TypeScript-side failures become `Notice` messages rather than crashes. Non-fatal problems travel as `ImportResult.warning`.
- User-visible strings (notices, setting names) are English and prefixed `Iris:`; the README is in French.
- Indentation is tabs (matching the Obsidian sample-plugin style); source files carry doc comments on exported symbols.
- `manifest.json` has `isDesktopOnly: true`; keep the runtime guards in `main.ts` in sync with any platform assumptions you add.
