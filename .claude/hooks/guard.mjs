#!/usr/bin/env node
// Claude Code hooks for Cosmic Simulation XR (rework R0-P1-04). One script, several modes, wired in .claude/settings.json.
// Node, not bash, so the same hooks run in the cloud session and on the Windows terminal.
// Exit 2 blocks the tool call and shows stderr to Claude; exit 0 lets it through. Any internal error fails open (exit 0),
// so a broken hook can never brick a session.

import { readFileSync, mkdirSync, writeFileSync, rmSync, statSync, realpathSync, existsSync } from "node:fs";
import { join, isAbsolute } from "node:path";
import { execSync } from "node:child_process";
import { pathToFileURL } from "node:url";

const mode = process.argv[2];
const projectDir = process.env.CLAUDE_PROJECT_DIR || process.cwd();
const lockDir = join(projectDir, ".claude", "locks", "unity-editor.lock");
// unity-editor runs in the foreground and a run rarely lasts this long; an older lock is a leftover.
const staleLockMs = 2 * 60 * 60 * 1000;

function readInput() {
  try {
    const raw = readFileSync(0, "utf8");
    return raw.trim() ? JSON.parse(raw) : {};
  } catch {
    return null;
  }
}

function block(message) {
  process.stderr.write(message + "\n");
  process.exit(2);
}

// Removes comments and string/char literals, keeping newlines so line numbers stay true. Code inside the braces of an
// interpolated string ($"…{code}…") is kept, so a banned call cannot hide there.
export function stripCSharp(src) {
  let out = "";
  let i = 0;
  const n = src.length;
  while (i < n) {
    const c = src[i];
    const d = src[i + 1];
    if (c === "/" && d === "/") {
      while (i < n && src[i] !== "\n") i++;
    } else if (c === "/" && d === "*") {
      i += 2;
      while (i < n && !(src[i] === "*" && src[i + 1] === "/")) {
        if (src[i] === "\n") out += "\n";
        i++;
      }
      i += 2;
    } else if (c === '"' || ((c === "@" || c === "$") && (d === '"' || ((d === "@" || d === "$") && src[i + 2] === '"')))) {
      let verbatim = false;
      let interpolated = false;
      while (src[i] !== '"') {
        if (src[i] === "@") verbatim = true;
        if (src[i] === "$") interpolated = true;
        i++;
      }
      i++;
      out += '"';
      while (i < n) {
        if (src[i] === "\n") out += "\n";
        if (!verbatim && src[i] === "\\") { i += 2; continue; }
        if (interpolated && src[i] === "{") {
          if (src[i + 1] === "{") { i += 2; continue; }
          let depth = 1;
          i++;
          out += " ";
          while (i < n && depth > 0) {
            if (src[i] === "{") depth++;
            else if (src[i] === "}") { depth--; if (depth === 0) break; }
            out += src[i];
            i++;
          }
          out += " ";
          i++;
          continue;
        }
        if (src[i] === '"') {
          if (verbatim && src[i + 1] === '"') { i += 2; continue; }
          break;
        }
        i++;
      }
      i++;
      out += '"';
    } else if (c === "'") {
      i++;
      while (i < n && src[i] !== "'" && src[i] !== "\n") { if (src[i] === "\\") i++; i++; }
      i++;
      out += "''";
    } else {
      out += c;
      i++;
    }
  }
  return out;
}

