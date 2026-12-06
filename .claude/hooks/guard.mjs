#!/usr/bin/env node
// Claude Code hooks for Cosmic Simulation XR (rework R0-P1-04). One script, several modes, wired in .claude/settings.json.
// Node, not bash, so the same hooks run in the cloud session and on the Windows terminal.
// Exit 2 blocks the tool call and shows stderr to Claude; exit 0 lets it through. Any internal error fails open (exit 0),
// so a broken hook can never brick a session.

import { readFileSync, mkdirSync, writeFileSync, rmSync, statSync } from "node:fs";
import { join } from "node:path";
import { execSync } from "node:child_process";
import { pathToFileURL } from "node:url";

const mode = process.argv[2];
const projectDir = process.env.CLAUDE_PROJECT_DIR || process.cwd();
const lockDir = join(projectDir, ".claude", "locks", "unity-editor.lock");
const staleLockMs = 12 * 60 * 60 * 1000;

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

// Removes comments and string/char literals, keeping newlines so line numbers stay true.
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
      while (src[i] !== '"') {
        if (src[i] === "@") verbatim = true;
        i++;
      }
      i++;
      while (i < n) {
        if (src[i] === "\n") out += "\n";
        if (!verbatim && src[i] === "\\") { i += 2; continue; }
        if (src[i] === '"') {
          if (verbatim && src[i + 1] === '"') { i += 2; continue; }
          break;
        }
        i++;
      }
      i++;
      out += '""';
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

const banned = [
  { re: /\bUnityEngine\.Input\b/, why: "UnityEngine.Input throws: Active Input Handling is Input System only (CS-354). Use Keyboard.current / Mouse.current / input actions." },
  { re: /(?<![\w.])Input\.(GetKey|GetKeyDown|GetKeyUp|GetAxis|GetAxisRaw|GetButton|GetButtonDown|GetButtonUp|GetMouseButton|GetMouseButtonDown|GetMouseButtonUp|mousePosition|mouseScrollDelta|touchCount|GetTouch|anyKey|anyKeyDown|inputString|acceleration)\b/, why: "Legacy Input.* throws: Active Input Handling is Input System only (CS-354)." },
  { re: /\bGetInstanceID\s*\(/, why: "Object.GetInstanceID() is obsolete in 6000.6 and the relay treats the warning as an error. Use GetEntityId()." },
  { re: /\bCompilePlayerScripts\b/, why: "PlayerBuildInterface.CompilePlayerScripts hard-crashes the editor through the relay (14 Oct 2026). Check player-only code by reading it or with a real build." },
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

function csEdit(input) {
  const ti = input.tool_input || {};
  const path = ti.file_path || ti.path || "";
  if (!/\.cs$/i.test(path)) return;
  const parts = [];
  if (typeof ti.content === "string") parts.push(ti.content);
  if (typeof ti.new_string === "string") parts.push(ti.new_string);
  if (Array.isArray(ti.edits)) for (const e of ti.edits) if (e && typeof e.new_string === "string") parts.push(e.new_string);
  const hits = parts.flatMap(findBannedCSharp);
  if (hits.length) {
    const first = hits[0];
    block(`Blocked by project rule (AGENTS.md "Never"): ${first.why}\n  in ${path}: ${first.code}` +
      (hits.length > 1 ? `\n  (+${hits.length - 1} more)` : ""));
  }
}

// npx -y <pkg> must name a version: <pkg>@<version> or @scope/name@<version>. Only an npx in command position counts
// (start of the command or after ; & | ( or a newline), so a commit message that mentions "npx -y" is not mistaken for one.
export function unpinnedNpx(command) {
  const re = /(?:^|[;&|(\n])\s*(?:sudo\s+|env\s+(?:\w+=\S+\s+)*)?npx\s+((?:-{1,2}[\w-]+(?:=\S+)?\s+)*)(\S+)/g;
  let m;
  while ((m = re.exec(command)) !== null) {
    const flags = m[1] || "";
    if (!/(^|\s)(-y|--yes)(\s|$)/.test(flags)) continue;
    const pkg = m[2];
    const at = pkg.startsWith("@") ? pkg.indexOf("@", 1) : pkg.indexOf("@");
    if (at <= 0) return pkg;
  }
  return null;
}

function bash(input) {
  const command = (input.tool_input && input.tool_input.command) || "";
  const pkg = unpinnedNpx(command);
  if (pkg) {
    block(`Blocked: "npx -y ${pkg}" runs whatever version is latest. Pin it (${pkg}@<version>) — skill-intake rule D-017.`);
  }
  if (/\bgit\s+commit\b/.test(command)) {
    let staged = [];
    try {
      staged = execSync("git diff --cached --name-only", { cwd: projectDir, encoding: "utf8" }).split("\n").filter(Boolean);
    } catch {
      return;
    }
    const forbidden = staged.filter(p =>
      p.startsWith("Builds/") || p.startsWith(".utmp/") || /(^|\/)UserSettings(\/|\.meta$)/.test(p) || /being_keys\.asset/.test(p));
    if (forbidden.length) {
      block(`Blocked: these must never be committed (AGENTS.md "Never" 8 and 10):\n  ${forbidden.join("\n  ")}`);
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

function editorLock(input) {
  const type = input.tool_input && input.tool_input.subagent_type;
  if (type !== "unity-editor") return;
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

// Runs only when invoked as a hook, so the checks above can be imported by tests without reading stdin.
const invokedDirectly = process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href;
if (invokedDirectly) {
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
    process.exit(0);
  } catch {
    process.exit(0);
  }
}