// Same rule set as tools/checks/banned_api.py, so the hook and CI agree.
const banned = [
  { re: /\bUnityEngine\s*\.\s*Input\b(?!\w)/, why: "UnityEngine.Input throws: Active Input Handling is Input System only (CS-354). Use Keyboard.current / Mouse.current / input actions." },
  { re: /(?<![\w.])Input\s*\.\s*[A-Za-z_]/, why: "The legacy Input class throws: Active Input Handling is Input System only (CS-354). Use the Input System." },
  { re: /\bGetInstanceID\s*\(/, why: "Object.GetInstanceID() is obsolete in 6000.6 and the relay treats the warning as an error. Use GetEntityId()." },
  { re: /\bCompilePlayerScripts\b/, why: "PlayerBuildInterface.CompilePlayerScripts hard-crashes the editor through the relay (14 Oct 2026). Check player-only code by reading it or with a real build." },
  { re: /\b(?:SendMessage|BroadcastMessage|SendMessageUpwards)\s*\(/, why: "SendMessage-style calls are banned (string lookups, no compile-time check). Call the method directly or raise an event." },
];

export function findBannedCSharp(text) {
  const hits = [];
  const lines = stripCSharp(text).split("\n");
  lines.forEach((line, idx) => {
    for (const rule of banned) {
      if (rule.re.test(line)) hits.push({ line: idx + 1, why: rule.why, code: line.trim() });
    }
  });
  return hits;
}

// The file as it would be after the edit, or null when that cannot be known (then the new text alone is checked).
function afterEdit(path, ti) {
  if (typeof ti.content === "string") return ti.content;
  let text;
  try { text = readFileSync(path, "utf8"); } catch { return null; }
  const edits = Array.isArray(ti.edits) ? ti.edits : [ti];
  for (const e of edits) {
    if (!e || typeof e.old_string !== "string" || typeof e.new_string !== "string") return null;
    if (!text.includes(e.old_string)) return null;
    text = e.replace_all ? text.split(e.old_string).join(e.new_string) : text.replace(e.old_string, () => e.new_string);
  }
  return text;
}

function key(h) { return h.why + "\u0000" + h.code; }

function csEdit(input) {
  const ti = input.tool_input || {};
  const raw = ti.file_path || ti.path || "";
  if (!/\.cs$/i.test(raw)) return;
  const path = isAbsolute(raw) ? raw : join(projectDir, raw);
  let fresh;
  const after = afterEdit(path, ti);
  if (after !== null) {
    let before = "";
    try { if (existsSync(path)) before = readFileSync(path, "utf8"); } catch { before = ""; }
    // Only hits the edit introduces count, so an edit near an existing (allowlisted or commented) line is not blocked.
    const old = new Map();
    for (const h of findBannedCSharp(before)) old.set(key(h), (old.get(key(h)) || 0) + 1);
    fresh = [];
    for (const h of findBannedCSharp(after)) {
      const k = key(h);
      if (old.get(k)) old.set(k, old.get(k) - 1); else fresh.push(h);
    }
  } else {
    const parts = [];
    if (typeof ti.new_string === "string") parts.push(ti.new_string);
    if (Array.isArray(ti.edits)) for (const e of ti.edits) if (e && typeof e.new_string === "string") parts.push(e.new_string);
    fresh = parts.flatMap(findBannedCSharp);
  }
  if (fresh.length) {
    const first = fresh[0];
    block(`Blocked by project rule (AGENTS.md "Never"): ${first.why}\n  in ${raw}: ${first.code}` +
      (fresh.length > 1 ? `\n  (+${fresh.length - 1} more)` : ""));
  }
}

// Text that is data, not commands: heredoc bodies and the message of git commit -m/--message.
export function commandText(command) {
  let text = command.replace(/<<-?\s*(['"]?)(\w+)\1[^\n]*\n[\s\S]*?\n\s*\2\s*(?=\n|$)/g, "<<HEREDOC");
  text = text.replace(/(\s(?:-m|--message)(?:=|\s+))("(?:[^"\\]|\\.)*"|'[^']*')/g, '$1""');
  return text;
}

// npx -y <pkg> must name a version: <pkg>@<version> or @scope/name@<version>; @latest/@next are not versions. Only an npx
// in command position counts (start, after ; & | ( or a newline, or at the start of a quoted bash -c / -Command string).
export function unpinnedNpx(command) {
  const text = commandText(command);
  const re = /(?:^|[;&|(\n"'`])\s*(?:sudo\s+|env\s+(?:\w+=\S+\s+)*)?npx\s+((?:-{1,2}[\w-]+(?:=\S+)?\s+)*)([^\s"'`;&|)]+)/g;
  let m;
  while ((m = re.exec(text)) !== null) {
    const flags = m[1] || "";
    if (!/(^|\s)(-y|--yes)(\s|$)/.test(flags)) continue;
    const pkg = m[2];
    const at = pkg.startsWith("@") ? pkg.indexOf("@", 1) : pkg.indexOf("@");
    if (at <= 0) return pkg;
    const version = pkg.slice(at + 1);
    if (!version || /^(latest|next|canary|beta|alpha|\*)$/i.test(version)) return pkg;
  }
  return null;
}

function stagedFiles(command) {
  const lines = (cmd) => execSync(cmd, { cwd: projectDir, encoding: "utf8" }).split("\n").filter(Boolean);
  let files = lines("git diff --cached --name-only");
  // commit -a / --all also commits tracked changes that are not staged yet.
  if (/\bcommit\b[^\n]*\s(-a|--all|-[a-zA-Z]*a[a-zA-Z]*)\b/.test(command)) files = files.concat(lines("git diff --name-only"));
  return files;
}

function bash(input) {
  const command = (input.tool_input && input.tool_input.command) || "";
  const pkg = unpinnedNpx(command);
  if (pkg) {
    block(`Blocked: "npx -y ${pkg}" runs whatever version is newest. Pin an exact version (name@1.2.3) — skill-intake rule D-017.`);
  }
  if (/\bgit\b(?:\s+-C\s+\S+|\s+-c\s+\S+)*\s+commit\b/.test(commandText(command))) {
    let staged;
    try { staged = stagedFiles(command); } catch { return; }
    const forbidden = staged.filter(p =>
      p.startsWith("Builds/") || p.startsWith(".utmp/") || /(^|\/)UserSettings(\/|\.meta$)/.test(p) ||
      /being_keys\.asset/.test(p) || /(^|\/)\.env$/.test(p));
    if (forbidden.length) {
      block(`Blocked: these must never be committed (AGENTS.md "Never" 8 and 10):\n  ${[...new Set(forbidden)].join("\n  ")}`);
    }
    const code = staged.some(p => /^Assets\/.*\.cs$/.test(p));
    const docs = staged.some(p => p.startsWith("docs/") || p === "AGENTS.md" || p === "CLAUDE.md");
    if (code && !docs) {
      process.stdout.write(JSON.stringify({
        hookSpecificOutput: {
          hookEventName: "PreToolUse",
          additionalContext: "Reminder (AGENTS.md): C# changed but no doc is staged. If behaviour changed, update the relevant doc in the same commit.",
        },
      }));
    }
  }
}

function isEditorAgent(input) {
  return (input.tool_input && input.tool_input.subagent_type) === "unity-editor";
}

function editorLock(input) {
  if (!isEditorAgent(input)) return;
  try {
    mkdirSync(join(projectDir, ".claude", "locks"), { recursive: true });
    mkdirSync(lockDir);
  } catch (e) {
    if (e.code !== "EEXIST") return;
    let age = 0;
    try { age = Date.now() - statSync(lockDir).mtimeMs; } catch { return; }
    if (age < staleLockMs) {
      block("Blocked: a unity-editor agent is already running (one editor connection; two deadlock). Wait for it to finish. " +
        "If none is running, delete .claude/locks/unity-editor.lock.");
    }
    rmSync(lockDir, { recursive: true, force: true });
    mkdirSync(lockDir);
  }
  writeFileSync(join(lockDir, "owner.txt"), `${new Date().toISOString()} ${input.session_id || ""}\n`);
}

function editorUnlock() {
  rmSync(lockDir, { recursive: true, force: true });
}

// Runs only when invoked as a hook, so the checks above can be imported by tests without reading stdin. realpath, because
// import.meta.url is the resolved path: through a symlink, junction or subst drive a plain comparison would never match and
// every hook would silently do nothing.
function invokedDirectly() {
  try {
    return !!process.argv[1] && import.meta.url === pathToFileURL(realpathSync(process.argv[1])).href;
  } catch {
    return true;
  }
}

if (invokedDirectly()) {
  try {
    if (mode === "session-start") {
      editorUnlock();
      process.exit(0);
    }
    const input = readInput();
    if (input === null) process.exit(0);
    if (mode === "cs-edit") csEdit(input);
    else if (mode === "bash") bash(input);
    else if (mode === "editor-lock") editorLock(input);
    else if (mode === "editor-unlock") editorUnlock();
    else if (mode === "editor-unlock-if-editor") { if (isEditorAgent(input)) editorUnlock(); }
    process.exit(0);
  } catch {
    process.exit(0);
  }
}
